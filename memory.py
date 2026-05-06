"""
Game memory — persists campaign state to JSON between sessions.

Stores:
  - NPC profiles (generated once, reused on repeat encounters)
  - Quest log
  - Player inventory and HP
  - Encounter history (concise summaries for DM context)
"""

import json
from pathlib import Path
from typing import Optional

SAVES_DIR = Path(__file__).parent / "data" / "saves"


class GameMemory:
    """
    Lightweight JSON-backed game state.
    One file per campaign, named after the campaign slug.
    """

    def __init__(self, campaign_name: str):
        SAVES_DIR.mkdir(parents=True, exist_ok=True)
        slug = campaign_name.lower().replace(" ", "_")
        self.path = SAVES_DIR / f"{slug}.json"
        self._data = self._load()

    def _load(self) -> dict:
        if self.path.exists():
            with open(self.path, "r") as f:
                return json.load(f)
        return {
            "campaign_meta": {},
            "character_sheet": None,
            "npcs": {},
            "quest_log": [],
            "inventory": [],
            "player_hp": 20,
            "encounter_history": [],
        }

    def save_campaign_meta(self, meta: dict):
        """Persist the campaign dict so it can be resumed later."""
        self._data["campaign_meta"] = meta
        self.save()

    def get_campaign_meta(self) -> dict:
        return self._data.get("campaign_meta", {})

    def get_character_sheet(self) -> Optional[dict]:
        return self._data.get("character_sheet")

    def save_character_sheet(self, sheet: dict):
        self._data["character_sheet"] = sheet
        if sheet.get("hp"):
            self._data["player_hp"] = sheet["hp"]
        if sheet.get("equipment"):
            self._data["inventory"] = sheet["equipment"]
        self.save()

    def save(self):
        with open(self.path, "w") as f:
            json.dump(self._data, f, indent=2)

    # ── NPC management ─────────────────────────────────────────────────────────

    def get_npc(self, name: str) -> Optional[dict]:
        """Return saved NPC profile dict, or None if never met before."""
        return self._data["npcs"].get(name)

    def save_npc(self, name: str, profile: dict):
        """Save or update an NPC profile."""
        self._data["npcs"][name] = profile
        self.save()

    def update_npc_notes(self, name: str, note: str):
        """Append a note to an existing NPC (e.g. 'gave player the map')."""
        if name in self._data["npcs"]:
            notes = self._data["npcs"][name].setdefault("notes", [])
            if note not in notes:
                notes.append(note)
            self.save()

    # ── Quest log ──────────────────────────────────────────────────────────────

    def add_quest(self, quest: str):
        if quest not in self._data["quest_log"]:
            self._data["quest_log"].append(quest)
            self.save()

    def get_quests(self) -> list:
        return self._data["quest_log"]

    # ── Encounter history ──────────────────────────────────────────────────────

    def add_encounter_summary(self, summary: str):
        """
        Add a concise one-line summary of a completed encounter.
        Capped at 20 entries to keep context window manageable.
        """
        self._data["encounter_history"].append(summary)
        if len(self._data["encounter_history"]) > 20:
            self._data["encounter_history"] = self._data["encounter_history"][-20:]
        self.save()

    def get_recent_history(self, n: int = 5) -> str:
        """Return last n encounter summaries as a formatted string for DM context."""
        recent = self._data["encounter_history"][-n:]
        if not recent:
            return ""
        lines = "\n".join(f"- {s}" for s in recent)
        return f"[RECENT HISTORY]\n{lines}\n[/RECENT HISTORY]"

    # ── Player state ───────────────────────────────────────────────────────────

    def get_player_state(self) -> dict:
        return {
            "hp": self._data["player_hp"],
            "inventory": self._data["inventory"],
        }

    def update_inventory(self, items: list):
        self._data["inventory"] = items
        self.save()

    def update_hp(self, hp: int):
        self._data["player_hp"] = hp
        self.save()

    def summary_string(self) -> str:
        """One-line state summary injected into DM context each turn."""
        state = self.get_player_state()
        inv = ", ".join(state["inventory"]) if state["inventory"] else "nothing"
        quests = "; ".join(self._data["quest_log"]) if self._data["quest_log"] else "none"
        return f"[PLAYER STATE] HP: {state['hp']} | Inventory: {inv} | Active quests: {quests}"
