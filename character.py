"""
Character and NPC generation using Pydantic structured output (lab06 pattern).
"""

import ollama
from typing import List
from pydantic import BaseModel, Field

MODEL = "llama3.2:latest"


# ── Character Sheet ────────────────────────────────────────────────────────────

class AbilityScores(BaseModel):
    strength:     int = Field(..., ge=1, le=20)
    dexterity:    int = Field(..., ge=1, le=20)
    constitution: int = Field(..., ge=1, le=20)
    intelligence: int = Field(..., ge=1, le=20)
    wisdom:       int = Field(..., ge=1, le=20)
    charisma:     int = Field(..., ge=1, le=20)


class CoreStats(BaseModel):
    stealth:     int = Field(..., ge=-5, le=15, description="Stealth modifier (dex-based)")
    perception:  int = Field(..., ge=-5, le=15, description="Perception modifier (wis-based)")
    persuasion:  int = Field(..., ge=-5, le=15, description="Persuasion modifier (cha-based)")
    deception:   int = Field(..., ge=-5, le=15, description="Deception modifier (cha-based)")
    athletics:   int = Field(..., ge=-5, le=15, description="Athletics modifier (str-based)")
    insight:     int = Field(..., ge=-5, le=15, description="Insight modifier (wis-based)")


class CharacterSheet(BaseModel):
    name:            str          = Field(..., description="Character's name")
    char_class:      str          = Field(..., description="Character class e.g. Fighter, Rogue, Wizard")
    level:           int          = Field(1, ge=1, le=20)
    hp:              int          = Field(..., ge=1, description="Maximum hit points")
    armor_class:     int          = Field(..., ge=1, le=30, description="Armor class (defence rating)")
    ability_scores:  AbilityScores
    core_stats:      CoreStats
    skills:          List[str]    = Field(..., description="3-5 proficient skills")
    equipment:       List[str]    = Field(..., description="Starting equipment items")
    backstory:       str          = Field(..., description="2-sentence character backstory")
    special_ability: str          = Field(..., description="One class-specific special ability")


def generate_character_sheet(name: str, char_class: str, world_description: str) -> CharacterSheet:
    """
    Generate a full character sheet for the player using structured LLM output.
    Called once at campaign start and saved to memory.
    """
    response = ollama.chat(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a D&D character creator. Generate a balanced, interesting "
                           "character sheet that fits the world setting. Stats should be realistic "
                           "for a level 1 character (HP 8-12, AC 11-16).",
            },
            {
                "role": "user",
                "content": (
                    f"World: {world_description}\n"
                    f"Create a character sheet for {name}, a {char_class}. "
                    f"Make the backstory fit the world setting."
                ),
            },
        ],
        format=CharacterSheet.model_json_schema(),
    )
    return CharacterSheet.model_validate_json(response["message"]["content"])


def format_character_sheet(sheet: CharacterSheet) -> str:
    """Return a formatted terminal-friendly character sheet string."""
    W = 42
    sep = "─" * W
    s = sheet

    def mod(n): return f"+{n}" if n >= 0 else str(n)

    lines = [
        f"╔{'═' * W}╗",
        f"║{'CHARACTER SHEET':^{W}}║",
        f"╠{'═' * W}╣",
        f"║  Name:          {s.name:<{W-18}}║",
        f"║  Class:         {s.char_class:<{W-18}}║",
        f"║  Level:         {s.level:<{W-18}}║",
        f"╠{'═' * W}╣",
        f"║{'COMBAT':^{W}}║",
        f"║  HP: {s.hp:<6}  AC: {s.armor_class:<{W-21}}║",
        f"╠{'═' * W}╣",
        f"║{'ABILITY SCORES':^{W}}║",
        f"║  STR {s.ability_scores.strength:>2}  DEX {s.ability_scores.dexterity:>2}  CON {s.ability_scores.constitution:>2}  "
        f"INT {s.ability_scores.intelligence:>2}  WIS {s.ability_scores.wisdom:>2}  CHA {s.ability_scores.charisma:>2}   ║",
        f"╠{'═' * W}╣",
        f"║{'CORE MODIFIERS':^{W}}║",
        f"║  Stealth   {mod(s.core_stats.stealth):<4}  Perception {mod(s.core_stats.perception):<4}  Athletics {mod(s.core_stats.athletics):<5}║",
        f"║  Persuasion{mod(s.core_stats.persuasion):<4}  Deception  {mod(s.core_stats.deception):<4}  Insight   {mod(s.core_stats.insight):<5}║",
        f"╠{'═' * W}╣",
        f"║{'PROFICIENT SKILLS':^{W}}║",
    ]
    for skill in s.skills:
        lines.append(f"║  • {skill:<{W-4}}║")
    lines += [
        f"╠{'═' * W}╣",
        f"║{'EQUIPMENT':^{W}}║",
    ]
    for item in s.equipment:
        lines.append(f"║  • {item:<{W-4}}║")
    lines += [
        f"╠{'═' * W}╣",
        f"║{'SPECIAL ABILITY':^{W}}║",
        f"║  {s.special_ability:<{W-2}}║",
        f"╠{'═' * W}╣",
        f"║{'BACKSTORY':^{W}}║",
    ]
    # Word-wrap backstory
    words = s.backstory.split()
    line_buf = "  "
    for word in words:
        if len(line_buf) + len(word) + 1 > W:
            lines.append(f"║{line_buf:<{W}}║")
            line_buf = "  " + word + " "
        else:
            line_buf += word + " "
    if line_buf.strip():
        lines.append(f"║{line_buf:<{W}}║")
    lines.append(f"╚{'═' * W}╝")
    return "\n".join(lines)


class NPCProfile(BaseModel):
    name: str = Field(..., description="The NPC's full name")
    role: str = Field(..., description="Their occupation or role in the world, e.g. 'blacksmith', 'rebel scout', 'corrupt guard'")
    personality: str = Field(..., description="2-3 word personality summary, e.g. 'gruff but loyal', 'cunning and deceptive'")
    disposition: str = Field(..., description="Initial attitude toward strangers: friendly, neutral, suspicious, hostile")
    goal: str = Field(..., description="What this NPC wants right now in one sentence")
    quirk: str = Field(..., description="One memorable physical or behavioural trait that makes them distinctive")
    knowledge: str = Field(..., description="One piece of world knowledge or secret this NPC holds")


def generate_npc_profile(name: str, world_description: str, context: str = "") -> NPCProfile:
    """
    Generate a random NPC profile for a given name using structured LLM output.

    Args:
        name: The NPC's name as decided by the DM
        world_description: The campaign world setting (from campaign setup)
        context: Optional extra context from the current scene

    Returns:
        A validated NPCProfile instance
    """
    prompt = (
        f"World setting: {world_description}\n"
        f"Current scene context: {context}\n\n"
        f"Generate a detailed, interesting NPC profile for a character named '{name}' "
        f"who fits naturally into this world. Make them feel like a real person with "
        f"their own agenda — not just a quest giver. Be creative and specific."
    )

    response = ollama.chat(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a creative D&D dungeon master generating vivid NPC characters. "
                           "Each NPC should feel grounded in the world setting and have their own personality, "
                           "goals, and secrets. Avoid generic fantasy tropes — make them memorable.",
            },
            {"role": "user", "content": prompt},
        ],
        format=NPCProfile.model_json_schema(),
    )

    return NPCProfile.model_validate_json(response["message"]["content"])


# ── Enemy / Encounter generation ──────────────────────────────────────────────

class EnemyStats(BaseModel):
    name:            str = Field(..., description="Enemy name e.g. 'Goblin Scout', 'Corrupt Guard'")
    enemy_type:      str = Field(..., description="Type: beast, humanoid, undead, construct, etc.")
    hp:              int = Field(..., ge=1,  description="Hit points")
    armor_class:     int = Field(..., ge=5, le=25, description="Armor class")
    attack_bonus:    int = Field(..., ge=-2, le=10, description="Attack roll bonus added to d20")
    damage_dice:     str = Field(..., description="Damage dice notation e.g. '1d6', '2d4'")
    special_ability: str = Field(..., description="One special ability or notable trait")
    weakness:        str = Field(..., description="One exploitable weakness or vulnerability")
    description:     str = Field(..., description="One-sentence physical description")


def generate_enemy_stats(enemy_name: str, world_description: str, party_level: int = 1) -> EnemyStats:
    """
    Generate stats for an enemy using structured LLM output (lab06 pattern).
    Called before combat so the MCP tools have real AC and damage values.
    """
    response = ollama.chat(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a D&D monster designer. Generate balanced enemy stats "
                    f"appropriate for a level {party_level} party. "
                    "HP should be 6-30, AC 10-18 for a level 1 encounter. "
                    "Make the enemy fit the world setting."
                ),
            },
            {
                "role": "user",
                "content": f"World: {world_description}\nGenerate stats for: {enemy_name}",
            },
        ],
        format=EnemyStats.model_json_schema(),
    )
    return EnemyStats.model_validate_json(response["message"]["content"])


def profile_to_lore_text(profile: NPCProfile) -> str:
    """Convert an NPC profile to a concise lore chunk for RAG storage."""
    return (
        f"NPC: {profile.name}\n"
        f"Role: {profile.role}\n"
        f"Personality: {profile.personality}\n"
        f"Disposition: {profile.disposition}\n"
        f"Goal: {profile.goal}\n"
        f"Quirk: {profile.quirk}\n"
        f"Knowledge: {profile.knowledge}"
    )
