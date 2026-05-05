"""
D&D AI DM — MCP Tool Server (lab11 pattern)

Exposes game mechanic tools over the MCP stdio protocol.
The LangGraph ReAct combat agent calls these tools autonomously
to resolve dice rolls, damage, skill checks, and fleeing.

Tools:
  roll_dice          — roll any NdX+modifier
  calculate_damage   — resolve hit/miss and damage given attack roll vs AC
  skill_check        — resolve a skill check against a difficulty class
  flee_check         — resolve a flee attempt (Athletics DC 12)
  get_player_stat    — look up a player stat from the session character sheet
"""

import asyncio
import json
import random
import sys
from pathlib import Path

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent


server = Server("dnd-game-server")


# ── Tool implementations ───────────────────────────────────────────────────────

def roll_dice(n_dice: int, sides: int, modifier: int = 0) -> str:
    """Roll n_dice d(sides) dice and add modifier. Returns full breakdown."""
    n_dice   = int(n_dice)
    sides    = int(sides)
    modifier = int(modifier)
    rolls    = [random.randint(1, sides) for _ in range(n_dice)]
    total    = sum(rolls) + modifier
    mod_str  = f"+{modifier}" if modifier > 0 else (str(modifier) if modifier < 0 else "")
    return f"Rolled {n_dice}d{sides}{mod_str}: {rolls}{f' + {modifier}' if modifier else ''} = {total}"


def calculate_damage(base_damage: int, armor_class: int, attack_roll: int) -> str:
    """
    Resolve an attack. If attack_roll >= armor_class the attack hits and deals
    base_damage. Otherwise it misses and deals 0.
    """
    base_damage  = int(base_damage)
    armor_class  = int(armor_class)
    attack_roll  = int(attack_roll)

    if attack_roll >= armor_class:
        return (
            f"Attack roll {attack_roll} vs AC {armor_class}: HIT! "
            f"Deals {base_damage} damage."
        )
    return (
        f"Attack roll {attack_roll} vs AC {armor_class}: MISS. "
        f"Deals 0 damage."
    )


def skill_check(skill: str, dc: int, modifier: int = 0) -> str:
    """
    Roll a d20 + modifier for a skill check against the given DC.
    DC guide: easy=8, moderate=12, hard=16, very hard=20.
    """
    dc       = int(dc)
    modifier = int(modifier)
    roll     = random.randint(1, 20)
    total    = roll + modifier
    result   = "SUCCESS" if total >= dc else "FAILURE"
    mod_str  = f"+{modifier}" if modifier > 0 else (str(modifier) if modifier < 0 else "")
    return (
        f"{skill} check (DC {dc}): rolled {roll}{mod_str} = {total} — {result}."
    )


def flee_check(modifier: int = 0) -> str:
    """
    Attempt to flee combat. Athletics DC 12.
    Returns whether the player escapes or fails to flee.
    """
    modifier = int(modifier)
    roll     = random.randint(1, 20)
    total    = roll + modifier
    if total >= 12:
        return f"Flee attempt: rolled {roll}{f'+{modifier}' if modifier else ''} = {total} vs DC 12 — ESCAPED!"
    return f"Flee attempt: rolled {roll}{f'+{modifier}' if modifier else ''} = {total} vs DC 12 — FAILED to escape."


def get_player_stat(stat: str) -> str:
    """
    Look up a player stat from the active session's character sheet.
    Reads from the most recently modified save file.
    Stat can be: hp, armor_class, strength, dexterity, constitution,
                 intelligence, wisdom, charisma, or any ability score name.
    """
    saves_dir = Path(__file__).parent.parent / "data" / "saves"
    save_files = sorted(saves_dir.glob("*.json"), key=lambda f: f.stat().st_mtime, reverse=True)

    if not save_files:
        return "No active character found."

    with open(save_files[0]) as f:
        data = json.load(f)

    sheet = data.get("character_sheet")
    if not sheet:
        return "No character sheet found in save."

    stat = stat.lower().strip()

    # Top-level fields
    if stat in ("hp", "hit_points"):
        return f"HP: {sheet.get('hp', 'unknown')}"
    if stat in ("ac", "armor_class"):
        return f"Armor Class: {sheet.get('armor_class', 'unknown')}"
    if stat in ("level",):
        return f"Level: {sheet.get('level', 1)}"
    if stat in ("class", "char_class"):
        return f"Class: {sheet.get('char_class', 'unknown')}"

    # Ability scores
    ability_scores = sheet.get("ability_scores", {})
    if stat in ability_scores:
        return f"{stat.capitalize()}: {ability_scores[stat]}"

    # Core skill modifiers
    core_stats = sheet.get("core_stats", {})
    if stat in core_stats:
        val = core_stats[stat]
        return f"{stat.capitalize()} modifier: {'+' if val >= 0 else ''}{val}"

    return (
        f"Stat '{stat}' not found. Available: hp, armor_class, level, "
        f"strength, dexterity, constitution, intelligence, wisdom, charisma, "
        f"stealth, perception, persuasion, deception, athletics, insight."
    )


# ── MCP wiring ─────────────────────────────────────────────────────────────────

TOOL_FUNCTIONS = {
    "roll_dice":        roll_dice,
    "calculate_damage": calculate_damage,
    "skill_check":      skill_check,
    "flee_check":       flee_check,
    "get_player_stat":  get_player_stat,
}


@server.list_tools()
async def list_tools() -> list[Tool]:
    return [
        Tool(
            name="roll_dice",
            description="Roll dice for any D&D check. Specify number of dice, sides, and optional modifier.",
            inputSchema={
                "type": "object",
                "properties": {
                    "n_dice":    {"type": "integer", "description": "Number of dice to roll"},
                    "sides":     {"type": "integer", "description": "Number of sides on each die (e.g. 20, 8, 6)"},
                    "modifier":  {"type": "integer", "description": "Bonus or penalty to add to the total (default 0)"},
                },
                "required": ["n_dice", "sides"],
            },
        ),
        Tool(
            name="calculate_damage",
            description="Resolve a D&D attack: compare attack roll to armor class, return damage dealt.",
            inputSchema={
                "type": "object",
                "properties": {
                    "base_damage":  {"type": "integer", "description": "Damage dealt on a hit"},
                    "armor_class":  {"type": "integer", "description": "Target's armor class"},
                    "attack_roll":  {"type": "integer", "description": "The d20 attack roll result"},
                },
                "required": ["base_damage", "armor_class", "attack_roll"],
            },
        ),
        Tool(
            name="skill_check",
            description="Roll a d20 skill check against a difficulty class (DC). Returns success or failure.",
            inputSchema={
                "type": "object",
                "properties": {
                    "skill":    {"type": "string",  "description": "Skill name e.g. Stealth, Persuasion, Athletics"},
                    "dc":       {"type": "integer", "description": "Difficulty class (8=easy, 12=moderate, 16=hard, 20=very hard)"},
                    "modifier": {"type": "integer", "description": "Player's skill modifier (default 0)"},
                },
                "required": ["skill", "dc"],
            },
        ),
        Tool(
            name="flee_check",
            description="Attempt to flee from combat. Rolls Athletics DC 12. Returns whether escape succeeded.",
            inputSchema={
                "type": "object",
                "properties": {
                    "modifier": {"type": "integer", "description": "Athletics modifier (default 0)"},
                },
                "required": [],
            },
        ),
        Tool(
            name="get_player_stat",
            description="Look up the player's current character stat: hp, armor_class, level, strength, dexterity, etc.",
            inputSchema={
                "type": "object",
                "properties": {
                    "stat": {"type": "string", "description": "Stat name to look up"},
                },
                "required": ["stat"],
            },
        ),
    ]


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    func = TOOL_FUNCTIONS.get(name)
    if func is None:
        return [TextContent(type="text", text=f"Unknown tool: {name}")]
    result = func(**arguments)
    return [TextContent(type="text", text=str(result))]


async def main():
    print("D&D MCP server starting...", file=sys.stderr, flush=True)
    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream,
            write_stream,
            server.create_initialization_options(),
        )


if __name__ == "__main__":
    asyncio.run(main())
