# AI Dungeon Master — Project Report

**Course:** CMPSC 441 — Artificial Intelligence
**Project:** AI-Powered D&D Dungeon Master Chatbot
**World Setting:** Aethermoor — a post-collapse world of warring factions, ashen wastelands, and Void-touched magic

---

## 1. Base System Functionality

The system is a fully playable, turn-based Dungeons & Dragons campaign driven by a locally hosted large language model. Players create a character, choose a faction, and are dropped into a handcrafted quest with a living world that reacts to their choices. The game handles NPC conversations, combat encounters, and persistent story progress — all through natural language input. Supported scenarios include: DM narration, social NPC encounters, structured combat resolution, player stat tracking, session saving and resuming, and voiced narration.

---

## 2. Prompt Engineering and Model Parameter Choice

Each agent in the system — the Dungeon Master, NPCs, and the combat narrator — uses a carefully crafted role-specific prompt that defines exactly what that agent is responsible for and what it must never do. The DM prompt instructs the model to describe scenes only and never speak as an NPC, while the NPC prompt puts the model fully in character as a specific person with a defined personality and goal. Temperature is tuned per agent (DM: 0.8 for creative narration, NPC: 0.75 for consistent character, combat: 0.6 for precise tool use), and output length is capped to keep pacing tight. Routing tags embedded in the prompts act as a control mechanism — the model ends every response with a machine-readable tag that tells the system which agent to hand off to next.

---

## 3. Tools Usage

The game uses a dedicated tool server that exposes D&D mechanics as callable functions — dice rolls, damage calculation, skill checks, and flee attempts. During combat, an AI agent autonomously decides which tools to call, executes them, and uses the real results to narrate the outcome rather than inventing numbers. This means every attack roll is a genuine random dice result, not a hallucination. The tool server follows the Model Context Protocol (MCP), an open standard for connecting AI models to external capabilities.

---

## 4. Planning & Reasoning

Combat resolution uses a multi-step reasoning loop where the AI plans an action, calls a tool, observes the result, and then narrates — repeating this for every turn rather than generating a single response. Outside of combat, the system primes the DM with relevant world facts and past encounter summaries before each response, so its reasoning is grounded in what has already happened in the campaign. NPC and enemy stats are generated as structured objects before their scenes begin, giving the AI a consistent foundation to reason from. Together these layers ensure the AI is planning with real information rather than improvising from scratch each turn.

---

## 5. RAG Implementation

The system uses a vector database (ChromaDB) to store and retrieve world lore, NPC profiles, and encounter summaries. Before every DM response, the player's input is used to search for the most relevant pieces of stored knowledge, which are then injected into the model's context. This allows the DM to reference past events, recall NPC personalities from earlier sessions, and stay consistent with the world's lore without needing to fit everything into a single prompt. New information — like a generated NPC profile or the outcome of a fight — is automatically added to the database so it can be retrieved in future sessions.

---

## 6. Additional Tools / Innovation

The game features live voiced narration using the macOS text-to-speech system, with a deeper voice for the DM and a different voice for NPCs. Speech runs in the background so it never blocks the game, and pressing Enter to type immediately cuts it off — making it skippable with no delay. Players can toggle narration on or off mid-session with a simple command. This adds a layer of immersion that goes beyond text, reinforcing the distinct identity of each agent through audio.

---

## 7. Code Quality & Modular Design

The project is split into focused modules — one each for the DM loop, memory, RAG, character generation, TTS, and tool server — so each piece can be understood and modified independently. Dependencies are managed with `uv` and declared in a `pyproject.toml`, ensuring the project installs cleanly on any machine. All generated files (saves, embeddings, caches) are excluded from version control via `.gitignore`. The separation of prompt templates into JSON files means the AI's behaviour can be adjusted without touching Python code.
