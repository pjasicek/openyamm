# Dungeons, middle band (Acts 2 and 3)

Summary: thirteen dungeons and five regions around Free Haven, Silver Cove and Blackshire. Eight entries carry a
quest; the rest get a remark. Stone's council counter is here (the Shadow Guild letter, then the Prince of Thieves
in the Free Haven Sewer) and so is Humphrey's (Lord Kilburn's shield, a timed flight run into Blackshire). Both
second Molt quests are here: Corlagon's Estate for the Hierarch, the Warlord's Fortress for the Warlord. In the
Silver Helm Stronghold the party protects Baa's man. The Arena is kept, as a landing the Prince of Thieves pays
with. The Four are never met here: the party finds only their traces. Sizes, clocks and rewards follow BALANCE.md,
"Final numbers".

## Everything in this file

The act is the level band that fits the monsters (BALANCE.md, "Where the monsters are"), wherever the door is.

| Name | Stem | Door | Act | Kind | Quest name |
|---|---|---|---|---|---|
| Free Haven | `outc2` | region | 2 | remark | none |
| Mire of the Damned | `outc3` | region | 2 | remark | none |
| Silver Cove | `outd1` | region | 2 | remark | none |
| Frozen Highlands | `outc1` | region | 2 | remark | none |
| Blackshire | `outb2` | region | 3 | remark | none |
| Lord Kilburn's chest | `outb2` | outdoors | 2 | story (council: Humphrey) | Kilburn's Shield |
| Shadow Guild | `6d08` | Frozen Highlands | 2 | story (council: Stone) | Fetzil's Letter |
| Free Haven Sewer | `sewer` | Supreme Temple of Baa | 2 | story (council: Stone) | The Prince Below |
| Dragoons' Keep | `6d10` | Free Haven | 2 | remark | none |
| Tomb of Ethric the Mad | `6d14` | Free Haven | 2 | remark | none |
| Snergle's Iron Mines | `6d09` | Mire of the Damned | 2 | remark | none |
| Silver Helm Stronghold | `6d12` | Silver Cove | 2 | directive | The Order Stays Ours |
| The Monolith | `6d13` | Silver Cove | 2 | remark | none |
| Icewind Keep | `6d15` | Frozen Highlands | 2 | remark | none |
| The Arena | `zarena` | landing | 2 onward | directive | The Proving |
| Corlagon's Estate | `6d11` | Castle Ironfist region | 3 | story (Hierarch Molt) | The Mind in the Crystal |
| Warlord's Fortress | `6d16` | Silver Cove | 3 | story (Warlord Molt) | The Name |
| Lair of the Wolf | `6d17` | Blackshire | 3 | directive | Keep the Curse |
| Temple of the Snake | `6t8` | Blackshire | 3 | remark | none |

## What the entries are built from

Each entry becomes the change file of its map (IMPLEMENTATION.md, "Where scenes and scripts come from"): scene
edits (who is placed, what a chest holds, which row a spawn point uses) and added events. Placing and naming an
actor is data, not engine work. "Existing functions" below means these:

| Need | What exists | Where |
|---|---|---|
| First-entry line; one event changed | `RegisterMapOnLoadEvent`, `ReplaceMapEvent`, `AppendMapEvent` | `assets_dev/worlds/mm6/events/maps/outb2_mmmerge.lua` |
| A stance that changes in play | `evt.SetMonGroupBit`, `evt.SetMonsterRelation` | `game/events/EventRuntime.cpp` |
| Items, chests, clocks | `HasItem`, `MM6.EnsureChestItem`, `RegisterMapTimerEvent` | `assets_dev/worlds/mm6/events/common/mm6_common.lua` |
| Named arrivals; a trophy in a corpse; a talk with choices | `evt.SummonMonstersById`, `evt.AddMonsterLoot`, `evt.AskChoiceWithAnswerSteps` | `game/events/EventRuntime.cpp` |
| A leader who stops the fight and speaks | `onHealthBelow`, `say`, `runEvent`, `setInvulnerable`, `onDeath` | `assets_dev/engine/behaviors/behavior.lua` |

- **Friend and foe** follow IMPLEMENTATION.md, "Friend and foe: one mechanism": the base list is set once at map
  load in the campaign's common script and cannot depend on a quest bit. A stance that changes in play uses the
  two calls above, repeated by the map's on-load event from quest bits.
- **Vassal**, as README.md has it: a lair stops fighting when its leader dies or submits. A leader who can submit
  stops the fight at a set fraction of his health and offers a talk with choices.
- **Traces.** Where an entry says "trace", the change file places a body, an opened chest or a cold camp.

## Regions

### Free Haven (`outc2`), Act 2

- **On entry, the Voice:** "The council sits here, over its oracle. You cannot take this town yet. Go under it and
  around it."
- **Hostile:** Archers and mages on the roads (human). The town is [TOWNS.md](TOWNS.md)'s.
- **Notable:** the first entry starts the clock of *Fetzil's Letter*. The sewer has no outdoor door (see its
  entry).

### Mire of the Damned (`outc3`), Act 2

- **On entry, the Voice:** "The dead walk here and nobody owns them. Do not waste claws on bones. The mine in the
  east matters."
- **Hostile:** ghosts and skeletons (ownerless dead); harpies (no leader in the data).
- **Notable:** one spot calls twenty Harpy Witches at once (map event 210). A remark there: "A roost. They were
  waiting for something that walks. You fly now."

### Silver Cove (`outd1`), Act 2 outdoors

- **On entry, the Voice:** "Druids. They put their hands on the ground and the ground tells them about us. Keep
  away from the town. Three doors in these hills matter."
- **Hostile:** Druids (human) and their gargoyles. The town is very hard and Act 3 (TOWNS.md); the three dungeon
  doors lie far outside its bell zone.
- **Notable:** the Circle of Stones (map event 211). A remark: "Stones in a ring. Their lady speaks to her druids
  here four days a year. Not today."

### Frozen Highlands (`outc1`), Act 2 outdoors

- **On entry, the Voice:** "Cold that someone keeps. That is not your errand. A thieves' hall in the south and a
  lost keep in the west are."
- **Hostile:** harpies, Magyars (human), Archers (human). White Cap is Act 3 (TOWNS.md). Two wells are ambushes
  (map events 100 and 101).

### Blackshire (`outb2`), Act 3

- **On entry, the Voice:** "Lizards with fire in them, wind with teeth, wolves that were men. This ground is too
  strong for you yet. Stay high. A knight died here by our claws. The Regent wants his shield. So do we."
- **Hostile:** Fire Lizards (beasts), air elementals, the wolfmen outdoors. Both dungeon doors lie outside the
  town's bell zone.
- **Story, *Kilburn's Shield* (Act 2, Humphrey's counter).** Regent Humphrey's council quest (QBit 1110) asks the
  Four whether Lord Kilburn was "slain by devils" and wants his shield. It lies in a chest outdoors (item 2119,
  chest 1, map event 68). The Queen gives the counter in her chamber when Act 2 begins, with Newton's and
  Stone's. Objective: the shield in the party's pack. Dynamics: a flight run under a clock of 14 days, which
  starts when the party first enters Blackshire. The region is level 23 to 60, far above an Act 2 party, so it
  casts Soar: in, open the chest, out. The town's Dragon Tower fires at a flying party
  (`MM6.RegisterDragonTowerTimer` in `mm6_common.lua`) unless it carries the keys from Icewind Keep. Lost: the
  Four have the shield, when the 14 days run out or, at the latest, when Act 2 ends; the script sets QBit 1328
  and the original event opens chest 2, which is empty. On completion: "Now the Regent can count his knights and
  never learn where this one went." Reward: Medium gold; `Trophy: Lord Kilburn's Shield`; Humphrey is denied to
  the Four. Existing functions are enough.

## Dungeons, Act 2

### Shadow Guild (`6d08`): Frozen Highlands, south-east corner, a short walk over the Free Haven border

- **Original:** the guildhall of the Prince of Thieves: thieves, assassins and genies, trap floors and four riddle
  doors. The heroes take a letter from Fetzil (item 2136, chest 1, map event 31) that says the Prince hides under
  Free Haven: the trail of Lord Stone's council quest.
- **Kind:** story (first half of Stone's counter, which the Queen gives in her chamber when Act 2 begins).
- **Residents and stance:** thieves, cutpurses and assassins: hostile (README.md: thieves are not Baa's). Their
  leader is the Prince, in the sewer; when he submits or dies this hall stops fighting. Genies: hostile, bound
  guards.
- **On entry, the Voice:** "Thieves. Their prince takes Baa's coin, but these do not know your faces. A letter here
  says where he hides. The Four are coming to read it. Read it first."
- **Quest, *Fetzil's Letter*.** Objective: pick up the letter. Dynamics: a clock: 14 days from the party's first
  entry into Free Haven. After that the Four have been: the bag is empty, the Rogue Leader lies dead in his room
  (a trace), and the Voice says: "You are late. The Four have been and gone. The prince is in a lord's cell." The
  hall's two named guards are the Rogue Leader (boss, 1,000 hit points) and the Lesser Genie (elite, 600). On
  completion: "Good. The Four will knock on an empty hall. Now go under Free Haven, through Baa's tunnel, and
  reach the one the letter names." Reward: Small gold; `Trophy: Rogue Leader's Hand`.
- **Script needs:** existing functions. The campaign's copy of the scene leaves the letter out of chest 1; the
  script puts it in while the clock runs (`MM6.EnsureChestItem`).

### Free Haven Sewer (`sewer`): the cult's tunnel from the Supreme Temple of Baa

- **Original:** rats, Baa clergy (Acolyte, Cleric, Priest of Baa) and thieves. The Prince of Thieves (NPC 802)
  hides behind a door that needs the Sewer Key. The heroes arrest him for Lord Anthony Stone (QBit 1122).
- **Ways in and out:** the cylinder in the Supreme Temple of Baa (`6t6`, map event 31) is the cult's tunnel; the
  sewer's own cylinder (map event 28) leads back. The six other exits (map events 20 to 25) come up inside houses
  in Free Haven and start a raid from inside the walls (TOWNS.md).
- **Kind:** story (second half of Stone's counter).
- **Residents and stance:** Baa clergy: friendly. Thieves: hostile, a possible vassal: they stop when the Prince
  submits or dies. Rats: hostile vermin. The map's own monsters are weak for the act; the fight is Lord Stone's
  men.
- **On entry, the Voice:** "Under the strongest town. The priests in these tunnels are ours. The thieves are not,
  yet. Their prince is behind a locked door. A lord wants him in chains. We want him in our debt."
- **Quest, *The Prince Below*.** Objective: the parley with the Prince is ended: he has submitted, or he is dead.
  Dynamics: a talk, then an ambush. The key to his door is in a grate (map events 12 and 13). A party that has
  held Fetzil's letter may speak with him (README.md: the leader of a lair). The Voice, before the choice: "Alive
  he opens a door for us. Dead he is a ring on your claw. Choose." *Submit:* he kneels, and every Shadow Guild
  lair follows him (README.md): this sewer, the Shadow Guild and the Hideout (`6d03`). *Kill:* he fights as an
  Act 2 boss (1,600 hit points). Either way Lord Stone's men come down a house stair as the talk ends: one town
  guard squad under Marshal Hugh Pellam (named elite, 600 hit points). The thieves stand aside. Lost: the Four
  have the Prince, when the letter's 14 days run out or, at the latest, when Act 2 ends; the party then finds
  the door forced and the room empty: a trace. On completion: "Lord Stone has an empty cell and nothing to show
  his council." Reward: Medium gold; Stone is denied to the Four. *Submit* adds the landing at the Arena (his
  guild took the bets there) and the thieves' road: the Shadow Guild's passages (its map events 65, 67 and 68)
  to Free Haven's north edge, `6d03` and `6d06`. *Kill* adds `Trophy: The Prince's Signet`.
- **Other lines:** the Prince: "Stone sent heroes. Baa sent devils. I know which pays." The Voice at a house
  exit: "This goes up inside their walls. Use it when you mean to raid."
- **Script needs:** existing functions. The Prince is placed as an actor in the campaign's copy of the scene.

### Dragoons' Keep (`6d10`): Free Haven, south edge

- **Original:** Dragoons (Fighter, Soldier, Veteran) and rats. The heroes fetch the stolen artifact dagger
  Mordred (item 2020, chest 10, map event 29) for a buyer in Free Haven.
- **Kind:** remark. **Residents and stance:** all hostile: human raiders, and rats.
- **On entry, the Voice:** "Robbers of the soft ones. They took a knife that drinks. We want the knife."
- **Loot:** the Fleshwright makes Mordred's Fang of it (GRAFTS.md). **Script needs:** existing functions.

### Tomb of Ethric the Mad (`6d14`): Free Haven, west edge

- **Original:** liches, skeletons and ghosts around Ethric (a named Power Lich), "the first lich". A Free Haven
  alchemist pays the heroes for Ethric's Skull (item 2084), to learn how to reverse lichdom.
- **Kind:** remark. **Residents and stance:** all hostile: Ethric is mad. He is a boss: 1,600 hit points.
- **On entry, the Voice:** "The first of the dead who would not lie down. A soft one would pay for his skull, to
  learn how to unmake such things. Bring it to us instead."
- **Loot:** `Trophy: Ethric's Skull`. **Script needs:** existing functions.

### Snergle's Iron Mines (`6d09`): Mire of the Damned, north-east edge

- **Original:** dwarves and oozes; the map's third family is the devil: one spawn point, and one more Devil Spawn
  comes with six dwarves when a cabinet is opened (map event 27). The heroes free a jailed steward, who gives
  them the Key to Snergle's Chambers (item 2108).
- **Kind:** remark. The map carries one step of *Metal for the Hive* ([DUNGEONS_EARLY.md](DUNGEONS_EARLY.md)):
  the key. The party takes the Cell Key (item 2192) from the cabinet and opens the steward's cell, which gives
  the Key to Snergle's Chambers (item 2108) without a talk. It is the only copy.
- **Residents and stance:** the devil is the Hive's buyer: friendly. Oozes: hostile. Dwarves follow Snergle's fate
  in Snergle's Caverns (`6d05`), which DUNGEONS_EARLY.md owns: hostile until the party has met him; vassals if he
  is spared; hostile for good if he is killed.
- **On entry, the Voice:** before Snergle is met: "The dwarf king's iron comes from here. One of ours counts it.
  The diggers will fight you until their king has knelt." Spared: "The diggers know who owns them now. Kill the
  slime, not the miners." Killed: "The king is dead and the iron has stopped. Take the mine apart."
- **Script needs:** existing functions.

### Silver Helm Stronghold (`6d12`): Silver Cove, centre of the map

- **Original:** swordsmen, fighters and sorcerers of the Fraternal Order of Silver. One placed Warlock carries the
  Ankh of Gerrard Blackames (item 2068); chest 1 (map event 16) holds a letter to him from "Zenofex" (item 2135).
  The ghost of John Silver (NPC 1079) says Gerrard murdered him for Baa; the heroes kill Gerrard for it.
- **Kind:** directive.
- **Residents and stance:** Gerrard and his inner circle, the sorcerers of the house, are Baa's own: friendly
  (README.md). The rest of the order, its swordsmen and fighters, is not: hostile, like the Outpost's knights
  (DUNGEONS_EARLY.md). The Regent's men arrive and are hostile.
- **On entry, the Voice:** "These knights do not know whom they serve. Their master does. He wears Baa's sign and
  has grown careless: a letter, a ghost, a girl who talked. The Regent's swords are coming to ask him questions.
  Knights can be replaced. He cannot. He must not answer."
- **Quest, *The Order Stays Ours*.** Objective: the letter taken from chest 1, and Gerrard alive when the third
  wave is dead. Dynamics: something to protect. The party cuts its way through the order's knights to Gerrard's
  rooms. Taking the letter starts the assault: three waves through the gate (5, 6 and 8 of a town guard squad,
  the last under Sir Owen Hale, a named elite with 600 hit points). The inner circle fights beside the party;
  Gerrard (lifted from 350 to 600 hit points) fights too and is easy to lose. If he dies the Ankh drops; picking
  it up still keeps the Order's secret, but the Order has no master and only the experience is given. On
  completion: "He lives and the letter is ash. The Order stays ours. Tell him we do not forgive a second
  letter." Reward: experience of a size BALANCE.md sets, Medium gold, `Graft: Hardened Carapace`.
- **Script needs:** existing functions. The inner circle is one group, made friendly with `evt.SetMonGroupBit`;
  the Regent's men are of the Guard and Archer families, set against it with `evt.SetMonsterRelation`.

### The Monolith (`6d13`): Silver Cove, south-west

- **Original:** druids of Cedric Druthers' Celestial Order, with earth and water elementals. A letter (item 2130)
  says they corrupt the Monolith to weaken Loretta Fleise's druids. The heroes deface the Evil Altar (map event
  24).
- **Kind:** remark. **Residents and stance:** all hostile: the druids are human and not Baa's; the elementals are
  bound to the place.
- **On entry, the Voice:** "Druids, turning their own holy stone sour. Not for us. It serves us anyway. Kill them
  if they bite. Leave the altar as it is."
- **Script needs:** existing functions.

### Icewind Keep (`6d15`): Frozen Highlands, west edge

- **Original:** ogres and renegade guards in Lord Stromgard's lost keep. The heroes fetch the Dragon Tower Keys
  (item 2106, chest 5, map event 25) for him: the first archer promotion (QBit 1145).
- **Kind:** remark. **Residents and stance:** all hostile: guards are human; the ogres have no named chief in the
  data.
- **On entry, the Voice:** "Ogres took this from a lord and he has not taken it back. The keys to the sky-towers
  are in his old chest. You fly now. You need those keys."
- **Loot:** the keys are kept, not sold. A party that holds them switches off a town's Dragon Tower by touching it
  (`MM6.TryDisableDragonTower` in `mm6_common.lua`).
- **Script needs:** existing functions.

### The Arena (`zarena`): a landing of the Hive Gate

- **Original:** an empty ring with no monsters of its own. The Arena Master sets fights at Page, Squire, Knight
  and Lord rank for gold; humans come by coach on Sundays (house row 471).
- **Decision:** kept as a quest: a fight sized to the party that can be repeated is worth more to the player than
  one more remark, and the arena runtime exists (`game/gameplay/ArenaRuntime.h`). No coach and no human on the
  map: a Devil Worker, the Pit Keeper, carries the arena topic (`ArenaTopicId`).
- **The rule, stated once for HUB.md:** the Arena is a landing. The Voidseer opens it when the Prince of Thieves
  has submitted (*The Prince Below*); a party that killed him never gets it. It is open on the seventh day of
  every week (`DayOfWeek`), the coach's old day, and on no other. Its quest is *The Proving*. A win pays gold as
  the runtime does, up to a limit that BALANCE.md sets.
- **Kind:** directive, Act 2 onward: opponents follow the party's level.
- **Residents and stance:** none of its own. The Keeper lets beasts and captives into the ring; no devil and none
  of Baa's people is drawn.
- **On entry, the Voice:** "The soft ones came here on the seventh day to watch each other bleed for coin. Now it
  feeds us. Fight what the Keeper lets in. Claws dull without work."
- **Quest, *The Proving*.** Objective: one win at each rank (`ArenaWinsPage` to `ArenaWinsLord` in
  `game/events/EvtEnums.h`, each at least 1). Dynamics: the party picks the rank; opponents run from half the
  party's level to twice it (`game/gameplay/ArenaRuntime.cpp`); the map allows no saving. On completion: "Four
  kinds of meat, four wins. The ring is ours." Reward: Medium gold, `Graft: Hardened Sinew`. Afterwards the ring
  stays open under the same rule.
- **Script needs:** the arena exists. **New work (S):** the opponent pool as a list, so that devils and Baa's
  clergy are left out (the overlay `zarena_1.scene.yml` takes one id range today).

## Dungeons, Act 3

### Corlagon's Estate (`6d11`): Castle Ironfist region, south-west corner

- **Original:** ghosts, skeletons and liches in the house of Corlagon, a sorcerer of Archibald's side who chose
  lichdom to plot against the Ironfists (scroll 2147). The heroes take the Crystal of Terrax (item 2077, chest 9,
  map event 50) to Lord Newton: the sorcerer's second promotion (QBit 1136).
- **Kind:** story: the Hierarch Molt.
- **Given:** by the Voice when Act 3 begins (the second meeting with the Four has ended), to a party with a
  Herald; the Queen grants the Molt in her chamber. "The dead in Corlagon's house keep a crystal. A wizard's
  whole mind is in it. The sorceress of the Four is sent for it. Bring it to us. Our Heralds will drink what she
  wanted."
- **Residents and stance:** ghosts, skeletons and liches: hostile, a possible vassal: their master is sane and
  hates what the Hive hates. The map's rows are level 12 to 40, so the campaign's copy sets each spawn point to
  the strongest row of its family and places Corlagon (not in the data) beside the crystal: a boss, level 46,
  3,600 hit points.
- **On entry, the Voice:** "The sorceress stood at this door and turned back. She will come again with the others.
  Be gone by then, with the crystal." The trace is a burnt ward on the door.
- **Quest, *The Mind in the Crystal*.** Objective: the crystal carried to the Queen. Dynamics: a choice with the
  master of the house. At half health Corlagon stops the fight and speaks: he gives up the crystal if his house
  is left to him. *Bargain:* take it with his leave; the dead stop fighting. *Break:* refuse and kill him; the
  dead fall with him. With the crystal in hand, bargain: "The dead one hates what we hate. That is enough for
  now. Let him keep his house." Break: "It is cold and it hums. Bring it home." In the chamber every Herald
  becomes a Hierarch and receives the Hierarch's Crest ([CLASSES.md](CLASSES.md)); 40,000
  experience each; Medium gold. The Queen keeps the mind in the crystal and hands back what is left of the
  stone: `Graft: Shard of Terrax`. *Bargain* adds `Spell book: Dominate`; *Break* adds
  `Trophy: Corlagon's Phylactery`. Alexis never becomes an Arch Mage and loses that power at the siege (STORY.md).
- **Script needs:** existing functions.

### Warlord's Fortress (`6d16`): Silver Cove, north-west

- **Original:** brigands, soldiers and Death Knights of level 40 to 80 under Kergmond, "the Warlord", a knight
  Lord Osric Temper discharged. The heroes bring Temper the Discharge Papers (item 2128, chest 11, map event 36):
  the knight's Champion promotion (QBit 1139). One door needs the Warlord's Key and two need both Storage Keys;
  the keys are in two chests of drawers (map events 45 and 46).
- **Kind:** story: the Warlord Molt.
- **Given:** by the Voice when Act 3 begins (the second meeting with the Four has ended), to a party with a
  Warrior; the Queen grants the Molt in her chamber. "A soft one near Silver Cove calls himself Warlord. The
  knight of the Four is sent to kill him and be raised for it. Kill him first. Bring his papers. The name is
  ours."
- **Residents and stance:** all human, all hostile. The data has no Warlord actor; the campaign places Kergmond
  behind the door of the Warlord's Key: a boss, level 46, 4,000 hit points, a blow of 80 to 120.
- **On entry, the Voice:** "Their knight's challenge is nailed to this gate. He means to come back for it. Leave
  him nobody to answer." The challenge is the trace.
- **Quest, *The Name*.** Objective: Kergmond dead and the Discharge Papers carried to the Queen. Dynamics: a
  garrison with a horn, the town bell indoors. The first fight in the yard sounds it; from then four of the
  fortress's own soldiers arrive every 60 seconds, eight alive at once, and give no experience (the bell's rule,
  TOWNS.md), until Kergmond is dead. So the party does not clear the fortress: it finds the keys, opens his door
  and kills him, and only then has quiet to open the storage rooms. In the chamber: "A name is a kind of shell.
  Wear it." Every Warrior becomes a Warlord and receives the Warlord's Horns (CLASSES.md); 40,000 experience
  each; Medium gold; `Trophy: Kergmond's Gauntlet`. Zoltan never becomes a Champion and loses that power at the
  siege (STORY.md).
- **Script needs:** existing functions; the horn is the bell of TOWNS.md on an indoor map.

### Lair of the Wolf (`6d17`): Blackshire, west

- **Original:** werewolves, swordsmen and oozes. The Werewolf Leader (a named actor) carries the Pearl of
  Putrescence (item 2078), which makes Blackshire's people turn at the full moon. The ghost of the paladin
  Balthasar (NPC 1080) tells the heroes where he hid the Pearl of Purity (item 2079, dug up at map event 56);
  touching the Wolf Altar with it (map event 54) ends the curse.
- **Kind:** directive, Act 3: wolves of level 20 to 40 behind Blackshire's lizards.
- **Residents and stance:** werewolves: hostile, a possible vassal. Swordsmen (human) and oozes: hostile.
- **On entry, the Voice:** "The soft ones of this valley turn into wolves under a full moon and do not know it. We
  did not make this. We like it. A dead paladin hid a pearl here that can end it. Dig it out and carry it out."
- **Quest, *Keep the Curse*.** Objective: the Pearl of Purity carried out of the map, with the altar whole
  (QBit 1041 clear) and the Werewolf Leader alive. Dynamics: a burden and a temptation. The dig spot gives the
  pearl without the ghost. While it is carried the whole party takes damage on a timer, and the Leader, who fears
  it, submits: "Take it far from here and we are yours." His wolves stand aside. The temptation is his own pearl:
  killing him (a boss, 4,000 hit points) gives `Trophy: Pearl of Putrescence`, but the curse leaves the valley
  with it and the quest fails. The altar still breaks if touched with the Pearl of Purity; that fails it too. On
  pick-up: "It burns you. Good, it is the right one. Walk." On completion: "The pearl is at the bottom of the
  Brood Pool. The valley keeps its wolves." Reward: Medium gold, `Graft: Elder Sinew`.
- **Script needs:** existing functions (the dig event without its ghost condition, `evt.DamagePlayer` on a map
  timer, the group bit).

### Temple of the Snake (`6t8`): Blackshire, Star Island

- **Original:** medusas and the peasants they turned to stone; the map table also lists dragons. The heroes rescue
  a man the medusas hold. A peasant named Q carries the Horn of Ros (item 2055), from a dragon "killed during the
  Night of Shooting Stars".
- **Kind:** remark. **Residents and stance:** all hostile: medusas answer to nobody.
- **On entry, the Voice:** "Snake-women. They turn the soft ones to stone and keep them. There is a man here who
  will not die. We would like to know why."
- **Q:** keeps his 16,000 hit points: an optional great fight for an Act 4 party. `Trophy: Horn of Ros`. The
  Voice at Q: "This is the one. He holds the horn of the dragon our landing killed. Open him."
- **Script needs:** existing functions.

## Named bosses and trophies

For [GRAFTS.md](GRAFTS.md), which decides what each trophy becomes; the kind is a suggestion.

| Who | Map | Act | In the data today | Here | Trophy, suggested kind |
|---|---|---|---|---|---|
| Rogue Leader | `6d08` | 2 | named Rogue, 133 hit points | boss, 1,000 | Rogue Leader's Hand, Sinew |
| Lesser Genie | `6d08` | 2 | named Genie, 136 hit points | elite, 600 | none |
| The Prince of Thieves | `sewer` | 2 | NPC 802, no actor | parley; if fought, boss, 1,600 | The Prince's Signet, Crown |
| Marshal Hugh Pellam | `sewer` | 2 | new | elite, 600 | none |
| Ethric | `6d14` | 2 | named Power Lich, 280 hit points | boss, 1,600 | Ethric's Skull (item 2084), Gland |
| Gerrard Blackames | `6d12` | 2 | unnamed Warlock, 350 hit points | Baa's own, 600; must live | none |
| Sir Owen Hale | `6d12` | 2 | new | elite, 600 | none |
| Corlagon | `6d11` | 3 | not placed | boss, 3,600; submits at half | Corlagon's Phylactery, Ganglion |
| Kergmond | `6d16` | 3 | not placed; named in item 2128 | boss, 4,000 | Kergmond's Gauntlet, Talons |
| Werewolf Leader | `6d17` | 3 | named Greater Werewolf, 420 hit points | submits; if fought, boss, 4,000 | Pearl of Putrescence (item 2078), Gland |
| Q | `6t8` | 4 | named peasant, 16,000 hit points | optional | Horn of Ros (item 2055), Crown: shows a target's wounds |

Two that are not boss drops: Mordred (item 2020, `6d10`) is GRAFTS.md's Mordred's Fang; Lord Kilburn's Shield
(item 2119, `outb2`) is a trophy, suggested kind Carapace.

## Hive Gate destinations proposed

| Destination | Map | Nest or landing | Opens when |
|---|---|---|---|
| The Arena | `zarena` | landing | The Prince of Thieves has submitted; open on the seventh day only |

The sewer needs none: it is entered from the Supreme Temple of Baa, which is on the gate. The Silver Helm
Stronghold is not a nest (README.md). [HUB.md](HUB.md) makes the final table.

## Open questions

None. BALANCE.md, "Final numbers", limits the Arena's gold for each visit and says how the Stronghold's
experience is counted.
