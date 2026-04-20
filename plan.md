# Project Plan: AI D&D Dungeon Master Chatbot

## Project Overview

A fully AI-driven Dungeon Master for Dungeons & Dragons. Players can create accounts, build characters and worlds, run campaigns with NPC/monster encounters, roll dice via tool calls, query D&D lore via RAG, and interact with a multi-agent system powered by Ollama LLMs.

---

## Use Case Diagram Summary

From the use case diagram, the system has two user types and two AI back-ends:

| Actor | Role |
|---|---|
| New Player | Register, create character & world, start campaign |
| Registered Player | Log in, load/continue campaign, make decisions |
| Ollama LLM | Handles all natural language generation |
| RAG Database | Provides D&D lore context for story & decisions |

**Core use cases:**
- Create Account → UserInfo Database
- Log In → Load existing campaigns
- Start Campaign → Create Character + Create World (both `<<include>>`)
- Make a Decision/Action → includes dice rolls; extends to Create NPC/Monster
- Request Lore / Story Review → extends campaign via RAG

---

## Rubric Requirements → What to Build → Lab Mapping

### 1. Base System Functionality (30 pts)
**What:** The AI system runs without errors and handles a defined set of scenarios.

**Scenarios the system handles:**
1. Player inputs a free-form action → DM narrates result with d20 roll
2. DM routes to NPC agent when player meets a friendly NPC
3. DM routes to enemy/combat agent when player meets a monster
4. Player creates a new character via structured generation
5. Player creates a new campaign world
6. Player loads a saved campaign and resumes

**Lab Mapping:**
- **Lab 03** — Core DM chat loop, system prompt engineering, Ollama `chat()` API
- **Lab 04** — Multi-agent template routing (DM → NPC agent, DM → Enemy agent) using `AgentTemplate`

**TODO:**
- [ ] Integrate lab03 + lab04 into a unified entry point (`main.py`)
- [ ] Add scenario list to final report

---

### 2. Prompt Engineering and Model Parameter Choice (10 pts)
**What:** Justify temperature/max_tokens for each scenario; use effective system/role prompts.

**Lab Mapping:**
- **Lab 03** — `temperature: 0.7`, `max_tokens: 256` for narrative DM; seed for reproducibility
- **Lab 04** — Separate JSON templates (`lab04_dm.json`, `lab04_npc.json`, `lab04_enemy.json`) each with tuned parameters and role-specific system prompts

**TODO:**
- [ ] Document each template's parameter rationale in the report
- [ ] Add a higher temperature (0.9) for creative NPC/world-building; lower (0.3) for structured character generation

---

### 3. Tools Usage (15 pts)
**What:** Demonstrate tool calling (dice rolls, database lookups, web search, etc.)

**Lab Mapping:**
- **Lab 05** — `roll_for(skill, dc, player)` tool called by LLM via `tool_calls`; `tool_tracker` decorator logs usage
- **Lab 11** — MCP server exposes D&D tools (dice roll, character stats, damage calc) consumed by LangGraph ReAct agent

**TODO:**
- [ ] Expand MCP server (`lab11/mcp_server.py`) with at least: `roll_dice`, `lookup_character_stat`, `calculate_damage`
- [ ] Wire lab05 dice tool into the main campaign loop so the DM calls it on combat/skill checks

---

### 4. Planning & Reasoning (15 pts)
**What:** Multi-step reasoning (chain-of-thought), coherent conversation planning.

**Lab Mapping:**
- **Lab 06** — Pydantic structured output forces the LLM to reason into validated schemas (`CharacterSheet`, `MonsterStats`, `Encounter`)
- **Lab 11** — LangGraph `create_react_agent` handles the ReAct tool-calling loop automatically (plan → act → observe → repeat)

**TODO:**
- [ ] Use `generate_encounter()` from lab06 to pre-plan combat encounters before the DM narrates them
- [ ] Use the LangGraph ReAct agent as the primary DM backbone so it can chain: retrieve lore → roll dice → narrate outcome

---

### 5. RAG Implementation (10 pts)
**What:** Retrieval-augmented generation to maintain lore and world context.

**Lab Mapping:**
- **Lab 08** — ChromaDB + `nomic-embed-text` embeddings + `llama3.2` for generation; data sources: `dnd_character_classes.txt`, `dnd_magic_items.txt`

**TODO:**
- [ ] Expand RAG data (`lab08/data/`) with campaign-specific lore files (world lore, quest notes, NPC backstories)
- [ ] Hook RAG retrieval into the DM prompt pipeline: before every DM response, retrieve top-3 relevant lore chunks and inject into context
- [ ] Persist ChromaDB collection between sessions (use `PersistentClient` instead of ephemeral)

---

### 6. Additional Tools / Innovation (10 pts)
**What:** At least one creative add-on (TTS, image generation, etc.)

**Options (pick ≥1):**
- **NPC image generation** via `ollama` multimodal model or Stable Diffusion API when a new NPC is created
- **Text-to-speech narration** using `pyttsx3` or `elevenlabs` for DM dialogue
- **Web search tool** in MCP server to look up official D&D rules on-the-fly

**Lab Mapping:**
- **Lab 11** — MCP server is the natural extension point for any new tool

**TODO:**
- [ ] Add one innovation tool to MCP server (recommended: TTS with `pyttsx3` — offline, no API key needed)
- [ ] Document clearly in report: what it does, why it was chosen, demo scenario

---

### 7. Code Quality & Modular Design (10 pts)
**What:** Clean, documented, modular Python; good version control; env management.

**Lab Mapping:**
- **`util/`** — Shared `llm_utils.py`, `base.py`, `player.py`, `game.py`, `dndnetwork.py`
- **`pyproject.toml` / `uv.lock`** — Dependency management via `uv`
- All labs import from `util/` via `sys.path` to avoid duplication

**TODO:**
- [ ] Create `project/` folder at repo root with clean final project files (separate from lab files)
- [ ] Add docstrings to all public functions (follow lab08 style)
- [ ] Write a `README.md` in `project/` with setup instructions
- [ ] Keep commits atomic and descriptive

---

## Final Project File Structure (Target)

```
project/
├── main.py              # Entry point: login/register → campaign menu
├── dm_agent.py          # LangGraph ReAct DM agent (lab11 backbone)
├── character.py         # Character/monster generation (lab06 Pydantic)
├── rag.py               # RAG pipeline (lab08 ChromaDB)
├── tools/
│   └── mcp_server.py    # MCP tools: dice, stats, damage, TTS (lab11)
├── templates/
│   ├── dm.json          # DM system prompt template (lab04)
│   ├── npc.json         # NPC agent template
│   └── enemy.json       # Enemy/combat agent template
├── data/
│   ├── lore/            # D&D lore .txt files for RAG (lab08)
│   └── saves/           # Persistent campaign save files
└── README.md
```

---

## Lab → Requirement Quick Reference

| Lab | Primary Requirement | Secondary Requirement |
|---|---|---|
| Lab 02 | Code Quality (Python foundations) | — |
| Lab 03 | Base System (DM chat loop) | Prompt Engineering |
| Lab 04 | Base System (multi-agent routing) | Prompt Engineering (templates) |
| Lab 05 | Tools Usage (dice rolling) | Base System (combat) |
| Lab 06 | Planning & Reasoning (structured output) | Base System (character/encounter gen) |
| Lab 08 | RAG Implementation | Base System (lore queries) |
| Lab 11 | Tools Usage (MCP) + Planning & Reasoning (ReAct) | Additional Tools / Innovation |

---

## Priority Order

1. **Core loop working** — lab03 + lab04 integrated, all 6 scenarios runnable (Base System)
2. **RAG hooked in** — lab08 ChromaDB persistent, injected into DM context (RAG)
3. **Dice tool live** — lab05 + lab11 MCP dice tool wired into combat (Tools)
4. **Structured generation** — lab06 character/encounter Pydantic used at campaign start (Planning)
5. **Innovation add-on** — TTS or NPC image gen via MCP (Additional Tools)
6. **Polish** — docstrings, README, report writeup (Code Quality)
