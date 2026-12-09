# Dungeons, late: Acts 3 and 4 and the main-story places

## Summary

- 15 dungeons, one hut and 6 regions: Kriegspire, Eel Infested Waters, Hermit's Isle, Dragonsand, Paradise Valley,
  Sweet Water, and the main line from the crystal race to the Control Center.
- 10 story quests, 4 directives, 2 remarks. The three castles differ: Kriegspire is an auction, Alamos a pursuit,
  Darkmoor a bargain with the dead before the Four return.
- Three council seats are denied here: Temper's (Hold the Outpost), Stromgard's (Keep the winter: the Hermit dies
  before the Four reach him) and Silvertongue's (The Traitor's Proof).
- The Four are fought only in Meeting 3, at the Supreme Temple of Baa. Elsewhere they are traces and clocks.
- Numbers follow BALANCE.md, "Final numbers". Three `z` maps are in this file; twelve others are test rooms.

## Everything in this file

| Name | Stem | Region | Act | Kind | Quest |
|---|---|---|---|---|---|
| Kriegspire | `outb1` | region | 3 | remark | none |
| Eel Infested Waters | `oute1` | region | 3 | remark | none (the sword in the stone) |
| Hermit's Isle | `outa3` | region | 3 | remark | none |
| Dragonsand | `outb3` | region | 4 | remark | none (the Shrine of the Gods) |
| Paradise Valley | `outa2` | region | 4 | remark | none |
| Sweet Water | `outa1` | region | home | remark | none |
| Devil Outpost | `zdwj02` | Kriegspire | 3, first | story (council: Temper) | Hold the Outpost |
| The Hermit's Hut | `outb1`, house 1451 | Kriegspire | 3 | story (council: Stromgard) | Keep the winter |
| Superior Temple of Baa | `6t7` | Kriegspire | 3 | story (Silvertongue's seat) | The Traitor's Proof |
| Gharik's Forge | `6d18` | New Sorpigal | 3 | directive | The Hourglass |
| Agar's Laboratory | `6d19` | Kriegspire | 3 | directive | The Fleshmaker |
| Castle Kriegspire | `cd3` | Kriegspire | 3 | story | The Bull's Price |
| Castle Alamos | `cd1` | Eel Infested Waters | 3 | story | The Door to Silver Cove |
| Castle Darkmoor | `cd2` | Mire of the Damned | 3 | story | The Book of Liches |
| Dragon's Lair | `zddb01` | Mire of the Damned | 3, late | directive | The Paladin's Trophy |
| Supreme Temple of Baa | `6t6` | Hermit's Isle | 3, last | story | The Fourth Crystal |
| Caves of the Dragon Riders | `6d20` | Kriegspire | 4 | directive | Empty Saddles |
| Tomb of VARN | `pyramid` | Dragonsand | 4 | story | The Captain's Cube |
| New World Computing | `znwc` | Dragonsand | 4 | remark | none |
| Oracle of Enroth | `oracle` | Free Haven | 4 | story | Silence the Oracle |
| Control Center | `sci-fi` | under the Oracle | 4 | story | The Weapons of the Enemy |
| The Hive | `hive` | Sweet Water | home, 5 | remark | none here |

## How to read the entries

- **Stance.** Friendly: devils, and Baa's own (every cleric of Baa; the druids and sorcerers of `6t7`; Marcus's
  sorcerers in `6d18`). Possible vassals, three lairs only: Agar's creatures in `6d19`, the minotaurs of `cd3`,
  the dead of `cd2`. Everything else is hostile; dragons, titans and the Ancients' guards serve no one.
- **Vassals.** A vassal lair is safe to walk through. Its residents never fight in the party's battles.
- **The Four** are fought only in Meeting 3 (`6t6`, BATTLES.md). Everywhere else in this file they are traces.
- **Clocks.** There are two, both of 14 days (BALANCE.md). *The set day* of a council counter or of the letter
  is 14 days after the Queen gives the quest. *The castle clock* of a race inside a castle runs from the party's
  first step inside: Castle Kriegspire and Castle Darkmoor have one, Castle Alamos has none. When a clock runs
  out the Four have been and gone: the party loses the reward and the Four gain what the entry says. The Voice
  then says README's line: "You are late. The Four have been and gone."
- **Castle crystals** share no calendar. When the party takes the Queen's topic "The fourth crystal" (STORY.md),
  every castle crystal it has not carried home is the Four's.
- **"The gate is shut"** is one quest bit, the same that SPELLS.md and BATTLES.md use: while it is set, Hive
  Gate and Beacon refuse. Here it is set only while the party carries the Alamos crystal inside Castle Alamos.
  The other two crystals can be gated home.
- **Friend and foe** follow IMPLEMENTATION.md: the base list is fixed at map load and cannot read a quest bit.
  Where one map differs (Marcus's sorcerers, the druids and sorcerers of `6t7`) or a lair turns vassal, the
  map's on-load event clears the Hostile bit of that lair's group (`evt.SetMonGroupBit`), from the lair's quest
  bit where there is one.
- **Rewards and bosses** use BALANCE.md's numbers for the quest's act. Experience has the size of the gold unless
  a number is given. `Graft:` is a common graft; `Trophy:` is a boss's drop or a prize for the Fleshwright.
- **"Existing functions"** means the map's change file (IMPLEMENTATION.md) and functions registered in
  `game/events/EventRuntime.cpp`: `PlayVoiceLine` (the Voice), `IsMapActorDead`, `GetMapActorHp`,
  `SummonMonsters`, `SetMonGroupBit`, `StartTimer`, `CountItems`, `SetNPCTopic`, `SetSnow`, `SetOutdoorFog`. A
  boss that yields uses a behaviour script (`devdocs/ACTOR_SCRIPTING_INVESTIGATION.md`).

## Regions

### Kriegspire (`outb1`), Act 3

- **How to get there:** by the Devil Outpost landing, which opens when Act 3 begins. On foot it is five days
  from the Hive (HUB.md).
- **The Voice:** "Cold rock. We keep a post here. The bulls on the mountain were made by a dead soft one and took
  his castle from him. Both will be useful."
- **Hostile:** minotaurs (level 39 to 79), earth elementals, drakes.
- **Notable:** one village well moves the drinker into Castle Kriegspire (event 100): a way in past the gate.

### Eel Infested Waters (`oute1`), Act 3

- **How to get there:** by the landing on the eastern island, which opens when Act 3 begins.
- **The Voice:** "Water. We sink. Fly, and stay over the rocks. The castle in the east belongs to the brother who
  is stone."
- **Hostile:** sea serpents, water elementals, stray cockatrices.
- **Notable:** the sword in the stone (event 226) gives Excalibur (item 2023) to a character with 200 Might.
  "A blade in a rock. The soft ones wait for a king to pull it. Pull it." GRAFTS.md has it as Excalibur's Edge.

### Hermit's Isle (`outa3`), Act 3

- **How to get there:** the Hive Gate goes straight into the Supreme Temple from the first Molt. The Voice
  speaks when the party first steps out of the temple's door.
- **The Voice:** "Giants. They were old when we fell. They serve no one, and they kill the soft ones who land
  here. That is enough service. Do not walk this island yet."
- **Hostile:** titans (level 65 to 95), hydras, sea serpents.

### Dragonsand (`outb3`), Act 4

- **The Voice:** "Dragons. They ate the Enemy's crew a long time ago. They will eat you. The tomb is the only
  thing here that we need."
- **Hostile:** wyrms, great lizards and dragons, level 40 to 100. No vassals.
- **Notable:** the Shrine of the Gods (event 103) gives +20 to every statistic and resistance, once per
  character. "The soft ones call it a god. It is a machine of the Enemy and it still works. Use it."

### Paradise Valley (`outa2`), Act 4

- **The Voice:** "This valley is our wall. Dragons, hydras, giants. No army of the soft ones has crossed it. One
  day one will try. Learn the ground."
- **Hostile:** dragons, hydras, titans. The hidden village is TOWNS.md's.

### Sweet Water (`outa1`), home

- **The Voice** (first steps outside, as Spawn): "This was a town of the soft ones. It is ours. Nothing here will
  hurt you, little ones. Do not drink from the wells. We spoiled them."
- **Hostile:** nothing. The devils here are the party's own.

## Dungeons

### Devil Outpost (`zdwj02`): Kriegspire, a cave on the west edge; a Hive Gate landing from the start of Act 3

- **Original:** one named Devil Warrior ("Devil of Baa", unique name 138) and six devil spawn points. Lord Temper
  sent the heroes to wipe it out and bring the Devil Plans (item 2126, quest bit 1137), which told him that the
  Hive is at Sweet Water.
- **Kind:** story, the counter to Lord Temper. The Queen gives it when Act 3 begins.
- **Residents and stance:** friendly.
- **On entry, the Voice:** "This post is ours. It watches the iron lord's road. He has sent men to burn it and
  read what is inside. The Four ride behind them. Stand in the door."
- **Quest: Hold the Outpost.** Objective: Temper's raid captain dead while the commander lives; failing that,
  the Devil Plans recovered. Dynamics: one cave, one door. *Hold:* the party reaches the cave before the set
  day, and the raid begins while it is inside. Temper's knights come in three waves, the last under Sir Aldous
  Harrow (new human boss, level 42, 2,500 hit points); the devils fight beside the party. The Four wait for the
  road to be opened, and turn back when Harrow falls: their camp on the road is cold the next day. *Avenge:* a
  party that is late, or dies in the fight, finds the post dead and the plans gone. Harrow camps outdoors with
  them for 14 more days: kill him and take item 2126. Either way Temper never reads the plans and his seat is
  denied. If both fail, his company marches at the siege: a lord the Four won first has already sent his
  company, and killing him later does not call it back (STORY.md). On completion, held: "The post stands. They
  know now that we do not only wait." Avenged: "Our dead for their paper. It will do." Reward, held: gold
  Medium; `Graft: Elder Carapace`; `Trophy: Harrow's Gorget`. Avenged: gold Small and the trophy.
- **Script needs:** existing functions; the waves use BATTLES.md's helper. **New work (S):** Harrow's row and
  his camp on `outb1`.

### The Hermit's Hut (`outb1`, house 1451): Kriegspire, a mountaintop

- **Original:** Lord Erik Von Stromgard asks the heroes to end the winter in his lands (global event 1400, bit
  1144). The Hermit on the Mountain (NPC 804, door event 14) breaks "the enchantment on the weather" with a word
  (event 1409, bit 1252); Stromgard then gives his vote (event 1402, bit 1199) and the Frozen Highlands lose
  their snow (`outc1.lua` event 211; `MM6.ApplyFrozenHighlandsWinterState` in `mm6_common.lua`).
- **Kind:** story, the counter to Erik Von Stromgard.
- **Residents and stance:** one old man. Human, not Baa's, not in a town: hostile, and the party can face him.
- **The Queen, when she gives it at the start of Act 3:** "One soft one sits on a mountain in the cold rock and
  reads the sky. He can end the frost lord's winter with a word. The Four are coming to ask him for it. The cold
  thins the soft ones. Let it stay."
- **Quest: Keep the winter.** Objective: the Hermit dead before the set day. Dynamics: in the campaign he stands
  outside his hut as an actor (new boss, level 42, 2,500 hit points). The peak is among minotaurs and drakes;
  Soar is the short way. When the party comes in sight he closes the sky: snow and fog cut sight to a few
  steps (`SetSnow`, `SetOutdoorFog`), and he fights with lightning and blinks away from claws. He shouts once:
  "I predicted snow. I did not predict you." **What happens to him:** he dies. A man who can end the winter with
  a word cannot be left for the Four to find. The sky over the peak clears; the Frozen Highlands keep their snow
  for good; Stromgard's seat is denied and his company stays home. *Late:* the hut is empty, the hearth cold,
  four sets of tracks lead down, and the Frozen Highlands thaw.
- **On completion, the Voice:** "The mountain is quiet. The cold stays. It works for us and asks for nothing."
  Reward: gold Medium; `Trophy: Hermit's Weatherglass`.
- **Script needs:** existing functions. **New work (S):** the Hermit's row, actor and behaviour script; the hut
  door answers "Empty".

### Superior Temple of Baa (`6t7`): Kriegspire, the east edge

- **Original:** Baa's headquarters: priests, druids, sorcerers. The Regent sent the heroes "to find a cure for
  Silvertongue" (bit 1224). No cure exists in the data: the errand ends at a chest with the second Letter from
  Zenofex (item 2122, bit 1032), which unseats Silvertongue (global event 1693).
- **Kind:** story: Silvertongue's seat, the seventh.
- **Getting in:** the outdoor door (`outb1.lua`, event 90) admits only a party that carries a Cloak of Baa (item
  2105; the check is `HasItem`, so it is carried, not worn). Corwin Ashgrove, high priest at `6t6`, hands one
  over when the quest is given; the factor at `6t1` has a spare. The first visit is on foot from the Outpost
  landing, across Kriegspire. The temple becomes a nest, and its ring opens, when the quest ends.
- **Residents and stance:** all friendly. The wards are not: every door burns a character without Perception
  (`6t7_mmmerge.lua`).
- **On entry, the Voice:** "Baa's first house. A letter from our king lies in a chest here. It names our man on
  the council. The Four are coming for it in borrowed robes. Take it first."
- **Quest: The Traitor's Proof.** Objective: the letter in the party's pack, then given to the Queen. Dynamics:
  no fight. The chest needs two keys, carried by two priests (items 2187 and 2112). Each gives his key only to one
  whom Baa has heard: touch the four heads in order, then the Almighty Head (events 71 to 75; it gives 30,000
  experience). *In time:* Silvertongue keeps his seat, which counts as one more lord denied. *Late:* the chest is
  empty, he is exposed and flees to `6t6`. On completion: "Our king writes too much. Burn it." Reward: gold
  Medium.
- **Script needs:** existing functions. The change file drops the druid ambush at the chest (event 40). The
  Cloak check stays.

### Gharik's Forge (`6d18`): New Sorpigal (`oute3`), the islands north of the town

- **Original:** sorcerers and fire elementals in the forge of Gharik, Archibald's enchanter. The heroes opened the
  vault with a key from `6d07` and took the Hourglass of Time for Lord Newton (quest bit 1134; chest event 48).
- **Marcus in the data:** only a letter (item 2148, chest 2): he runs the forge, and his brother Gerrard
  Blackames, head of the Fraternal Order of Silver, takes Xenofex's orders (item 2135).
- **Kind:** directive. Newton is already denied by the forge key (`6d07`, DUNGEONS_EARLY.md); the Hourglass is
  the later prize.
- **Residents and stance:** the sorcerers are Baa's own, under Marcus: friendly. Fire elementals hostile: loose
  since Gharik left.
- **On entry, the Voice:** "A forge with no smith. Its keeper has a brother in silver armour, and the brother
  takes our king's orders. You hold the key to its vault. His men are not food. The fire below is."
- **Quest: The Hourglass.** Objective: the Hourglass of Time (item 2053) taken from the vault chest. Dynamics:
  Marcus, a new actor, speaks in his forge: "Masters. The fire below has not obeyed since Gharik left. We work
  above it and pray." The vault lever (event 16) is past the fire and answers only to the key the party took in
  `6d07` (item 2107, bit 1035). On completion: "Time in a glass. The soft lord wanted it so that he could
  remember. Now he will forget us." Reward: gold Medium; `Trophy: Hourglass of Time`.
- **Script needs:** existing functions. **New work (S):** place and name Marcus.

### Agar's Laboratory (`6d19`): Kriegspire, north

- **Original:** Agar, a named Power Lich, with eyes, cockatrices and liches. No quest. His journal page (item
  2139) says he bred the minotaurs, lost Castle Kriegspire to them and left a crystal there.
- **Kind:** directive.
- **Residents and stance:** possible vassals, all of them: one man's work, and they obey him.
- **On entry, the Voice:** "A dead soft one works here. He makes flesh: bulls, birds, eyes. Flesh is our trade.
  Do not break him. Bend him."
- **Quest: The Fleshmaker.** Objective: Agar yields. Dynamics: Agar has 3,000 hit points. His creatures fight
  until he is under a quarter; then he stops and talks, the laboratory becomes a vassal lair, and he tells the
  party about the crystal and the well into Castle Kriegspire. On completion: "He will make for us now. Leave him
  his cauldron." Reward: gold Medium; `Trophy: Agar's Eye`, which he grows himself. If he is killed instead: gold
  Small, no eye and no vassal lair.
- **Script needs:** existing functions (behaviour script for the yield).

### Castle Kriegspire (`cd3`): Kriegspire, south-west

- **Original:** minotaurs under Lurch, a named Minotaur King, with cockatrices and drakes. The heroes took Memory
  Crystal Epsilon (event 62, bit 1128). A stone Guardian sells "the secret" for 50,000 gold (event 13), and a
  cage holds King Roland's journal (item 2165).
- **Kind:** story.
- **Residents and stance:** minotaurs are possible vassals: the journal shows they held Roland here for the Hive,
  and their king sells to anyone. Cockatrices and drakes are hostile.
- **On entry, the Voice:** "The bulls kept a king in a cage here for us, and were paid. Their own king sells
  anything. He has the crystal. He has named the same price to the Four."
- **Quest: The Bull's Price.** Objective: Memory Crystal Epsilon (item 2173) in the pack. Dynamics: an auction
  with a clock. The Four have gone to the Regent for the gold and return when the castle clock runs out. *Pay:*
  the Guardian's price is BALANCE.md's; he sends the party to the crystal hall and the minotaurs stand aside
  (the change file removes the ambush of events 20 to 23). *Kill:* Lurch has 5,000 hit points; with him dead
  the minotaurs stop fighting and the Guardian hands over his takings. Either way the castle becomes a vassal
  lair. On completion, paid: "Gold for a stone. The soft ones would have paid more." Killed: "A dead king
  cannot change his price." Reward, paid: the crystal only. Killed: gold Large; `Trophy: Lurch's Horn`.
- **Other lines:** at the cage (event 26): "A king wrote here. Bring the paper. No soft one should read it."
- **Script needs:** existing functions.

### Castle Alamos (`cd1`): Eel Infested Waters, the eastern island

- **Original:** Archibald's wizards, Magyar swords for hire, air elementals. Five trees spell the gate password,
  JBARD. The heroes took Memory Crystal Beta (event 59, bit 1078); taking it wakes a teleporter to Silver Cove
  (event 47).
- **Kind:** story.
- **Residents and stance:** all hostile. The humans are loyal to Archibald, not to Baa.
- **On entry, the Voice:** "The stone brother's wizards. They have studied the crystal for years and learned
  nothing. The word for their door is cut into five trees. Soft ones cannot keep a secret from themselves."
- **Quest: The Door to Silver Cove.** Objective: leave by the main gate (event 61) with Memory Crystal Beta (item
  2171) in the pack. Dynamics: the way in is the original dungeon; the keeper, Magister Orlan Thrace (new named
  elite, level 40, 1,400 hit points), holds the Treasure Room Key. Lifting the crystal wakes the teleporter, and
  here it opens from the far side: Silver Cove's battle mages come through in waves. If Silver Cove has already
  fallen, nobody is left to come: the castle's wards loose its air elementals behind the party instead (the
  ambush of event 18, repeated). The Voice: "The castle is awake. Our Gate will not open inside these walls.
  Run." The party fights back across the castle with pursuit behind and the remaining wizards ahead; outside
  the gate the Hive Gate works again. If the party dies, the crystal is back on its altar and the party may try
  again. On completion: "You ran. Running with the prize is not losing." Reward: gold Medium; `Graft: Elder
  Ganglion`; `Trophy: Thrace's Signet`.
- **Script needs:** existing functions; the quest bit "the gate is shut" is set while the crystal is carried
  inside. **New work (S):** Thrace's row.

### Castle Darkmoor (`cd2`): Mire of the Damned (`outc3`), north-west

- **Original:** liches, eyes and ogres under the Lich King (named Power Lich). The heroes burned the Book of
  Liches at its podium (event 34, bit 1033) and took Memory Crystal Delta (event 57). While the Book stands,
  seven rooms each raise three more liches.
- **Kind:** story, Act 3 by its monsters, wherever its door is.
- **Residents and stance:** possible vassals. Their names are in the Book, and whoever spares it holds them.
  Until then they attack everyone.
- **On entry, the Voice:** "The dead rule here. They do not feed us and they do not die, so we left them. The
  Four came to burn a book, and the dead threw them out. They will come back. The dead need that book. Choose
  who is in your debt."
- **Quest: The Book of Liches.** Objective: Memory Crystal Delta (item 2172) in the pack. Dynamics: a race
  against the Four's return, and their traces: forced doors in the outer ward, ogres cut down, a cold camp in
  the first hall. When the castle clock runs out they come back with the rite that burns the Book, and take the
  crystal. *Keep
  the Book:* leave the podium alone and fight through to the Lich King, who talks: he drops the forcefield (event
  59), gives the crystal and calls off the dead. The castle becomes a vassal lair, and the Four are thrown out
  a second time. *Burn the Book:* use the podium; the liches stop rising, and the party kills the Lich King (4,000
  hit points) for the crystal. On completion, kept: "The dead owe us. They pay slowly, and for ever." Burned: "No
  book, no dead. Simpler." Reward, kept: gold Medium; `Trophy: Phylactery Shard`, his tribute. Burned: gold
  Large and the sarcophagi; no trophy.
- **Other lines:** at the camp: "Four beds. They rested here and then they ran. Even they run."
- **Script needs:** existing functions.

### Dragon's Lair (`zddb01`): Mire of the Damned, a cave north of Castle Darkmoor

- **Original:** one room and one Red Dragon, Longfang Witherhide (level 80). His Dragon Claw (item 2075) earns
  the paladin a promotion from the Regent (quest bit 1113).
- **Kind:** directive, late in Act 3 by its one resident.
- **Residents and stance:** hostile. A dragon is nobody's vassal.
- **On entry, the Voice:** "One dragon. The Regent has promised the Four's paladin a title for its claw. Titles
  make soft ones stronger. Bring the claw to us."
- **Quest: The Paladin's Trophy.** Objective: the Dragon Claw picked up. Dynamics: one hard fight; Longfang has
  6,000 hit points. On completion: "A claw. Ours are better. Keep it anyway." Reward: gold Medium; `Trophy:
  Dragon Claw`. It costs Roderick nothing at the siege: only Zoltan and Alexis lose a power (STORY.md).
- **Script needs:** existing functions.

### Supreme Temple of Baa (`6t6`): Hermit's Isle, south-west corner; reached by the Hive Gate

- **Original:** Baa's inner temple: clerics, devil spawn, fire elementals; Silvertongue is placed here as a named
  priest. The heroes killed their way to the altar and took Memory Crystal Alpha (event 32, bit 1077).
- **Kind:** story. HUB.md owns the temple as second home, BATTLES.md the fight (Meeting 3).
- **Residents and stance:** all friendly.
- **As a friendly place:** the Gate arrives in the upper entry hall from the first Molt. The cult's initiation is
  open to the party: three trial altars (events 40 to 42, 75 damage each), then four shrines that each give +10
  to one resistance, once (events 43 to 46). The cylinder in the west room (event 31) is the cult's tunnel to
  the Free Haven Sewer and back (`sewer.lua` event 28).
- **On entry, the Voice:** "Baa's inner house. The soft ones here are ours. They will feed you and teach you
  what soft ones know. The crystal on the altar stays on the altar."
- **Quest: The Fourth Crystal.** When: the Queen offers the topic "The fourth crystal" from the start of Act 3.
  Taking it settles the castle crystals, and the fight begins when the party next enters `6t6` (STORY.md).
  Setting: the Four do not cross the island. They come up the cult's tunnel (marker `tunnel`), under the
  temple's own roof. The crystal is at `crystal`; Silvertongue stands at `cell`. BATTLES.md has the stages. The
  Voice when it starts: "The Four are in the cult's tunnel. They come up inside our own house. Hold the hall.
  Keep the stone. Keep our man if you can."
- **Silvertongue's part:** he is here either way. With his seat, he came ahead to warn: "Masters, they come
  tonight. The Regent signed it in front of me. I voted against. I always vote against." Without it, he fled:
  "Masters, hide me. They read the letter aloud in the chamber. In the chamber!" Alive afterwards, he keeps
  serving and tells the party what the council plans.
- **Results, two, kept apart:** the crystal is kept or lost; Silvertongue lives or dies. Kept: 60,000 experience
  and `Graft: Royal, player's choice`. Lost: 30,000 experience, and the Four gain a blessing. No Molt comes
  from this quest. The Voice, kept and alive: "The altar is whole. So is our man. He talks too much. Keep him."
  Kept, he is dead: "The altar is whole. Our man is not. We will need another." Lost: BATTLES.md's line.
- **Script needs:** BATTLES.md.

### Caves of the Dragon Riders (`6d20`): Kriegspire, west

- **Original:** Death Knights who ride wyrms, with chests and barrels of plunder. No quest. A diary page (item
  2138) says they wait for the Dragon Towers to be shut off so that they can fly again, and names a mount, Goliath.
- **Kind:** directive, Act 4 by its monsters (level 40 to 80).
- **Residents and stance:** hostile. Humans in black plate; the wyrms serve only their riders.
- **On entry, the Voice:** "Soft ones who ride worms. They want the towers of the towns shut off so that they can
  fly. So do we. They will not live to share the sky."
- **Quest: Empty Saddles.** Objective: the rider captain and Goliath dead. Dynamics: a straight, hard clearing;
  the plunder is weapons and plate for the Renderer. Goliath (new named wyrm) has 6,000 hit points; Captain Varga
  (new named elite) is level 52 with 2,000. On completion: "Worms without riders go home. Riders without worms do
  not." Reward: gold Large; `Trophy: Goliath's Gland`.
- **Script needs:** existing functions. **New work (S):** the two named rows and actors.

### Tomb of VARN (`pyramid`): Dragonsand

- **Original:** a buried ship of the Ancients: Guardians of VARN, genies, a few robots, and radiation for anyone
  without a Crystal Skull. The heroes found six crew code scrolls, spoke each code at a pool, parted the Well of
  VARN with the Captain's and took the Control Cube (chest event 41, bit 1066).
- **Kind:** story, the first step of Act 4.
- **Residents and stance:** hostile, never vassals.
- **On entry, the Voice:** "A ship of the Enemy. A small one. We broke its sisters between the stars. The crew
  is dead and the guards have not been told. The cube that opens their armoury is at the bottom." Then: "The air
  burns here. There are skulls of glass that drink the burning. Find one first."
- **Quest: The Captain's Cube.** Objective: the Control Cube (item 2076) picked up. The party keeps it: it is
  the key to the Oracle's inner door. Dynamics: the original puzzle stands. At the first scroll: "The word is a
  name written backwards. The Enemy thought this was clever." No clock. The Four's trace is at the first pool:
  four sets of prints that stop where the air begins to burn, and turn back. On completion: "The key to the only
  metal that kills us. Keep it close." Reward: gold Large; `Graft: Royal Gland`.
- **Other lines:** at the tapestry with devils on it (event 73): "They drew us. They told their children to use
  the ship's weapons on us and nothing less. Their children forgot."
- **Script needs:** existing functions.

### New World Computing (`znwc`): Dragonsand, a hut on the east side

- **Original:** a joke map: the game's makers as some fifty level 1 to 3 peasants and two named goblins.
- **Kind:** remark. The residents are humans and no fight.
- **On entry, the Voice:** "Soft ones at desks. They say they made the world. Then they made us. Do as you like
  here."

### Oracle of Enroth (`oracle`): Free Haven (`outc2`), behind the High Council's house

- **Original:** no monsters. Four module altars take the crystals (events 5, 15, 16, 17). Melian, a damaged
  computer of the Ancients (NPC 793), sends the heroes for the Control Cube and lets its bearer into the Control
  Center. A wall panel switches the chamber's power (event 14).
- **Kind:** story. Act 4, steps 3 and 5: after the Cube, and after Free Haven has fallen and the council's house
  (house 209) is broken open (TOWNS.md). The party comes here twice: on the way in and on the way out.
- **Residents and stance:** none. Melian follows old orders.
- **On entry, the Voice:** "This is the Enemy's memory. It cannot fight and it cannot lie. Ask what it told the
  Four. Show it the cube and go below. When you come back up, put it to sleep."
- **What Melian says to a Kreegan** (new topics; with a module dark it adds "Memory incomplete."). On the way in:
  - "I am Melian, Guardian of Enroth. You are Kreegan. I have waited since the Silence to warn someone about
    you. You are not that someone."
  - "You carry a Control Cube. My orders permit passage to the bearer of a Control Cube. They do not name a
    species. This is an error. I have logged it. Passage is granted."
  - "Four humans asked how to destroy you. I answered: the weapons below, and a spell I do not hold. I tell you
    this because I answer questions. That is also an error."
- On the way out:
  - "You intend to shut me down. Your chance of success is one hundred per cent. Archibald Ironfist did the same.
    I have no instruction to be afraid."
  - "One observation. Your kind breeds until a world cannot feed it, and then leaves. Those who cannot leave are
    not recorded as surviving. Good day."
- **Quest: Silence the Oracle.** Objective, first visit: show Melian the Cube; the Oracle's house then opens its
  exit to the Control Center (`house_data.txt` row 451: map 186, quest bit 1193). Objective, on the way out: take back
  every crystal the Four restored (use each lit module) and use the power panel, so the chamber is dark.
  Dynamics: no fight: a conversation, an errand below, a switch. On completion: "It is quiet. Nothing on this
  world remembers what we are." Reward: gold Large; the crystals go to the Hive's Reliquary (HUB.md). This is a
  step of the story and changes nothing at the siege. From then the Queen offers "Let them come" (STORY.md).
- **Script needs:** existing functions (new topics for NPC 793; the change file rewrites events 5 and 14 to 17).

### Control Center (`sci-fi`): under the Oracle; the only way in is the Oracle's inner door

- **Original:** the Ancients' control facility, held by Patrol, Enforcer and Terminator Units (level 50 to 90).
  The heroes took blasters from the storage containers: the only weapons that harm the Queen and the reactor.
- **Kind:** story. Act 4, step 4.
- **Residents and stance:** hostile, never vassals: a terminal log (event 56) says the drones killed their makers.
- **On entry, the Voice:** "The Enemy's armoury. The machines here killed their makers and have not stopped. In
  nine boxes lies the metal that kills us. Leave none for the Four."
- **Quest: The Weapons of the Enemy.** Objective: all nine weapon containers emptied (chests 1, 2, 4, 7, 8, 9, 10,
  12 and 13: eight blasters and four blaster rifles) and the twelve weapons given to the Queen. The blasters are
  carried home, not destroyed: the chests work as they are, and the Queen does not waste metal she has not
  understood. All or none: either the party has carried them home when it takes "Let them come", or the Four
  have them (STORY.md). On completion: "Twelve. We keep one to learn from. The rest is only metal now." Reward:
  gold Large; `Trophy: Blaster`, one of the twelve; the others are melted.
- **Other lines:** at the hidden chests with spare Control Cubes and Memory Crystals (chests 5, 6 and 13):
  "Spares. Take these too. The Oracle must have nothing to wake with."
- **Script needs:** existing functions (`CountItems` at the Queen).

### The Hive (`hive`): Sweet Water

HUB.md and BATTLES.md own it. At home the Queen speaks face to face; the Voice is used three times. On hatching:
"Wake. You are ours. Come to the chamber." On entry with a reward waiting: "You are back. Come to the chamber."
When the siege begins: "They are at the door. Come home."

### The other `z` maps

`zddb02` to `zddb10`, `zdtl01`, `zdtl02` and `zdwj01` are twelve leftover test rooms. No event on any map leads
to them, and they get no entry. The Arena (`zarena`) is in DUNGEONS_MID.md.

## Named bosses and trophies (for GRAFTS.md)

GRAFTS.md decides the grafts; the last column follows it.

| Who or what | Map, act | In the data | Level, hit points | Trophy | Graft, kind |
|---|---|---|---|---|---|
| Sir Aldous Harrow | `zdwj02`, 3 | New human boss | 42; 2,500 | Harrow's Gorget | GRAFTS.md adds the row |
| The Hermit on the Mountain | `outb1`, 3 | NPC 804; new actor | 42; 2,500 | Hermit's Weatherglass | GRAFTS.md adds it |
| Agar, if he yields | `6d19`, 3 | Unique name 131 | 3,000 | Agar's Eye | Ganglion |
| Lurch, if killed | `cd3`, 3 | Unique name 135 | 5,000 | Lurch's Horn | Sinew |
| Magister Orlan Thrace | `cd1`, 3 | New human elite | 40; 1,400 | Thrace's Signet | GRAFTS.md adds the row |
| Lich King, if the Book is kept | `cd2`, 3 | Unique name 134 | 4,000 | Phylactery Shard | Carapace |
| Longfang Witherhide | `zddb01`, 3 | Unique name 137 | 6,000 | Dragon Claw (item 2075) | Witherhide's Claw, Talons |
| Goliath | `6d20`, 4 | New named wyrm | 6,000 | Goliath's Gland | Gland |
| Hourglass of Time | `6d18`, 3 | Item 2053 | a prize | Hourglass of Time | Hourglass Heart, Sinew |
| A blaster | `sci-fi`, 4 | Item 1666 | a prize | Blaster | Ancients' Lens, Crown: a power the engine has |

Named, no trophy: Captain Varga (`6d20`, new elite, level 52, 2,000 hit points; he drops a ring or an amulet);
Sentinel of Varn (`pyramid`, unique name 136, original strength, carries the Back Door Key). Never fought:
Marcus (`6d18`, new actor); the outpost commander (`zdwj02`, unique name 138); Slicker Silvertongue (`6t6`,
unique name 132).

## Hive Gate destinations proposed

HUB.md makes the final table.

| Destination | Nest or landing | Opens when |
|---|---|---|
| Supreme Temple of Baa (`6t6`) | Nest | The first Molt |
| Devil Outpost (`zdwj02`) | Landing | Act 3 begins |
| Eel Infested Waters, eastern island (`oute1`) | Landing | Act 3 begins |
| Superior Temple of Baa (`6t7`) | Nest | "The Traitor's Proof" ends; the first visit is on foot |

Castle Darkmoor, Castle Kriegspire and Gharik's Forge get no ring: the party can walk there, and a vassal lair
is not a nest.

## Open questions

None. Who made the winter stays untold, as in the original game: the data does not say, and the Hermit only
thought Stromgard did.
