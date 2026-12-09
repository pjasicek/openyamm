# Dungeons, early: New Sorpigal to Bootleg Bay

## Summary

This chapter covers four regions and twelve dungeons: all of Act 1 and the low end of Act 2. Each entry states its
act by its monsters, not by where its door is. Four dungeons carry the Act 1 story: Goblinwatch, the Abandoned
Temple, the Temple of Baa and the Dragoons' Caverns, where the first Molt is earned. One carries a council counter
(the Silver Helm Outpost, against Lord Newton), three have directives and four have only a remark. The first meeting
with the Four is reserved on the road at the door of the Temple of Baa. Three lairs can become vassals: the
Goblinwatch goblins, Snergle's dwarves and the Hall of the Fire Lord; the Shadow Guild Hideout follows the Prince
of Thieves. Numbers follow BALANCE.md, "Final numbers". Everything runs on event functions that exist; this chapter
asks for no engine work.

## Everything in this chapter

| Name | Stem | Region | Act | Kind | Quest name |
|---|---|---|---|---|---|
| New Sorpigal | `oute3` | region | 1 | remark | none |
| Castle Ironfist | `outd3` | region | 1 | remark; first meeting with the Four | none |
| Misty Islands | `oute2` | region | 2 | remark | none |
| Bootleg Bay | `outd2` | region | 2 | remark | none |
| Goblinwatch | `6d01` | New Sorpigal | 1 | story | The lost letter |
| Abandoned Temple | `6d02` | New Sorpigal | 1 | story | First nest |
| Shadow Guild Hideout | `6d03` | Castle Ironfist | 1 | remark | none |
| Temple of Baa | `6t1` | Castle Ironfist | 1 | story | The house on the road |
| Dragoons' Caverns | `6d06` | Castle Ironfist | 1, last step | story (first Molt) | The First Skin |
| Snergle's Caverns | `6d05` | Castle Ironfist | 2 | directive | Metal for the Hive |
| Silver Helm Outpost | `6d07` | Misty Islands | 2 | story (council: Newton) | The forge key |
| Hall of the Fire Lord | `6d04` | Bootleg Bay | 2 | directive | The warded doors |
| Temple of the Fist | `6t2` | Bootleg Bay | 2 | directive | The stone that drinks |
| Temple of Tsantsa | `6t3` | Bootleg Bay | 2 | remark | none |
| Temple of the Sun | `6t4` | Bootleg Bay | 2 | remark | none |
| Temple of the Moon | `6t5` | Free Haven (`outc2`) | 2, late | remark | none |

## How these entries are scripted

These notes hold for every entry. Event numbers, item numbers and quest bits are the ones in the MM6 data today.

- The generated map scripts are never edited. Each map has two hand-written files (IMPLEMENTATION.md, "Where
  scenes and scripts come from"): a **change file** (who is placed, groups of placed actors and spawn points,
  chest contents) and a **story script**, `kg_<stem>_story.lua`, with the entry's events (`ReplaceMapEvent`,
  `RegisterMapOnLoadEvent`).
- The Voice is `evt.PlayVoiceLine` (`game/events/EventRuntime.cpp`), fired on load and guarded by a quest bit.
- Checks use `evt.IsMapActorDead`, `evt.CheckMonstersKilled`, `HasItem` and `evt.GetMapVar`.
- Friend and foe follows IMPLEMENTATION.md, "Friend and foe: one mechanism". The base list (devils and Baa's
  people friendly, every other human hostile) is declared once in the campaign's common script and cannot depend
  on a quest bit. What changes in play (a vassal, a temple's own dead) uses `evt.SetMonGroupBit` and
  `evt.SetMonsterRelation`, repeated by the story script's on-load event from quest bits. The change file gives a
  lair's spawn points and placed actors one group.
- A leader who yields is a behaviour script (`onHealthBelow`, `setInvulnerable`, `runEvent` in
  `assets_dev/engine/behaviors/behavior.lua`), the same mechanism as in DUNGEONS_MID.md.
- A clock is a party variable plus a map timer, the pattern of `MM6.RegisterNicolaiKidnapTimer` in
  `assets_dev/worlds/mm6/events/common/mm6_common.lua`.
- A trophy is put in the boss's corpse with `evt.AddMonsterLoot`, as GRAFTS.md describes.
- Rewards are written as README.md asks. "Experience" with no size is the size of the gold (BALANCE.md).
- New items, names and quest bits take their ids from the campaign's ranges in IMPLEMENTATION.md.

## Regions

### New Sorpigal (`oute3`), Act 1

The Hive Gate puts the party at the door of the Abandoned Temple, on the far west edge of this map: a landing until
"First nest" is done (HUB.md). The doors of both dungeons lie outside the town's bell zone (TOWNS.md).

- **On first entry, the Voice:** "This is the edge of their land. A small town, a low wall, few blades. A servant of
  ours died near here with a letter on him. Start with the goblins on the south hill."
- **Hostile:** goblins (half of the outdoor encounters) until Goblinwatch is a vassal, and the Apprentice Mages and
  Mages who wander the fields (the other half; human).
- **Notable outdoors:** the Goblinwatch door is locked. Event 101 asks for the Key to Goblinwatch (item 2109), which
  in the original only the Town Hall hands out. Here a named goblin, the gate-warden, stands outside the keep and
  carries it. The door of Gharik's Forge (`6d18`, DUNGEONS_LATE.md) is on the islands north of the town.

### Castle Ironfist (`outd3`), Act 1

- **On first entry, the Voice:** "The stone house on the hill is where their king sat. It is beyond you. Stay off
  its road by day. The men in brown robes on this road are ours. Leave them."
- **Hostile:** lizard men (levels 4 to 11) and blood suckers. **Friendly:** Followers, Mystics and Fanatics of Baa
  (monster rows 613 to 615), four in ten of the outdoor encounters.
- **Notable outdoors:** the first meeting, below. The doors of `6d03`, `6d05`, `6d06`, `6t1` and Corlagon's Estate
  (`6d11`, DUNGEONS_MID.md) all lie outside the castle's bell zone.

**The first meeting with the Four (reserved place; BATTLES.md, "Meeting 1").**

- Place: the road at the `6t1` door, where the dungeon exit puts the party (about 4885, -7698). The meeting
  starts when the party steps out after meeting the cult (STORY.md).
- Scene: the Four arrive while the party is inside, so the camp is new when the party steps out. A fresh fire
  beside the road, four packs, the Regent's pennant on a spear. The Followers of Baa who walked this stretch lie
  dead along it. A knight stands up first; a paladin, a cleric and a sorceress rise behind him. They meant to
  search the temple after a rest. They did not expect devils to walk out of it. The knight says, "So the letter
  was true." Nobody else speaks.
- The Voice. At the start: "Four of them. The ones with the letter. Look at them. Then leave." At the end: "You
  are not ready. Come home."
- The party is driven off, as BATTLES.md has it: it runs, goes back into the temple, or the Voice calls it home
  when a second member falls. Each character gets 4,000 experience when it ends (BALANCE.md). At that moment the
  Voice gives "The First Skin" (Dragoons' Caverns, below). The Four are never on this map again; only the cold
  fire stays.

### Misty Islands (`oute2`), Act 2

This map has no neighbour in `outdoor_travels.txt`, and ships do not serve the party. It gets a landing: the south
shore at the door of the Silver Helm Outpost (about 8266, -16632), outside Mist's bell zone. Act 2 begins when the
first character takes the first Molt (STORY.md). The Queen then gives Newton's counter with the other Act 2
counters and opens this landing: "The lord who forgets has sent the Four across the water for a key. We have opened
a way to his island. Be there first."

- **On first entry, the Voice:** "An island. No road leads here, so the soft ones think it safe. Their lord counts
  stars and forgets his own name. The knights in silver south of the town kill for Baa and do not know it."
- **Hostile:** Cutpurses, Bounty Hunters and Assassins (half of the encounters; an Assassin's hit can kill
  outright). **Friendly:** Followers of Baa, the other half.
- **Notable outdoors:** nothing beyond the Outpost.

### Bootleg Bay (`outd2`), Act 2

The map can be walked to from `outd3`, and its wild monsters (levels 6 to 11) do not stop an Act 1 party. Its
dungeons are Act 2. The Temple of the Sun and the Temple of Tsantsa stand on islands, the engine drowns a party
that walks in water (`game/outdoor/OutdoorMovementDriver.cpp`), and Soar, the flight spell, is learned in Act 2.

- **On first entry, the Voice:** "Wet ground and old temples. The soft ones here eat each other. Three houses of
  prayer and one old fire. The fire interests us."
- **Hostile:** Cannibals, Head Hunters and Witch Doctors (eight in ten encounters; human) and lizard men.
- **Notable outdoors:** the Fountain of Magic (event 220), where the heroes' sorcerer drinks to become a Wizard.
  The Voice, at the fountain: "Their mages drink here to grow. Drink. It does not ask what you are." The original
  event is unchanged.

## Dungeons

### Goblinwatch (`6d01`): New Sorpigal, the keep on the hill south-west of the town

- **Original:** goblins, rats and blood suckers in an old watch keep. The Town Hall sent the heroes for the
  combination of the vault door (quest bit 1107).
- **Kind:** story. Act 1.
- **Residents and stance:** goblins (levels 4 to 10) are hostile and a possible vassal: they hate the town more
  than they fear us, and they stop fighting when their chief dies. Rats and blood suckers are hostile.
- **On entry, the Voice:** "Goblins. They killed a servant of ours and kept what he carried. Take it back."
- **Quest: The lost letter.**
  - Objective: search Sulman's body in the caves under the vault door and pick up Sulman's Seal (a new item).
  - Dynamics: the Four were here first, and only their traces are left. They did the Town Hall's errand, so half
    the keep is already dead: goblin bodies, forced doors, the vault door open. The body has the seal and no
    letter. Killing the chief (a new named Goblin King, 150 hit points) is optional and wins the vassal. The
    survivors drop their weapons, and Urok (NPC 1081, a goblin, now the lair's leader) speaks for them: "Four soft
    ones. Took paper. Went to big stone house, west. Urok chief now. Urok watch soft ones for you."
  - On completion, the Voice: "The seal and not the letter. Four soft ones carry it west to their king's house. So
    they know. Remember their smell."
  - Reward: experience; gold Small; `Graft: Soft Sinew`. From the chief: `Trophy: Chief's Tusk`. With the chief
    dead, the goblins of the keep and of `oute3` no longer fight the party.
- **Other lines:** at the first heap of dead goblins: "This is not your work. Steel, and fire from a staff."
- **Script needs:** existing functions. Data: two goblin names (gate-warden, chief), one item, a searchable body
  (`evt.SpawnLootContainer`), and a change file that leaves out about half of the 51 monster spawn points.

### Abandoned Temple (`6d02`): New Sorpigal, far west edge; the Hive Gate arrives at its door

- **Original:** a Baa temple the cult left in a hurry, now full of bats, cobras and spiders. The heroes killed the
  Queen Spider (1154), fetched a candelabra for Andover Potbello (1150) and found a lost child (1163).
- **Kind:** story. Act 1.
- **Residents and stance:** bats, cobras and spiders are hostile. When the Queen Spider dies the spiders that are
  left scatter (the story script removes them), as the town expects in the original. Nobody is friendly until Baa
  returns.
- **On entry, the Voice:** before the seal is found: "This place was ours before the spiders. Not yet. Goblins
  first." With the seal in hand: "This place was ours before the spiders. Clean it."
- **Quest: First nest.**
  - Objective: the Queen Spider is dead (placed actor, unique name 124; 300 hit points), and the Candelabra (item
    2069) is taken from the relic chest (chest 2, event 26, which sets quest bit 1058).
  - Dynamics: a loose end. The child, Angela Dawson, is hiding in a side room (event 14) and has seen devils. If
    the party finds her, she is taken along (the follower mechanism in `6d02_mmmerge.lua`) and given to the
    acolytes when the nest opens. If not, she walks home, and the next time the party steps out of the temple one
    militia squad is waiting at its door.
  - On completion, the Voice: "Good. Baa's servants will come back now. Heal here. Sleep here. The door to us opens
    from this hall."
  - Reward: experience; gold Medium; `Trophy: Spider Queen's Heart` (item 2101, which she carries; GRAFTS.md makes
    it Broodmother's Gland). The temple becomes the first nest and its Gate ring opens (HUB.md). From the next
    night Andover Potbello stands in its east room, robed, and takes the Candelabra there: his original topic,
    moved from the tavern.
- **Other lines:** at the side room: "Something breathes behind this door. Small. Soft. It has seen you."
- **Script needs:** existing functions (`evt.SummonMonsters` for the squad).

### Shadow Guild Hideout (`6d03`): Castle Ironfist, north edge of the map

- **Original:** thieves and thugs holding Sharry Carnegie, New Sorpigal's healer, for ransom (1162).
- **Kind:** remark. Act 1, late: thieves and thugs of level 8 to 22.
- **Residents and stance:** all human, all hostile: thieves are not Baa's (README.md). Their leader is the Prince
  of Thieves, in the Free Haven Sewer (DUNGEONS_MID.md, "The Prince Below"). When he submits, this lair follows him
  and stops fighting.
- **On entry, the Voice:** "Thieves. Their prince is paid by Baa and tells his dogs nothing. They will bite. Bite
  back."
- **Other lines:** at the healer's cell (event 22): "A healer of the soft ones, in a cage. That is the thieves'
  business. Leave the door shut."
- **Script needs:** existing functions; the story script reads the Prince's quest bit on load.

### Temple of Baa (`6t1`): Castle Ironfist, on the New Sorpigal road, south of the centre of the map

- **Original:** Baa clerics, skeletons and spiders; the cult robbed the road. The Town Hall sent the heroes to wipe
  it out and bring the Chime of Harmony as proof (1108).
- **Kind:** story. Act 1.
- **Residents and stance:** Acolytes, Clerics and Priests of Baa are friendly, and so are the skeletons they
  raised. Spiders are hostile and hold the lower halls: 27 of the 53 monster spawn points.
- **On entry, the Voice:** "Baa's house. The soft ones inside are ours. They will be afraid of you. That is
  correct. Do not kill them."
- A priest meets the party in the entry room: "Great ones! We had no word. Forgive the webs, the lower halls are
  lost to us. And four soldiers of the Regent are on the road from the castle. They carry a letter. They will be
  at our door before you have slept twice." This is the meeting with the cult. The temple is not a nest yet: it
  becomes one, and its Gate ring opens, when the quest ends, won or lost (README.md). It is never lost.
- **Quest: The house on the road.**
  - Objective: within 12 game hours of the first entry, and before the party steps out, no spider is left alive
    and the party has walked into the bone hall of the upper temple, so that the temple's dead rise (event 52,
    about a hundred skeletons, map variable 31).
  - Dynamics: a defence prepared against a clock. One rest spends 8 of the 12 hours. The party cannot step out
    and come back, because the Four camp at the door while it is inside and stepping out starts the first
    meeting. Done in time, the temple can hold its own door and the Four give it up.
  - If the clock runs out, or the party steps out first, only the reward is lost. The Four take the Chime of
    Harmony for the Town Hall: its chest (chest 5) is empty and four sets of boot marks cross the nave.
  - On completion, the Voice: "The house can hold its own door now. The four outside will not come in. You still
    have to walk past them."
  - Reward: experience; gold Medium; `Graft: Hardened Carapace` (the one Hardened graft of Act 1); a Brood spell
    book of Basic rank. The Chime of Harmony (item 2095) is the party's to sell.
- **Other lines:** at the chest with the Chime: "Their town sent the Four for this bell, as proof that we are dead
  here. Take it. Let them go home with nothing to show."
- **Script needs:** existing functions. Skeletons are not on the campaign's base list of friends, so the change
  file gives the temple's skeletons one group and the story script clears its hostile bit on load; the dead that
  event 52 raises join the same group. The cult hands over its keys, so the keyed doors need no looting.

### Dragoons' Caverns (`6d06`): Castle Ironfist, south-east coast

- **Original:** the Dragoons, robbers hired by the Shadow Guild to stop caravans, with oozes in the lower caves.
  The heroes brought back a stolen harp (1152) and found the Guild's orders to a man named Damian (item 2124).
- **Kind:** story: the first Molt. Act 1, its last step. The cave's mean level is 13 and most of it is at or below
  22: the top of what a Spawn party can face.
- **Residents and stance:** robbers and oozes, all hostile. Mercenaries are not Baa's, and their captain dies.
- **On entry, the Voice:** before the quest: "Robbers. They stop the wagons between the two towns. That helps us.
  Leave them for now." With the quest: "You are too small to empty this place. Do not try. Find the captain. Take
  the box."
- **Quest: The First Skin** (CLASSES.md, "The two Molts", which summarises this entry).
  - Given by the Voice on the road, when the first meeting with the Four ends (CLASSES.md has the words): "You
    met the Four and you lived. Little ones do not win. Shell is grown from metal. The soft ones called Dragoons
    hoard theirs. Bring it home."
  - Objective: kill the Dragoons' captain and carry his strongbox to the Queen's chamber. The captain is Damian,
    a new named Brigand (500 hit points) in the deepest hall. He carries the Dragoons' Strongbox, a new item.
  - Dynamics: a theft, not a clearing. When the strongbox is lifted, the Dragoons who were out on the road come
    home: two squads arrive in the entrance hall, one at once and one a minute later. The way out is a second
    fight, or a gamble: the false chest (event 45) throws whoever opens it to one of nine places in the caves. A
    Spawn cannot cast Hive Gate, so the box is then walked across `outd3` to the nest at `6t1` and through its
    gate.
  - The Voice, when the box is lifted: "You have it. The rest of them are coming home from the road. Walk out. Do
    not stop to feed."
  - In the chamber (CLASSES.md): "That shell is too small for you. Choose what you become. We do not ask again."
    After the Molt: "You are not little ones now."
  - Reward: 15,000 experience each when the strongbox is taken (BALANCE.md); `Trophy: Captain's Gauntlet`; in the
    chamber, the Molt and its Crown graft (CLASSES.md, GRAFTS.md). No gold: the metal is the Queen's.
- **Other lines:** Damian, when he sees the party: "Devils in the cave! Backs to the box!" At the chest with the
  Guild's orders: "The same prince again. Baa pays twice for one road."
- **Script needs:** existing functions (`evt.SummonMonsters`; a named actor with a carried item in the map's
  change file). If the party took the box before the first meeting, the quest completes when it is given.

### Snergle's Caverns (`6d05`): Castle Ironfist, north-west corner

- **Original:** dwarves loyal to the usurper king Snergle, and bats. The heroes killed Snergle for an exiled
  weaponmaster (1148), with a key from a steward jailed in Snergle's Iron Mines (`6d09`).
- **Kind:** directive. Act 2: dwarves of level 10 to 30 and a boss of 1,000 hit points, behind an Act 1 door.
- **Residents and stance:** dwarves are hostile and a possible vassal: Snergle already sells iron to the Hive (a
  Devil Spawn stands among his miners in `6d09`), he fears his own kind, and he yields. Bats are hostile.
- **On entry, the Voice:** "Dwarves. They dig metal and sell it without asking who buys. We buy. Their king has
  not seen your kind up close. Take what the walls give. Leave his door until you hold his key."
- **Quest: Metal for the Hive.**
  - Objective, part 1: strip all nine seams: six gold veins and three gem pockets (events 10 to 14, 26 and 28 to
    30; each sets one of the map variables 13 to 21).
  - Dynamics: a harvest under risk instead of a kill. Each seam either pays 200 to 1,000 gold on the spot (about
    5,400 in all) or caves in on the whole party, and the seams lie in halls held by 29 dwarf spawn points.
  - **The key.** The Key to Snergle's Chambers (item 2108) has one source: the steward's cell in the Iron Mines
    (`6d09`), as in the original. The party takes the Cell Key (item 2192) from the cabinet there and opens the
    cell; that gives item 2108 without a talk (DUNGEONS_MID.md has the map). Nobody else carries a copy, and the
    Queen does not hand one over.
  - Objective, part 2: open Snergle's door with the key (the existing event brings 18 dwarves) and bring Snergle
    (unique name 126; 1,000 hit points) to a quarter of his health. He yields and, as the leader of the lair,
    speaks: "Enough! I sell to your kind. Ask the red one in my mines. Does your queen want more iron? She can
    have it."
  - **Snergle's fate** is the party's choice. *Spare:* he lives and keeps digging. *Kill:* he dies. Either way
    one quest bit is set and the dwarves of `6d05` and `6d09` stop fighting (README.md: a leader who dies or
    submits). DUNGEONS_MID.md reads the same bit. Until then both maps are hostile.
  - On completion, the Voice. Part 1: "Enough for one plate of hull. It is a start. The key to the king's door
    is with his steward, in a cell in his iron mines. Fetch it." Spare: "He digs for us and knows it now. A king
    who is afraid is cheap." Kill: "The diggers have no king now. They have us. Tell them to keep digging."
  - Reward. Part 1: the gold of the seams; experience; gold Small. Spare: experience; gold Medium;
    `Graft: Hardened Talons`. Kill: experience; gold Medium; `Trophy: Snergle's Axe` (item 2118; GRAFTS.md makes
    it Snergle's Edge).
- **Script needs:** existing functions and the yield behaviour script.

### Silver Helm Outpost (`6d07`): Misty Islands, south of Mist, at the landing

- **Original:** Silver Helm knights, steered without knowing it by Baa through their commander. The heroes found
  the Enemies List (1149), freed Melody Silver (1112), and found the Key to Gharik's Laboratory, the first step of
  Lord Newton's council quest for the Hourglass of Time (1134).
- **Kind:** story: the council counter against Lord Albert Newton (STORY.md). Act 2.
- **Residents and stance:** swordsmen, monks and guards, all human, all hostile.
- **On entry, the Voice:** "These knights hunt what Baa tells them to hunt. They do not know whose hand feeds them,
  and they would cut it off. The Four are on this island for the key. Take it first."
- **Quest: The forge key.**
  - Given by the Queen in her chamber when Act 2 begins, with the other counters (STORY.md).
  - Objective: within 8 game hours of the first entry, pick up the Key to Gharik's Laboratory (item 2107; chest
    event 16, quest bits 1035 and 1223) and carry it out of the Outpost.
  - Dynamics: a race. One rest spends all 8 hours, so the party does not rest inside. Lieutenant Jarvis, a new
    named Lieutenant (1,000 hit points; the man the Enemies List is written to), holds the room with the key
    chest. A jailed priest, Oliver Wendell (NPC 859, event 55), is Baa's man in this telling: freed, he points
    out the murals that are doors (events 47 and 50).
  - If the clock runs out, the party finds the upper floor dead and the chest open and empty: traces of the Four.
    The reward is lost and Newton is theirs. Nothing else changes.
  - On completion, the Voice: "The forge stays shut to them. The lord who forgets will forget them too. Keep the
    key. It opens more than they know."
  - Reward: experience; gold Medium; `Graft: Hardened Ganglion`; from Jarvis, `Trophy: Jarvis's Helm`. Holding
    the key denies Lord Newton to the Four. The Hourglass behind it is a later prize (`6d18`, DUNGEONS_LATE.md).
- **Other lines:** at the chest with the Enemies List (item 2123, event 18): "Baa's list of names, in a knight's
  hand. It works." At Melody Silver's cell (event 56): "A soft one in a cage. Not ours. You have no time for her."
- **Script needs:** existing functions; the story script sets the "too late" state on load.

### Hall of the Fire Lord (`6d04`): Bootleg Bay, south-east corner

- **Original:** goblins and ogres in the caves of the Lord of Fire, "an immortal earth spirit" starved by warded
  doors; the heroes broke the wards with amber (1169). One Defender of VARN, the Fallen Defender, stands deep inside.
- **Kind:** directive. Act 2.
- **Residents and stance:** goblins and ogres are hostile and a possible vassal. Their leader is the Lord of Fire:
  they live on his heat, and they obey him again once his wards are broken. He and his stone faces are neither
  human nor Kreegan, and as the leader of the lair he may talk. The Fallen Defender is a machine and stays hostile.
- **On entry, the Voice:** "Something old burns under this hill. It is not ours and it is not theirs. Heat should
  not be wasted. Hear what it wants."
- **Quest: The warded doors.**
  - Objective: the original one, unchanged: every ward destroyed with amber, then report to the Lord of Fire
    (event 52; quest bits 1065, 1095 and 1169). Separately, the Fallen Defender dead (unique name 125).
  - Dynamics: a bargain paid in a scarce thing. Amber (item 2102) breaks wards, and amber also buys safe passage
    from the stone faces, which otherwise take life. Eight pieces lie in the chests, so the party chooses where to
    spend them. The Defender (1,800 hit points) is far above the rest of the dungeon and may wait for a later visit.
  - The Voice, when the Defender is first seen: "That was not made on this world. It was made by the ones who
    hunted us. One, alone, far from its tomb. Break it. Bring me what is inside."
  - On completion, the Voice: "The old fire owes us. It will remember. Such things do."
  - Reward: experience; gold Medium; a Hellfire spell book of Expert rank; the hall is a vassal. From the
    Defender: `Trophy: Defender's Core`.
- **Script needs:** existing functions; the original quest logic is reused as it stands. The Lord of Fire's three
  topics need text that suits a Kreegan listener.

### Temple of the Fist (`6t2`): Bootleg Bay, west edge

- **Original:** monks of the Fist, and rats. The monks dug up an "evil crystal" to trade to Baa for a place in the
  cult (letter, item 2142). The heroes smashed it for a former monk (1158).
- **Kind:** directive. Act 2.
- **Residents and stance:** monks and rats, all hostile. The monks wanted to join Baa; Baa never agreed a price.
- **On entry, the Voice:** "The soft ones here found a stone that drinks strength. They want to sell it to Baa. We
  do not buy what we can take."
- **Quest: The stone that drinks.**
  - Objective: use the Evil Crystal (event 9).
  - Dynamics: a choice at the crystal. Feed: every character gains 5 Might for good and the crystal dies (quest bit
    1045, as in the original). Carry: the crystal is taken as an item to the Fleshwright, and until it is delivered
    the party keeps the drain of the skull room (event 8, 10 Might lost).
  - On completion, the Voice. Feed: "You ate it. Good. Strength kept in a stone is strength wasted." Carry: "Bring
    it home whole. The Fleshwright will find a place for it in one of you."
  - Reward: experience; gold Small; the Might, or `Trophy: Evil Crystal`.
- **Script needs:** existing functions (`evt.AskChoiceWithAnswerSteps`). One new item.

### Temple of Tsantsa (`6t3`): Bootleg Bay, an island in the north

- **Original:** cannibals, head hunters and cobras. The heroes freed Sherell Ivanaveh from a cell (1164).
- **Kind:** remark. Act 2, early: its monsters (levels 5 to 14) would suit Act 1, but the island needs Soar.
- **Residents and stance:** cannibals are human and hostile. Cobras are hostile.
- **On entry, the Voice:** "Soft ones that eat soft ones, and keep the heads. Nothing here feeds us. Pass through."
- **Script needs:** existing functions.

### Temple of the Sun (`6t4`): Bootleg Bay, an island west of the centre

- **Original:** monks of the Sun under a Master Monk, with two minotaur guards. The heroes took the Sacred Chalice
  for the cleric's High Priest promotion (1131).
- **Kind:** remark. Act 2.
- **Residents and stance:** monks and minotaurs, all hostile. The placed Master Monk becomes the Abbot of the Sun,
  a named boss (1,600 hit points; `Trophy: Abbot's Sun Disc`).
- **On entry, the Voice:** "The soft ones pray here to a sun. Leave nothing that can pray."
- **Other lines:** at the cabinet with the chalice (event 13, item 2054): "Gold, and they pour water in it. Take
  it. The Renderer pays by weight."
- **Script needs:** existing functions.

### Temple of the Moon (`6t5`): Free Haven region (`outc2`), north-west corner

- **Original:** renegade druids of Cedric Druthers, cobras and a few medusas. Druid heroes prayed at the Altar of
  the Moon at midnight under a full moon, where Lady Fleise spoke to them (1143).
- **Kind:** remark. Act 2, late: mean level 18, with medusas of level 35 to 45.
- **Residents and stance:** druids are human and hostile. Cobras and medusas are hostile; nobody leads them.
- **On entry, the Voice:** "Druids, fighting other druids over a stone moon. Let them. The six altars still pay.
  Life first. Read the plaque for the rest." (Six altars give 5 points of a statistic each when used in the order
  on a plaque, events 16 to 22.)
- **Script needs:** existing functions.

## Named bosses and trophies

Hit points are BALANCE.md's. Each boss's blow is the row of its act there. Graft names, kinds and effects are
GRAFTS.md's.

| Boss | Map | Act | Built from | Hit points | Trophy | Graft and kind (GRAFTS.md) |
|---|---|---|---|---|---|---|
| Goblin chief | `6d01` | 1 | Goblin King; new name | 150 | Chief's Tusk | its new row |
| Queen Spider | `6d02` | 1 | Huge Spider, unique name 124 | 300 | Spider Queen's Heart (item 2101) | Broodmother's Gland, Gland |
| Damian, captain of the Dragoons | `6d06` | 1 | Brigand; new name | 500 | Captain's Gauntlet | its new row |
| Snergle, if killed | `6d05` | 2 | Dwarf Lord, unique name 126 | 1,000 | Snergle's Axe (item 2118) | Snergle's Edge, Talons |
| Lieutenant Jarvis | `6d07` | 2 | Lieutenant; new name | 1,000 | Jarvis's Helm | its new row |
| Abbot of the Sun | `6t4` | 2 | the placed Master Monk; new name | 1,600 | Abbot's Sun Disc | its new row |
| Fallen Defender | `6d04` | 2 | Defender of VARN, unique name 125 | 1,800 | Defender's Core | Defender's Core, Carapace |

- The Evil Crystal of `6t2` is not a boss. Carried home it is the trophy Evil Crystal, and GRAFTS.md makes it
  Hungering Shard, a Crown.
- Two more new names carry no trophy: the gate-warden outside Goblinwatch (a Goblin Shaman with the key) and Urok.
- Common grafts given by this chapter: Soft Sinew and Hardened Carapace (Act 1's one Hardened graft) in Act 1;
  Hardened Talons (if Snergle is spared) and Hardened Ganglion in Act 2.

## Hive Gate destinations proposed

HUB.md makes the final table.

| Destination | Kind | Opens when |
|---|---|---|
| Abandoned Temple, at its door on `oute3` (`6d02`) | landing, then nest | A landing from the start; a nest when "First nest" ends |
| Temple of Baa (`6t1`) | nest | "The house on the road" ends, won or lost; the first visit is on foot |
| Misty Islands, south shore at the Outpost door (`oute2`) | landing | Act 2 begins (the first Molt) |

Bootleg Bay needs none: it is walked to from `outd3`, and its town becomes a nest when it falls (TOWNS.md).

## Open questions

None.
