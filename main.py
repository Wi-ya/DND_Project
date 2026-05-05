"""
AI D&D Dungeon Master — Entry Point
"""

import glob
import os
import sys
import logging
logging.disable(logging.CRITICAL)
os.environ["OLLAMA_LOG_LEVEL"] = "error"

from pathlib import Path
from dm_agent import run_campaign

sys.path.insert(0, str(Path(__file__).parent / "data"))
from starting_quests import FACTIONS, FACTION_DESCRIPTIONS, STARTING_QUESTS

DIVIDER  = "═" * 50
LORE_DIR = Path(__file__).parent / "data" / "lore"
WORLD_FILE = LORE_DIR / "world.txt"

WORLD_DESCRIPTION = WORLD_FILE.read_text() if WORLD_FILE.exists() else (
    "A dying world of crumbling empires, rebel factions, and dangerous wastelands."
)

# One-line summary injected into DM template (keeps it concise)
WORLD_SUMMARY = (
    "Aethermoor: a post-collapse world of walled fortress-towns, ashen wastelands, "
    "and desperate factions. The Iron Compact rules through force, the Ember Covenant "
    "rebels hide in the Ironwood, the Grey Veil sells secrets to all sides, and the "
    "Wandering Kin survive the plains. Magic is feared and hunted."
)


def clear():
    os.system("clear")


def print_banner():
    print(f"\n{DIVIDER}")
    print("       AI DUNGEON MASTER — D&D 5e")
    print(f"{DIVIDER}\n")


def prompt(label: str, default: str = "") -> str:
    value = input(f"{label} [{default}]: ").strip() if default else input(f"{label}: ").strip()
    return value if value else default


def show_lore_book():
    lore_files = sorted(glob.glob(str(LORE_DIR / "*.txt")))
    if not lore_files:
        print("\n[No lore files found.]\n")
        return
    print(f"\n{DIVIDER}")
    print("         WORLD LORE BOOK — AETHERMOOR")
    print(f"{DIVIDER}")
    for file_path in lore_files:
        section = Path(file_path).stem.upper().replace("_", " ")
        print(f"\n{'─'*50}\n  {section}\n{'─'*50}\n")
        with open(file_path) as f:
            print(f.read())
    print(DIVIDER)
    input("\nPress Enter to return to menu...")


def choose_faction() -> str:
    print(f"\n{'─'*50}")
    print("  CHOOSE YOUR FACTION")
    print(f"{'─'*50}\n")
    for key, name in FACTIONS.items():
        desc = FACTION_DESCRIPTIONS[name]
        print(f"  {key}) {name}")
        print(f"     {desc}\n")
    while True:
        choice = input("Your faction [1-4]: ").strip()
        if choice in FACTIONS:
            return FACTIONS[choice]
        print("  Enter 1, 2, 3, or 4.")


def choose_starting_quest(faction: str) -> dict:
    quests = STARTING_QUESTS[faction]
    print(f"\n{'─'*50}")
    print(f"  STARTING QUESTS — {faction.upper()}")
    print(f"{'─'*50}\n")
    for i, q in enumerate(quests, 1):
        print(f"  {i}) {q['title']}")
        print(f"     {q['summary']}\n")
    while True:
        choice = input("Choose your quest [1-2]: ").strip()
        if choice in ("1", "2"):
            selected = quests[int(choice) - 1]
            print(f"\n{'─'*50}")
            print(f"  {selected['title'].upper()}")
            print(f"{'─'*50}\n")
            print(selected["detail"])
            print()
            input("Press Enter to begin your adventure...")
            return selected
        print("  Enter 1 or 2.")


def setup_new_campaign() -> dict:
    # Show world intro first
    print(f"\n{DIVIDER}")
    print("         THE WORLD OF AETHERMOOR")
    print(f"{DIVIDER}\n")
    print(WORLD_DESCRIPTION[:600] + "...\n")
    print("(Full lore available from the main menu — World Lore Book)\n")
    input("Press Enter to create your character...")

    print(f"\n{'─'*50}\n  CHARACTER CREATION\n{'─'*50}\n")
    player_name     = prompt("Your name",       "Adventurer")
    character_name  = prompt("Character name",  "Kael")
    character_class = prompt("Character class (e.g. Rogue, Fighter, Ranger)", "Rogue")
    campaign_name   = prompt("Campaign name",   "The Scarlet Shadow")

    faction = choose_faction()
    quest   = choose_starting_quest(faction)

    return {
        "campaign_name":     campaign_name,
        "player_name":       player_name,
        "character_name":    character_name,
        "character_class":   character_class,
        "world_description": WORLD_SUMMARY,
        "faction":           faction,
        "starting_quest":    quest["detail"],
        "quest_title":       quest["title"],
    }


def delete_saves():
    """Delete all save files and ChromaDB embeddings, with confirmation."""
    saves_dir = Path(__file__).parent / "data" / "saves"
    db_dir    = Path(__file__).parent / "data" / "chroma_db"

    save_files = list(saves_dir.glob("*.json")) if saves_dir.exists() else []
    db_dirs    = [d for d in db_dir.iterdir() if d.is_dir()] if db_dir.exists() else []

    if not save_files and not db_dirs:
        print("\n[No saves found.]\n")
        input("Press Enter to continue...")
        return

    print(f"\n{'─'*50}")
    print("  SAVED CAMPAIGNS")
    print(f"{'─'*50}\n")
    for f in save_files:
        print(f"  • {f.stem}")

    print(f"\nThis will delete {len(save_files)} save file(s) and {len(db_dirs)} embedding database(s).")
    confirm = input("Type YES to confirm deletion: ").strip()

    if confirm != "YES":
        print("\n[Cancelled.]\n")
        input("Press Enter to continue...")
        return

    import shutil
    for f in save_files:
        f.unlink()
    for d in db_dirs:
        shutil.rmtree(d)

    print(f"\n[Deleted {len(save_files)} save(s) and {len(db_dirs)} embedding database(s).]\n")
    input("Press Enter to continue...")


def main():
    while True:
        print_banner()
        print("1) Start new campaign")
        print("2) World Lore Book")
        print("3) Delete saves")
        print("4) Quit")
        choice = input("\nChoice: ").strip()

        if choice == "1":
            campaign = setup_new_campaign()
            run_campaign(campaign)
            break
        elif choice == "2":
            show_lore_book()
        elif choice == "3":
            delete_saves()
        elif choice == "4":
            print("Farewell!")
            break
        else:
            print("Invalid choice.\n")


if __name__ == "__main__":
    main()
