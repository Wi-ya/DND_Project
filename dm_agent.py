"""
DM Agent — core campaign loop.

Flow per turn:
  1. Query RAG for relevant lore chunks based on player input
  2. Inject lore + memory state into DM context
  3. DM narrates and emits a routing tag
  4. Route to NPC or combat sub-agent if needed
  5. After encounter, generate summary and save to memory + RAG

Combat uses LangGraph ReAct + MCP server (lab11 pattern) so the LLM
calls tools (roll_dice, calculate_damage, flee_check, skill_check)
autonomously instead of hardcoded Python random calls.
"""

import re
import sys
import asyncio
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from langchain_mcp_adapters.tools import load_mcp_tools
from langgraph.prebuilt import create_react_agent
from langchain_ollama import ChatOllama

from util.llm_utils import AgentTemplate
from tts import get_engine
from character import (
    generate_npc_profile, profile_to_lore_text, NPCProfile,
    generate_character_sheet, format_character_sheet, CharacterSheet,
    generate_enemy_stats, EnemyStats,
)
from memory import GameMemory
from rag import LoreRAG

MCP_SERVER = Path(__file__).parent / "tools" / "mcp_server.py"
OLLAMA_MODEL = "llama3.2:latest"

TEMPLATES = Path(__file__).parent / "templates"

NPC_TAG      = re.compile(r"\[NPC:\s*(.+?)\]",         re.IGNORECASE)
COMBAT_TAG   = re.compile(r"\[COMBAT:\s*(.+?)\]",      re.IGNORECASE)
CONTINUE_TAG = re.compile(r"\[CONTINUE\]",              re.IGNORECASE)
END_TAG      = re.compile(r"\[END[\s_]ENCOUNTER\]",    re.IGNORECASE)
DEFEATED_TAG = re.compile(r"\[ENEMY[\s_]DEFEATED\]",   re.IGNORECASE)
FLED_TAG     = re.compile(r"\[PLAYER[\s_]FLED\]",      re.IGNORECASE)


def clean(text: str) -> str:
    """Strip all routing tags before displaying to the player."""
    for pattern in (NPC_TAG, COMBAT_TAG, CONTINUE_TAG, END_TAG, DEFEATED_TAG, FLED_TAG):
        text = pattern.sub("", text)
    # Strip verbose routing block if model outputs it as a list instead of a bare tag
    text = re.sub(r"ROUTING TAGS?:.*", "", text, flags=re.IGNORECASE | re.DOTALL)
    text = re.sub(r"-\s*(Friendly|Combat|Story|continues).*", "", text, flags=re.IGNORECASE)
    return text.strip()


def _get_or_generate_npc(name: str, campaign: dict, memory: GameMemory, rag: LoreRAG) -> NPCProfile:
    """
    Return a saved NPC profile from memory, or generate a new one and save it.
    """
    saved = memory.get_npc(name)
    if saved:
        print(f"[Memory] Recalled {name} from previous encounter.")
        return NPCProfile(**saved)

    print(f"[Generating NPC profile for {name}...]")
    profile = generate_npc_profile(
        name=name,
        world_description=campaign["world_description"],
        context=f"Campaign: {campaign['campaign_name']}",
    )

    # Save to memory and RAG so this NPC is consistent forever
    memory.save_npc(name, profile.model_dump())
    rag.add_chunk(
        chunk_id=f"npc_{name.lower().replace(' ', '_')}",
        text=profile_to_lore_text(profile),
        metadata={"type": "npc_profile", "name": name},
    )
    return profile


def run_npc_encounter(npc_name: str, campaign: dict, memory: GameMemory, rag: LoreRAG):
    """Run a sub-loop with a dynamically generated NPC agent."""
    profile = _get_or_generate_npc(npc_name, campaign, memory, rag)
    tts = get_engine()

    print(f"\n{'─'*50}")
    print(f"  NPC: {profile.name} — {profile.role}")
    print(f"  {profile.personality} | {profile.disposition}")
    print(f"{'─'*50}\n")

    npc = AgentTemplate.from_file(
        TEMPLATES / "npc.json",
        npc_name=profile.name,
        personality=profile.personality,
        goal=profile.goal,
    )

    response = npc.start_chat()
    conversation_lines = []

    while True:
        display = clean(response)
        print(f"\n{profile.name}: {display}\n")
        tts.speak_async(display, mode="npc", npc_name=profile.name)
        conversation_lines.append(f"{profile.name}: {display}")

        if END_TAG.search(response):
            print(f"[The encounter with {profile.name} ends.]\n")
            break

        try:
            player_input = input("You: ").strip()
            tts.stop()
            if not player_input:
                continue
            conversation_lines.append(f"Player: {player_input}")
            response = npc.send(player_input)
        except StopIteration:
            break

    # Save encounter summary to memory + RAG
    summary = f"Met {profile.name} ({profile.role}). {profile.goal}"
    memory.add_encounter_summary(summary)
    memory.update_npc_notes(profile.name, f"Encountered during {campaign['campaign_name']}")

    # Add a dynamic lore chunk capturing what happened
    if conversation_lines:
        encounter_text = (
            f"Encounter with {profile.name} ({profile.role}):\n"
            + "\n".join(conversation_lines[-6:])  # last 6 lines keep it concise
        )
        rag.add_chunk(
            chunk_id=f"encounter_{profile.name.lower().replace(' ', '_')}_latest",
            text=encounter_text,
            metadata={"type": "encounter_log", "npc": profile.name},
        )

    return profile


async def _combat_agent_turn(user_message: str, agent) -> str:
    """Send one message to the LangGraph ReAct combat agent and return its response."""
    result = await agent.ainvoke({"messages": [("human", user_message)]})
    return result["messages"][-1].content


async def _run_combat_async(enemy_name: str, memory: GameMemory, campaign: dict) -> str:
    """
    Combat loop using LangGraph ReAct + MCP tools (lab11 pattern).

    Pre-generates enemy stats via Pydantic structured output (lab06 pattern)
    so the agent has real HP, AC, and damage dice to work with.
    Returns 'victory' or 'fled'.
    """
    # Step 1 — Generate structured enemy stats before combat starts
    print(f"\n[Generating stats for {enemy_name}...]\n")
    try:
        enemy = generate_enemy_stats(
            enemy_name=enemy_name,
            world_description=campaign.get("world_description", ""),
            party_level=1,
        )
    except Exception:
        # Fallback if generation fails
        enemy = EnemyStats(
            name=enemy_name, enemy_type="monster", hp=15, armor_class=12,
            attack_bonus=2, damage_dice="1d6", special_ability="Aggressive",
            weakness="Fire", description="A dangerous foe.",
        )

    print(f"{'─'*50}")
    print(f"  COMBAT: {enemy.name}")
    print(f"  {enemy.description}")
    print(f"  HP: {enemy.hp}  AC: {enemy.armor_class}  ATK: +{enemy.attack_bonus}  DMG: {enemy.damage_dice}")
    print(f"  Special: {enemy.special_ability}")
    print(f"  Weakness: {enemy.weakness}")
    print(f"{'─'*50}\n")

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[str(MCP_SERVER)],
    )

    outcome = "fled"
    # Parse damage dice notation e.g. "2d6" → n_dice=2, sides=6
    try:
        parts = enemy.damage_dice.lower().split("d")
        dmg_n, dmg_sides = int(parts[0]), int(parts[1])
    except Exception:
        dmg_n, dmg_sides = 1, 6

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            tools = await load_mcp_tools(session)

            llm = ChatOllama(model=OLLAMA_MODEL)
            system_prompt = (
                f"You are narrating D&D combat against {enemy.name} ({enemy.enemy_type}).\n"
                f"Enemy stats: HP={enemy.hp}, AC={enemy.armor_class}, "
                f"attack bonus=+{enemy.attack_bonus}, damage={enemy.damage_dice}.\n"
                f"Special ability: {enemy.special_ability}. Weakness: {enemy.weakness}.\n\n"
                "COMBAT RULES:\n"
                "- For player attacks: call roll_dice(1, 20) for attack roll, then calculate_damage "
                f"with the roll, AC={enemy.armor_class}, and base_damage from roll_dice({dmg_n}, {dmg_sides}).\n"
                "- For enemy attacks: call roll_dice(1, 20) and add attack_bonus, then roll_dice for damage.\n"
                "- For flee attempts: call flee_check().\n"
                "- For special actions: call skill_check with the appropriate skill and DC.\n"
                "- Narrate in second person, 2-3 sentences per turn.\n"
                "- Track enemy HP mentally. When it reaches 0 write [ENEMY_DEFEATED] on its own line.\n"
                "- When player successfully flees write [PLAYER_FLED] on its own line."
            )
            agent = create_react_agent(llm, tools, prompt=system_prompt)

            opening = await _combat_agent_turn(
                f"Combat begins! {enemy.name} makes its opening move using its special ability: {enemy.special_ability}.",
                agent,
            )
            print(f"\n{opening}\n")

            while True:
                if DEFEATED_TAG.search(opening) or "[ENEMY_DEFEATED]" in opening:
                    print(f"\n[{enemy.name} has been defeated! Victory!]\n")
                    outcome = "victory"
                    break
                if FLED_TAG.search(opening) or "[PLAYER_FLED]" in opening:
                    print("\n[You escaped the encounter!]\n")
                    outcome = "fled"
                    break

                print("Combat options: (a)ttack  |  (f)lee  |  or describe your action")
                player_input = input("You: ").strip()
                get_engine().stop()
                if not player_input:
                    continue

                response = await _combat_agent_turn(
                    f"Player action: {player_input}. "
                    "Use the appropriate tools to resolve this, then narrate the outcome.",
                    agent,
                )
                print(f"\n{response}\n")
                opening = response

    memory.add_encounter_summary(
        f"Combat with {enemy.name} (HP:{enemy.hp} AC:{enemy.armor_class}) — outcome: {outcome}"
    )
    return outcome


def run_combat_encounter(enemy_name: str, memory: GameMemory, campaign: dict) -> str:
    """Synchronous wrapper so the main campaign loop can call the async combat agent."""
    return asyncio.run(_run_combat_async(enemy_name, memory, campaign))


def _build_dm_context(player_input: str, memory: GameMemory, rag: LoreRAG) -> str:
    """
    Build the context string injected before each DM response:
    - Relevant lore from RAG (world facts, NPC profiles, past encounters)
    - Player's current state (HP, inventory, quests)
    - Recent encounter history
    """
    lore_chunks = rag.query(player_input, n_results=3)
    parts = []
    if lore_chunks:
        parts.append(rag.format_context(lore_chunks))
    parts.append(memory.summary_string())
    parts.append(memory.get_recent_history(n=4))
    return "\n".join(p for p in parts if p)


def run_campaign(campaign: dict):
    """
    Main DM narrative loop.
    campaign dict keys: campaign_name, player_name, character_name,
                        character_class, world_description
    """
    memory = GameMemory(campaign["campaign_name"])
    rag = LoreRAG(campaign["campaign_name"])
    rag.load_world_lore()

    # Generate or load character sheet
    saved_sheet = memory.get_character_sheet()
    if saved_sheet:
        sheet = CharacterSheet(**saved_sheet)
        print("\n[Loaded existing character sheet.]")
    else:
        print("\n[Generating your character sheet...]\n")
        sheet = generate_character_sheet(
            name=campaign["character_name"],
            char_class=campaign["character_class"],
            world_description=campaign["world_description"],
        )
        memory.save_character_sheet(sheet.model_dump())
        print(format_character_sheet(sheet))
        input("\nPress Enter to begin your adventure...")

    # Save starting quest to quest log
    if campaign.get("quest_title"):
        memory.add_quest(campaign["quest_title"])

    print(f"\n{'═'*50}")
    print(f"  {campaign['campaign_name'].upper()}")
    print(f"  {sheet.name} the {sheet.char_class} | {campaign.get('faction', '')}")
    print(f"  Quest: {campaign.get('quest_title', '')}")
    print(f"{'═'*50}\n")
    print("Type /help to see all commands.\n")

    tts = get_engine()

    dm = AgentTemplate.from_file(TEMPLATES / "dm.json", **campaign)
    response = dm.start_chat()
    new_response = True

    while True:
        if new_response:
            display = clean(response)
            print(f"\nDM: {display}\n")
            tts.speak_async(display, mode="dm")
        new_response = False

        npc_match    = NPC_TAG.search(response)
        combat_match = COMBAT_TAG.search(response)

        if npc_match:
            npc_name = npc_match.group(1).strip()
            profile = run_npc_encounter(npc_name, campaign, memory, rag)
            try:
                response = dm.send(
                    f"The conversation with {profile.name} has ended. "
                    f"Describe only what the player observes next — the environment, "
                    f"what {profile.name} does (no speech), and where the story goes. "
                    f"Do NOT write any NPC dialogue."
                )
                new_response = True
            except StopIteration:
                break
            continue

        if combat_match:
            enemy_name = combat_match.group(1).strip()
            outcome = run_combat_encounter(enemy_name, memory, campaign)
            result_note = "The player was victorious." if outcome == "victory" else "The player fled."
            try:
                response = dm.send(
                    f"Combat with {enemy_name} has ended. {result_note} "
                    f"Describe only the environment and what the player observes. "
                    f"Do NOT write any NPC dialogue or combat actions."
                )
                new_response = True
            except StopIteration:
                break
            continue

        # Normal story — get player input (typing Enter also skips TTS)
        try:
            player_input = input("You: ").strip()
            tts.stop()
        except (EOFError, KeyboardInterrupt):
            print("\n[Session ended.]")
            memory.save()
            break

        if not player_input:
            continue

        if player_input == "/exit":
            print("\n[Session saved. Farewell, adventurer!]")
            memory.save()
            break

        if player_input == "/status":
            print(f"\n{format_character_sheet(sheet)}\n")
            state = memory.get_player_state()
            print(f"  Current HP : {state['hp']}")
            print(f"  Inventory  : {', '.join(state['inventory']) or 'empty'}")
            print(f"  Quests     : {'; '.join(memory.get_quests()) or 'none active'}\n")
            continue

        if player_input == "/inventory":
            items = memory.get_player_state()["inventory"]
            print(f"\n── Inventory {'─'*28}")
            if items:
                for item in items:
                    print(f"  • {item}")
            else:
                print("  (empty)")
            print(f"{'─'*42}\n")
            continue

        if player_input == "/quests":
            quests = memory.get_quests()
            print(f"\n── Quest Log {'─'*29}")
            if quests:
                for i, q in enumerate(quests, 1):
                    print(f"  {i}. {q}")
            else:
                print("  No active quests.")
            print(f"{'─'*42}\n")
            continue

        if player_input == "/history":
            print(f"\n── Recent History {'─'*24}")
            print(memory.get_recent_history(n=10) or "  No history yet.")
            print(f"{'─'*42}\n")
            continue

        if player_input in ("/tts on", "/tts off"):
            if player_input == "/tts on":
                tts.enabled = True
                print("\n[TTS narration ON]\n")
            else:
                tts.enabled = False
                tts.stop()
                print("\n[TTS narration OFF]\n")
            continue

        if player_input == "/help":
            print(f"\n── Commands {'─'*30}")
            print("  /status    — full character sheet")
            print("  /inventory — current items")
            print("  /quests    — quest log")
            print("  /history   — recent encounter log")
            print("  /tts on    — enable voiced narration")
            print("  /tts off   — disable voiced narration")
            print("  /exit      — save and quit")
            print(f"{'─'*42}\n")
            continue

        # Build RAG + memory context and inject it before the DM responds
        context = _build_dm_context(player_input, memory, rag)
        augmented_input = f"{context}\n\nPlayer action: {player_input}" if context else player_input

        try:
            response = dm.send(augmented_input)
            new_response = True
        except StopIteration:
            print("\n[The DM has ended the session.]")
            memory.save()
            break
