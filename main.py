"""
AI D&D Dungeon Master — Entry Point
"""

from dm_agent import run_campaign

DIVIDER = "═" * 50


def print_banner():
    print(f"\n{DIVIDER}")
    print("       AI DUNGEON MASTER — D&D 5e")
    print(f"{DIVIDER}\n")


def prompt(label: str, default: str = "") -> str:
    value = input(f"{label} [{default}]: ").strip() if default else input(f"{label}: ").strip()
    return value if value else default


def setup_new_campaign() -> dict:
    print("\n--- New Campaign Setup ---\n")
    campaign_name   = prompt("Campaign name",   "The Iron Tide")
    player_name     = prompt("Your name",       "Adventurer")
    character_name  = prompt("Character name",  "Kael")
    character_class = prompt("Character class", "Fighter")
    world_description = prompt(
        "Describe the world (one sentence)",
        "A steampunk world of floating iron islands above a mercury sea, ruled by corrupt sky-lords."
    )

    return {
        "campaign_name":     campaign_name,
        "player_name":       player_name,
        "character_name":    character_name,
        "character_class":   character_class,
        "world_description": world_description,
    }


def main():
    print_banner()

    print("1) Start new campaign")
    print("2) Quit")
    choice = input("\nChoice: ").strip()

    if choice == "1":
        campaign = setup_new_campaign()
        run_campaign(campaign)
    else:
        print("Farewell!")


if __name__ == "__main__":
    main()
