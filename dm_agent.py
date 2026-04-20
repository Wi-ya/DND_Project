"""
DM Agent — core campaign loop.

Runs the main DM narrative, parses routing tags, and hands off
to NPC or combat sub-agents when encounters are triggered.
"""

import re
import random
from pathlib import Path

from util.llm_utils import AgentTemplate

TEMPLATES = Path(__file__).parent / "templates"

# Routing tag patterns the DM embeds at the end of responses
NPC_TAG    = re.compile(r"\[NPC:\s*(.+?)\]",    re.IGNORECASE)
COMBAT_TAG = re.compile(r"\[COMBAT:\s*(.+?)\]", re.IGNORECASE)
CONTINUE_TAG = re.compile(r"\[CONTINUE\]",       re.IGNORECASE)
END_TAG      = re.compile(r"\[END[\s_]ENCOUNTER\]",   re.IGNORECASE)
DEFEATED_TAG = re.compile(r"\[ENEMY[\s_]DEFEATED\]", re.IGNORECASE)
FLED_TAG     = re.compile(r"\[PLAYER[\s_]FLED\]",    re.IGNORECASE)


def clean(text: str) -> str:
    """Strip routing tags before printing to the player."""
    text = NPC_TAG.sub("", text)
    text = COMBAT_TAG.sub("", text)
    text = CONTINUE_TAG.sub("", text)
    text = END_TAG.sub("", text)
    text = DEFEATED_TAG.sub("", text)
    text = FLED_TAG.sub("", text)
    return text.strip()


def roll_d20() -> int:
    return random.randint(1, 20)


def run_npc_encounter(npc_name: str):
    """Run a sub-loop with a friendly NPC agent."""
    print(f"\n{'─'*50}")
    print(f"  NPC ENCOUNTER: {npc_name}")
    print(f"{'─'*50}\n")

    npc = AgentTemplate.from_file(
        TEMPLATES / "npc.json",
        npc_name=npc_name,
        personality="friendly and helpful, but guarded about personal matters",
        goal="share information about the local area and offer a rumor or quest hook",
    )

    response = npc.start_chat()
    while True:
        display = clean(response)
        print(f"\n{npc_name}: {display}\n")

        if END_TAG.search(response):
            print(f"[The encounter with {npc_name} ends.]\n")
            break

        try:
            player_input = input("You: ").strip()
            if not player_input:
                continue
            response = npc.send(player_input)
        except StopIteration:
            break


def run_combat_encounter(enemy_name: str):
    """Run a sub-loop with a combat/enemy agent, including dice rolls."""
    print(f"\n{'─'*50}")
    print(f"  COMBAT: {enemy_name}")
    print(f"{'─'*50}\n")

    enemy = AgentTemplate.from_file(
        TEMPLATES / "enemy.json",
        enemy_name=enemy_name,
        enemy_type="monster",
    )

    response = enemy.start_chat()
    while True:
        display = clean(response)
        print(f"\n{enemy_name}: {display}\n")

        if DEFEATED_TAG.search(response):
            print(f"[{enemy_name} has been defeated! Victory!]\n")
            break
        if FLED_TAG.search(response):
            print("[You escaped the encounter!]\n")
            break

        print("Combat options: (a)ttack | (f)lee | or describe your action")
        player_input = input("You: ").strip().lower()

        if not player_input:
            continue

        if player_input in ("f", "flee"):
            roll = roll_d20()
            print(f"\n[Athletics check — you rolled: {roll}]")
            result = "successfully flee" if roll >= 12 else "fail to escape"
            full_input = f"The player attempts to flee. Athletics roll: {roll}. They {result}."
        elif player_input in ("a", "attack"):
            roll = roll_d20()
            print(f"\n[Attack roll — you rolled: {roll}]")
            hit = roll >= 10
            damage = random.randint(1, 8) if hit else 0
            result = f"hits for {damage} damage" if hit else "misses"
            full_input = f"The player attacks. Attack roll: {roll} — {result}."
        else:
            roll = roll_d20()
            print(f"\n[d20 roll — you rolled: {roll}]")
            full_input = f"The player does: {player_input}. Roll result: {roll}."

        try:
            response = enemy.send(full_input)
        except StopIteration:
            break


def run_campaign(campaign: dict):
    """
    Main DM narrative loop.
    campaign dict keys: campaign_name, player_name, character_name,
                        character_class, world_description
    """
    print(f"\n{'═'*50}")
    print(f"  {campaign['campaign_name'].upper()}")
    print(f"  Playing as: {campaign['character_name']} the {campaign['character_class']}")
    print(f"{'═'*50}\n")
    print("(Type your actions below. Type /exit to quit.)\n")

    dm = AgentTemplate.from_file(TEMPLATES / "dm.json", **campaign)
    response = dm.start_chat()

    while True:
        display = clean(response)
        print(f"\nDM: {display}\n")

        # Check for encounter routing tags
        npc_match    = NPC_TAG.search(response)
        combat_match = COMBAT_TAG.search(response)

        if npc_match:
            npc_name = npc_match.group(1).strip()
            run_npc_encounter(npc_name)
            # Return to DM after encounter
            try:
                response = dm.send("The encounter has ended. Continue the story.")
            except StopIteration:
                break
            continue

        if combat_match:
            enemy_name = combat_match.group(1).strip()
            run_combat_encounter(enemy_name)
            try:
                response = dm.send("The combat has ended. Continue the story.")
            except StopIteration:
                break
            continue

        # Normal story — get player input
        try:
            player_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n[Session ended.]")
            break

        if not player_input:
            continue
        if player_input == "/exit":
            print("\n[Session saved. Farewell, adventurer!]")
            break

        try:
            response = dm.send(player_input)
        except StopIteration:
            print("\n[The DM has ended the session.]")
            break
