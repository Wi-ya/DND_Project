# Lab 14 — Project Progress Submission

## Use Case Diagram

![Use Case Diagram](images/use-case-diagram.png)

---

## Completed Use Case: Start Campaign → Make a Decision/Action

### What Was Implemented

The core campaign loop is function. There is more to be improved for the main campaign loop and once I add more features, I have to change my templates and system prompts, but it works well for now.

**Start Campaign**
- Players set up a new campaign by providing a campaign name, character name, character class, and a one-sentence world description (if none is provided: defaults are given)
- The DM agent initializes with this context and opens the adventure with scene-setting narration

**Make a Decision/Action**
- Players type free-form actions (e.g., "I walk into the tavern", "I attack the guard")
- Might feel too general at the start, but once player meets first npc or enemy it will feel straigtforward. Need to implement player stats and character specific information to make it feel more natural.
- The DM narrates the result in second person, driven by `llama3.2` via Ollama
- The DM uses structured routing tags embedded in its responses to signal what happens next:
  - `[NPC: <name>]` — triggers a friendly NPC sub-agent with that character
  - `[COMBAT: <name>]` — triggers a combat sub-agent with dice rolling
  - `[CONTINUE]` — story continues normally

**Create NPC/Monster (via routing)**
- When the DM introduces a friendly character, an NPC sub-agent takes over with a distinct personality and goal
- The NPC converses naturally and signals end of encounter with `[END_ENCOUNTER]`, returning control to the DM

**Combat Resolution + Automated Dice Roll**
- When combat is triggered, a combat sub-agent takes over
- Players can type `attack`, `flee`, or a custom action
- A d20 is rolled automatically; the result is passed to the combat agent which narrates the outcome
- Combat ends when the enemy outputs `[ENEMY_DEFEATED]` or `[PLAYER_FLED]`
- After combat, the DM resumes the story with context about what happened

### Key AI Methods/Features Used

| Tool Use (Dice) | `dm_agent.py` — `roll_d20()` called on attack/flee actions |
| LLM (Ollama) | `util/llm_utils.py` — `AgentTemplate` drives all chat turns |
| Templates | `template/...` — There are currently 3 templates (game master, npc and enemy) |

### How to Run

```bash
cd dnd-project
uv run python main.py
```
