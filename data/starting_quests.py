"""
Fixed starting quests — one set per faction.
Each quest gives the DM a detailed scene, objective, and complications to work from.
"""

FACTIONS = {
    "1": "Iron Compact",
    "2": "Ember Covenant",
    "3": "Grey Veil",
    "4": "Wandering Kin",
}

FACTION_DESCRIPTIONS = {
    "Iron Compact": "A coalition of warlords ruling through fear and iron. You value order, discipline, and power.",
    "Ember Covenant": "A rebel network of scholars and fighters hiding in the Ironwood. You fight for freedom over survival.",
    "Grey Veil": "A secretive guild of assassins and information brokers. You serve whoever pays — loyalty is a commodity.",
    "Wandering Kin": "Nomadic tribes who know every safe route across the Ashen Plains. You trust no faction and owe nothing to anyone.",
}

# Each faction has 2 starting quests to choose from
STARTING_QUESTS = {
    "Iron Compact": [
        {
            "title": "The Iron Tax",
            "summary": "Collect overdue taxes from the village of Ashford — but something is wrong there.",
            "detail": (
                "You are a low-ranking Compact soldier sent to collect three months of overdue taxes "
                "from Ashford, a small village on the edge of the Ashen Plains. Your commanding officer "
                "warned you the villagers have been 'difficult.' When you arrive, the village looks "
                "abandoned — but fires are still burning and food is still on tables. The village elder, "
                "an old woman named Dara, meets you at the gate alone. She is hiding something. "
                "Ember Covenant rebels were sheltering here. Some may still be inside. "
                "Your orders are clear: collect the taxes and report any rebel activity. "
                "But Dara slips you a note that reads: 'The captain who sent you is the one who tipped them off.'"
            ),
        },
        {
            "title": "The Deserter",
            "summary": "Hunt down a Compact soldier who fled with stolen intelligence — before the Grey Veil finds him first.",
            "detail": (
                "A Compact sergeant named Orvyn deserted three days ago, taking a coded ledger that "
                "lists every Grey Veil informant embedded in Compact ranks. If the Veil recovers it "
                "first, dozens of Compact officers will be compromised. You've been sent alone — "
                "officially this mission doesn't exist. Your last confirmed sighting of Orvyn puts him "
                "in the ruins of a collapsed trading post near the Scar's edge. He's injured, scared, "
                "and armed. What he knows about why he really ran might change everything you thought "
                "about who you serve."
            ),
        },
    ],
    "Ember Covenant": [
        {
            "title": "The Burning Feather",
            "summary": "Your first rebel mission goes wrong — your contact is captured and the safe house is blown.",
            "detail": (
                "You've just been accepted into the Ember Covenant after months of vetting. Your handler, "
                "a woman called Wren, gives you your first real mission: carry a sealed message to a "
                "contact at the Black Swan tavern in Raven's Peak, then escort them to a safe house in "
                "the Ironwood. Simple. Except when you arrive at the tavern, your contact — a young "
                "scholar named Pip — has already been taken by Compact soldiers. The bartender, Moss, "
                "whispers that Pip was betrayed by someone inside the Covenant. The safe house address "
                "is in Pip's pocket. You have maybe two hours before Compact interrogators get it out of him. "
                "Wren is unreachable. You're on your own."
            ),
        },
        {
            "title": "The Void Runner",
            "summary": "Escort a Void-touched child out of Compact territory before she's conscripted as a weapon.",
            "detail": (
                "A farmer contacted the Covenant with a desperate plea: his daughter, age twelve, "
                "manifested Void-touched abilities three days ago — she made a Compact checkpoint "
                "disappear. The Iron Compact will be hunting her within hours once the missing soldiers "
                "are reported. You must reach the farm on the edge of the Ashen Plains, convince the "
                "father to let her go, and get the girl to a Covenant safe house in the Ironwood "
                "before Compact trackers close in. The girl, Lena, is terrified and her powers are "
                "unstable. She doesn't fully trust you. The route through the Plains at night is "
                "dangerous for reasons that have nothing to do with soldiers."
            ),
        },
    ],
    "Grey Veil": [
        {
            "title": "The Wrong Side of the Veil",
            "summary": "You've been burned by your own guild. Stranded in rebel territory, you need to get out without blowing your cover.",
            "detail": (
                "Three days ago you completed a clean assassination job — a Compact supply officer "
                "skimming from the war fund. Standard Grey Veil contract. Then your employer tried to "
                "kill you to tie off loose ends. You escaped, but barely, and now you're stuck deep in "
                "Ember Covenant territory with no money, no contacts, and a face that Compact soldiers "
                "will recognise. The rebels think you're a deserter. Their leader, a sharp-eyed veteran "
                "named Sable, is suspicious but hasn't made you yet. You need to earn enough trust to "
                "get escorted to the Ironwood's edge — without revealing you're the person who "
                "assassinated two of their allied merchants last year on a different contract. "
                "Someone in this camp knows your real name."
            ),
        },
        {
            "title": "The Ledger",
            "summary": "Recover a stolen Grey Veil ledger before it reaches the Iron Compact — or destroy it.",
            "detail": (
                "The Grey Veil's most sensitive asset is a ledger encrypted in a dead language — "
                "it contains the real names of every Veil operative embedded across all factions. "
                "A Compact deserter stole it three days ago, not knowing what he had, and is trying "
                "to sell it to the highest bidder in Raven's Peak. Your handler has given you one "
                "instruction: do not let the Compact read that ledger. Recovery is preferred. "
                "Destruction is acceptable. The deserter, Orvyn, is meeting buyers tonight at the "
                "Black Swan. Two of the bidders are already in the tavern. One of them might be "
                "a Veil operative who's gone rogue. Trust no one at that table."
            ),
        },
    ],
    "Wandering Kin": [
        {
            "title": "The Dead Route",
            "summary": "Your tribe's safest path across the Ashen Plains is blocked — something is coming out of the Scar.",
            "detail": (
                "For three generations your tribe has used the Northern Fork route across the Ashen "
                "Plains — a three-day crossing with three known water stops and no Compact checkpoints. "
                "Two days ago your scouts came back wrong. Not injured. Not scared. Wrong. They remember "
                "leaving but have no memory of the route. One of them keeps drawing the same symbol in "
                "the dirt. The tribe elder believes something from the Scar has moved into the Northern "
                "Fork. The tribe cannot stay — Compact patrols are pushing south and water is running out. "
                "You've volunteered to scout the first water stop and find out what's happening before "
                "the tribe commits to the crossing. You are going in alone. You are not to approach the Scar."
            ),
        },
        {
            "title": "The Map Debt",
            "summary": "An old trade debt is called in — deliver a package across Compact lines, no questions asked.",
            "detail": (
                "Ten years ago your tribe elder made a deal with a Grey Veil contact: safe passage "
                "maps in exchange for a future favour, no questions asked. Today the favour is called in. "
                "A sealed iron box must be delivered to a contact named Sable at the edge of the Ironwood "
                "— four days travel through Compact-controlled territory. You don't know what's in the box. "
                "Your elder doesn't know either. The Veil contact who gave the original maps is dead. "
                "Compact patrols have been doubled on that road this week for reasons no one will explain. "
                "Somewhere between here and the Ironwood, someone is going to try to take that box from you."
            ),
        },
    ],
}
