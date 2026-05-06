"""
Fixed starting quests — two per faction.

Each quest has:
  - title / summary        : shown to the player
  - detail                 : the full opening scene injected into the DM system prompt
  - first_action           : the one concrete thing the player should do first
  - key_npcs               : named NPCs the DM should introduce, with personality hooks
  - enemies                : specific enemies that can appear and when
  - hidden_info            : secrets only the DM knows — revealed through play
"""

FACTIONS = {
    "1": "Iron Compact",
    "2": "Ember Covenant",
    "3": "Grey Veil",
    "4": "Wandering Kin",
}

FACTION_DESCRIPTIONS = {
    "Iron Compact":   "A coalition of warlords ruling through fear and iron. You value order, discipline, and power.",
    "Ember Covenant": "A rebel network of scholars and fighters hiding in the Ironwood. You fight for freedom over survival.",
    "Grey Veil":      "A secretive guild of assassins and information brokers. You serve whoever pays — loyalty is a commodity.",
    "Wandering Kin":  "Nomadic tribes who know every safe route across the Ashen Plains. You trust no faction and owe nothing to anyone.",
}

STARTING_QUESTS = {

    # ─────────────────────────────────────────────────────────────────────────
    "Iron Compact": [
        {
            "title":   "The Iron Tax",
            "summary": "Collect overdue taxes from the village of Ashford — but something is wrong there.",
            "detail": (
                "OPENING SCENE: You arrive at Ashford's gate alone on horseback at dusk. "
                "The village is unnervingly quiet — fires still burning, food still on tables — "
                "but the streets are empty. Village elder Dara meets you at the gate, wringing her hands. "
                "She hands over two of the three tax pouches immediately, which is strange; most elders stall. "
                "\n\nFIRST ACTION: Dara will ask you to step inside the gatehouse to 'discuss the third pouch.' "
                "The player must decide: go in and talk to Dara, search the village for the missing residents, "
                "or ignore it all, take the two pouches, and report back."
                "\n\nKEY NPCs: Dara (nervous, protective, will lie to shield the villagers but breaks under pressure), "
                "Finn (a Compact corporal hiding in the mill — he went rogue and tipped off the rebels, "
                "armed with a short sword, panicking), "
                "Mira (a young rebel courier hiding in a root cellar under the inn, carrying a sealed message)."
                "\n\nENEMIES: 3 Ember Covenant scouts are still in the village — they didn't get the signal to leave. "
                "They will only attack if cornered or if the player threatens Dara. "
                "At night, a Compact patrol of 4 soldiers arrives to 'check on progress' — they are Finn's enemies."
                "\n\nHIDDEN INFO (DM only): The third tax pouch is buried under the inn floor — Dara is stalling "
                "until the rebels finish leaving. The note Dara slips the player reads: "
                "'The captain who sent you is the one who tipped the rebels off in the first place.' "
                "Finn is the captain's nephew. The sealed message Mira carries names a Grey Veil mole "
                "inside Compact command. If the player delivers it to their captain, they're handing over "
                "an innocent person. If they keep it, it becomes leverage."
            ),
        },
        {
            "title":   "The Deserter",
            "summary": "Hunt down a Compact sergeant who fled with stolen intelligence — before the Grey Veil finds him first.",
            "detail": (
                "OPENING SCENE: You're briefed in a bare storage room by Captain Voss — no records, no witnesses. "
                "Sergeant Orvyn deserted three days ago with a coded ledger listing every Grey Veil mole in Compact ranks. "
                "Voss gives you a horse, two days of rations, and a hand-drawn map marking the last sighting: "
                "the ruins of the Old Fork trading post near the Scar's edge. You leave before dawn, alone."
                "\n\nFIRST ACTION: The player reaches the Old Fork ruin at midday. Tracks in the ash show two sets of boots "
                "— Orvyn's and someone else's, arriving after him. The player must decide whether to enter the ruin "
                "openly, approach from the collapsed eastern wall (Stealth DC 13), or call out."
                "\n\nKEY NPCs: Orvyn (injured left leg, exhausted, armed with a dagger, deeply regretful — "
                "he'll talk if the player doesn't immediately threaten him), "
                "Silt (Grey Veil shadow operative, already inside the ruin watching — will only reveal herself "
                "if cornered or if the player gets too close to the ledger), "
                "an unnamed Compact tracker two hours behind the player on the same road."
                "\n\nENEMIES: Silt will fight if the player tries to take the ledger without negotiating — "
                "she is fast, uses poison-tipped daggers (1d4 + DC 12 CON save or 1d6 poison), "
                "and will try to flee rather than die. "
                "Scar Crawlers (aberrant beasts from the Scar's edge) patrol at night — AC 11, HP 18, "
                "paralysing bite (DC 13 CON save)."
                "\n\nHIDDEN INFO (DM only): Orvyn didn't steal the ledger for money. He was blackmailed — "
                "someone has his daughter. The ledger is a fake; the real one is still in Compact HQ. "
                "Captain Voss knows the ledger is fake and sent the player to find out who made Orvyn run "
                "and what they know. Silt is not here to recover the ledger — she's here to kill Orvyn "
                "because he knows a name that would burn the entire Grey Veil."
            ),
        },
    ],

    # ─────────────────────────────────────────────────────────────────────────
    "Ember Covenant": [
        {
            "title":   "The Burning Feather",
            "summary": "Your first rebel mission goes wrong — your contact is captured and the safe house is blown.",
            "detail": (
                "OPENING SCENE: You enter Raven's Peak at noon through the east gate, dressed as a travelling merchant. "
                "The Black Swan tavern is on Coppersmith Row — a ten-minute walk. Handler Wren told you the contact, "
                "a scholar named Pip, would be at the bar wearing a red scarf. "
                "When you arrive, the stool is empty and the red scarf is on the floor near the back door. "
                "Barkeep Moss is cleaning glasses with his back to you, speaking just loud enough: "
                "'Don't order the house ale. Pip got taken an hour ago. Two soldiers, east barracks.' "
                "\n\nFIRST ACTION: The player must decide their first move: talk to Moss for more information, "
                "slip out and surveil the east barracks, try to pick the lock on the back-room door (Thieves' Tools DC 14), "
                "or find a Covenant contact somewhere else in the city."
                "\n\nKEY NPCs: Moss (cautious barkeep, Covenant sympathiser, knows the layout of the east barracks "
                "and which guard can be bribed — won't help beyond information), "
                "Pip (scholar, young, terrified, not trained for interrogation — has maybe 3 hours before he breaks; "
                "knows the safe house address and Wren's real name), "
                "Corporal Hane (the bribable guard — gambling debts, 40 silver will buy 20 minutes of 'distraction'), "
                "Wren (unreachable — but if the player finds a Covenant dead-drop in the market, there's a note "
                "with one line: 'The informant is inside the barracks with Pip.')."
                "\n\nENEMIES: 2 Compact soldiers at the barracks entrance (AC 14, HP 11 each, alert). "
                "Inside: Interrogator Vance — a Grey Veil freelancer hired by the Compact (AC 13, HP 22, "
                "rapier + Intimidation +6). Vance will negotiate before fighting if the player has leverage."
                "\n\nHIDDEN INFO (DM only): The informant who betrayed Pip is Moss's son — conscripted into the Compact "
                "six months ago, he fed them the Black Swan's function to protect himself. "
                "Moss doesn't know. If Pip is rescued, he will eventually reveal the informant's name. "
                "Wren's note in the dead-drop is three days old — she left it before Pip was taken. "
                "Pip is not the only prisoner; there is a second Covenant agent in the adjacent cell "
                "who has been there for two weeks and knows the location of a Covenant weapons cache."
            ),
        },
        {
            "title":   "The Void Runner",
            "summary": "Escort a Void-touched child out of Compact territory before she's conscripted as a weapon.",
            "detail": (
                "OPENING SCENE: You receive the mission at dusk in a Covenant safehouse — a rough map, "
                "a name (Lena), a farm location two miles south of the Ashford checkpoint, and a warning: "
                "'She doesn't know how to control it. Don't startle her.' "
                "You have until dawn — Compact trackers are already looking for missing soldiers "
                "at the checkpoint Lena erased. You leave immediately on foot."
                "\n\nFIRST ACTION: You reach the farm in the dark. A lantern is lit in the barn. "
                "The farmhouse door is open but no one is visible. "
                "The player can approach the barn (soft crying audible), "
                "knock on the farmhouse door, or scout the perimeter first (Perception DC 12 spots "
                "a Compact scout watching the road from a ditch 60 feet east)."
                "\n\nKEY NPCs: Lena (12, terrified, Void-touched — she can involuntarily displace small objects "
                "when panicked; treat as a fragile NPC who must be kept calm or her powers may trigger), "
                "Aldric (her father — loves her but is convinced she'll be killed either way; "
                "needs to be persuaded with Persuasion DC 15 or a promise the player can keep), "
                "Sister Calla (a Covenant healer waiting at the Ironwood safe house — "
                "if the player reaches her, she can stabilise Lena's abilities)."
                "\n\nENEMIES: Compact Scout (in the ditch — AC 12, HP 9; if not handled quietly, he signals 4 more "
                "soldiers on the road, arriving in 6 rounds). "
                "At the Plains crossing: a Bone Stalker — a predator that hunts by sound, AC 13, HP 26, "
                "blinded by bright light, bite does 2d6 (DC 14 STR save or grappled). "
                "Lena's power will flare if she sees it — roll 1d6 on the Void Surge table each turn she's scared."
                "\n\nHIDDEN INFO (DM only): The Compact already know about Lena — they were not tracking the soldiers, "
                "they were tracking her. A Grey Veil broker sold Lena's location to the Compact a week ago. "
                "The Void Surge table: 1 — silence in 30ft radius; 2 — nearby metal buckles; "
                "3 — one creature within 10ft vanishes for 1 round (harmless); "
                "4 — Lena screams and every enemy in 60ft is alerted; "
                "5 — blinding flash, all creatures within 20ft make DC 13 CON or blinded 1 round; "
                "6 — Lena passes out, must be carried (movement halved)."
            ),
        },
    ],

    # ─────────────────────────────────────────────────────────────────────────
    "Grey Veil": [
        {
            "title":   "The Wrong Side of the Veil",
            "summary": "You've been burned by your own guild. Stranded in rebel territory, you need to get out alive.",
            "detail": (
                "OPENING SCENE: You wake up in a hay loft inside an Ember Covenant camp — bandaged, "
                "weaponless, and being watched by a scarred veteran named Sable who is sharpening a knife. "
                "'You had Veil cipher marks on your boots,' she says without looking up. "
                "'I cut them off. The others think you're a deserter. For now, that's what you are.' "
                "She slides your confiscated dagger across the floor to you. 'You want to leave alive, "
                "you work for it. One job. Then you're gone.'"
                "\n\nFIRST ACTION: Sable's job: retrieve a stolen supply manifest from a Compact courier "
                "expected at the crossroads in two hours. The player can agree, try to negotiate terms "
                "(Persuasion DC 16, Sable respects directness not flattery), "
                "or attempt to slip out of camp now (Stealth DC 17, two guards on the perimeter)."
                "\n\nKEY NPCs: Sable (Covenant lieutenant — dangerous, intelligent, does not trust easily; "
                "if the player earns her respect she becomes a neutral ally, not a friend), "
                "Dex (young Covenant scout assigned to shadow the player — idealistic, bad liar, "
                "easy to manipulate or genuinely win over), "
                "The Courier — Compact corporal Harlen (carrying the manifest + a personal letter "
                "that reveals he's been selling troop movements to the Grey Veil for six months)."
                "\n\nENEMIES: Harlen has a Compact escort of 2 soldiers (AC 13, HP 10 each). "
                "At the crossroads: a Grey Veil shadow sent to kill the player is watching from the tree line — "
                "AC 15, HP 20, poisoned crossbow bolt (1d6 + DC 13 CON or poisoned for 1 hour). "
                "The shadow will not engage in camp; she waits until the player is alone."
                "\n\nHIDDEN INFO (DM only): Sable already knows the player is Grey Veil — she let them keep "
                "the dagger as a test. If the player uses a Veil-specific combat technique (called shots, "
                "poison, distraction kills) she will know immediately. "
                "The letter Harlen carries names the player's own handler as the Grey Veil contact "
                "who burned them — meaning the player's handler set them up deliberately. "
                "The shadow operative has orders from that same handler: kill the player, "
                "recover the letter, and make it look like Covenant work."
            ),
        },
        {
            "title":   "The Ledger",
            "summary": "Recover a stolen Grey Veil ledger from a black-market auction at the Black Swan — or destroy it.",
            "detail": (
                "OPENING SCENE: You arrive at Raven's Peak with one hour before the Black Swan opens for the night. "
                "Your handler's last message was three words: 'Ledger. Swan. Tonight.' "
                "The ledger contains the real identities of every active Veil operative. "
                "In the wrong hands it ends the guild. You have: your weapons, a pouch of 80 silver, "
                "and a small vial of contact adhesive (sticks paper together permanently — burns with fire). "
                "\n\nFIRST ACTION: The player enters the Black Swan. Three buyers are already there — "
                "visible at separate tables. Orvyn, the nervous deserter with the ledger, sits at the bar "
                "with a drink he hasn't touched. The player must assess the room and decide on an approach "
                "before Orvyn's contact arrives in 30 minutes to begin bidding."
                "\n\nKEY NPCs: Orvyn (Compact deserter — scared, not greedy, took the ledger by accident "
                "and just wants enough money to disappear; can be convinced to hand it over if the player "
                "offers safety instead of silver — Persuasion DC 13 if approached non-threateningly), "
                "Kira (Iron Compact intelligence officer posing as a merchant — AC 12, HP 16, "
                "pistol crossbow hidden under her coat; her bid is 300 silver), "
                "Brand (independent information broker — fat, jovial, genuinely dangerous — "
                "he knows who the player is and will use that as a bargaining chip), "
                "Moss the barkeep (Grey Veil asset — will cause a distraction on request, once, no questions asked)."
                "\n\nENEMIES: If bidding starts, Kira will not let the ledger leave without a fight. "
                "Brand has 2 bodyguards positioned at the exits (AC 12, HP 14 each). "
                "Outside: a Compact patrol of 4 soldiers passes every 20 minutes — "
                "any combat noise draws them in."
                "\n\nHIDDEN INFO (DM only): The ledger is encoded — Orvyn cannot read it and neither can Kira. "
                "There are only three people alive who can decode it; one of them is Moss. "
                "Brand already made a copy of two pages before tonight — he doesn't need the full ledger to cause damage. "
                "The real purpose of the player's mission, which their handler didn't say: "
                "kill Orvyn regardless of the ledger outcome — he knows something about the handler personally "
                "that cannot be allowed to surface."
            ),
        },
    ],

    # ─────────────────────────────────────────────────────────────────────────
    "Wandering Kin": [
        {
            "title":   "The Dead Route",
            "summary": "Your tribe's only safe crossing is compromised — something from the Scar has moved in.",
            "detail": (
                "OPENING SCENE: You leave the tribe's camp before dawn on foot. "
                "Elder Mast presses a carved bone token into your hand — a Kin ward against Scar influence. "
                "'If the scouts drew the symbol willingly, burn it. If they drew it in sleep, run.' "
                "The Northern Fork's first water stop is six hours east. "
                "Three hours in, you cross into the outer Ashen Plains — and find your first scout, Rhen, "
                "sitting cross-legged in the ash, eyes open, drawing the symbol in the ground over and over. "
                "He does not respond to his name. He is breathing."
                "\n\nFIRST ACTION: The player must interact with Rhen — try to wake him (Medicine DC 12), "
                "study the symbol (Arcana DC 14 or History DC 11 recognises it as a Scar anchor mark, "
                "used to fix a Void entity to a location), or press on to the water stop. "
                "Rhen will attack if touched without first completing a successful Medicine or Persuasion check."
                "\n\nKEY NPCs: Rhen (compromised scout — not hostile by nature, fighting the influence; "
                "if freed he remembers fragments of what he saw at the water stop: 'something standing in the well'), "
                "Thresh (second missing scout — found at the water stop itself, fully lucid but refusing to move "
                "and insisting everything is fine despite the dried blood on his hands), "
                "the Watcher (an ancient Scar entity anchored to the first well — "
                "it does not speak, it offers — whispers a single promise to each person who approaches: "
                "something they actually want; accepting triggers Scar influence)."
                "\n\nENEMIES: Ash Wraiths — Void-tainted spectres drawn to the anchor mark, AC 12, HP 16, "
                "incorporeal (resistant to non-magical damage), cold touch 1d8 + DC 12 CON or speed halved. "
                "They appear at dusk and retreat at dawn. "
                "The Watcher (if the anchor mark is destroyed): AC 16, HP 40, "
                "cannot be killed — only driven back through the Scar rift. "
                "Rhen (if touched without freeing him first): AC 11, HP 14, "
                "attacks in a fugue state, stops if knocked unconscious."
                "\n\nHIDDEN INFO (DM only): The Watcher is not malicious — it is lost. "
                "It anchored itself to the well trying to understand water, which does not exist in the Scar. "
                "It can be communicated with through the anchor symbol — drawing it deliberately and calmly "
                "opens a non-verbal exchange. The entity's 'offer' to the player: "
                "it will leave if the player brings it a living flame (fire that has never gone out — "
                "the tribe's sacred hearth fire qualifies). Thresh is not influenced — "
                "he is protecting the Watcher because it showed him his dead sister and he is not ready to let go."
            ),
        },
        {
            "title":   "The Map Debt",
            "summary": "An old trade debt is called in — deliver an unknown package across Compact lines, no questions asked.",
            "detail": (
                "OPENING SCENE: Elder Mast places a sealed iron box on the table in front of you — "
                "the size of a large book, locked with a mechanism none of the Kin recognise. "
                "It is warm to the touch and has been warm since it arrived. "
                "'Four days to the Ironwood edge. Ask for Sable. Do not open it. Do not let anyone take it.' "
                "You leave at first light. Six hours into the journey a Compact checkpoint is blocking the road "
                "that didn't exist yesterday — four soldiers and a sergeant with a list. "
                "\n\nFIRST ACTION: The checkpoint. The sergeant is checking names against the list, not faces. "
                "Options: talk your way through (Deception DC 13 or Persuasion DC 15 with a plausible story), "
                "take the long route around through the Gully (adds half a day, higher chance of predator encounter), "
                "or wait and watch (Perception DC 11 notices the sergeant pocket a small Grey Veil token "
                "after checking someone through — he's on their payroll)."
                "\n\nKEY NPCs: Sergeant Dael (the checkpoint officer — on Grey Veil payroll, "
                "will wave the player through if shown a specific Veil hand sign; "
                "if the player doesn't know the sign, he'll demand to inspect the box), "
                "Lira (a Wandering Kin trader the player recognises, heading the same direction — "
                "she knows the Gully route intimately and will travel with the player if asked; "
                "she is not what she says she is), "
                "Sable (at the Ironwood edge — when the player delivers the box, "
                "she opens it with a key from around her neck; "
                "inside is a small iron sphere covered in Void script, still warm)."
                "\n\nENEMIES: On the Gully route: Canyon Eel — ambush predator, AC 13, HP 22, "
                "constrict attack 2d6 + grappled (DC 14 STR to escape). "
                "Day 3: a group of 3 Grey Veil operatives stops the player on the road — "
                "they want the box and know what's inside; "
                "they will fight if not given a reason to stand down (Intimidation DC 17 or Veil credentials). "
                "Lira is their handler — she has been guiding the player toward an ambush."
                "\n\nHIDDEN INFO (DM only): The box contains a Void anchor — the same type of mechanism "
                "that is keeping the Watcher in the Northern Fork (Quest 1 of Wandering Kin). "
                "Sable is not Covenant — she is a Void scholar who collects these objects to study them. "
                "The Grey Veil operatives were not sent to steal it — they were sent to destroy it "
                "because their handler knows what happens when a Void anchor is given to someone "
                "who knows how to activate it. The original map debt was manufactured — "
                "Elder Mast was deceived. The real person who called in the debt is Lira."
            ),
        },
    ],
}
