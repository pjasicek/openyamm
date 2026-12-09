# Staged battles

Summary: a staged battle is a list of stages run by one shared Lua helper. A stage spawns groups at named markers,
gives each an order and ends on a condition. Today's script functions can already do all of it. This chapter uses
the pattern for the town bell and for the four meetings with the Four: the road (Act 1), the circus (Act 2), the
fourth crystal in `6t6` (Act 3) and the siege at `outa1` and inside the Hive (Act 5). Things the party defends are
**meters**: numbers the script lowers while enemies stand beside them, because monsters cannot attack objects.
Falagar's recall saves the Four in meetings 1 to 3; at the siege he is on the field and can be killed. Numbers are
BALANCE.md's "Final numbers". No battle needs new engine work to run.

## What scripts can do today

All `evt` functions are in `game/events/EventRuntime.cpp`. Behaviour commands (per-monster Lua) are in
`assets_dev/engine/behaviors/behavior.lua`; their guide is `devdocs/ACTOR_SCRIPTING_INVESTIGATION.md`. The calls that
build a battle are in the pattern's table below. These are the others this chapter uses:

| Need | Function | Note |
|---|---|---|
| Attack a chosen actor | Not possible for MM6 monsters | `evt.SetActorTarget` takes an actor only on the MM9 loop (`setMapActorTarget`, both world runtimes) |
| Leave the map with an effect | Behaviour command `self:leave(effect)` | |
| Unkillable for a while | Behaviour command `self:setInvulnerable(on)` | Hesper's High Pyre ties it to a QBit |
| React to health | Behaviour handler `onHealthBelow = {[0.25] = fn}` | Sees damage, cannot cancel it |
| Is the party under Shroud | `IsInvisible()` | `assets_dev/engine/scripts/common/event_support.lua` |
| Keep state | `evt.GetMapVar`, `evt.SetMapVar`, QBits, `evt.SetGlobalVar` | Map variables are saved with the map (`game/maps/SaveGame.cpp`) |
| End the game | `evt.ShowMovie(name, false)`, then `evt.ReturnToMainMenu()` | As `assets_dev/worlds/mm6/events/maps/hive_mmmerge.lua` |

Working examples to copy from:

- **MAW's Endless Arena**, `assets_dev/engine/rulesets/maw/events/maps/d42_maw.lua`: 70 lines, one timer; the next
  wave comes when the last is down or after a wait.
- **Hesper's Hive Queen**, `assets_dev/worlds/hesper/events/maps/hh_d14.lua`: health stages, timed waves, a cinematic.
- **Hesper's outdoor vents**, `assets_dev/worlds/hesper/events/maps/hh_kreegfall.lua`: a new group arrives only when
  the party is near and the last group is dead. This is the town bell in small.

Four limits shape the design:

1. **48 fighters.** Only the 48 actors nearest each party think and move; the rest stand still (`MaxActiveActorUpdates`
   in `game/outdoor/OutdoorWorldRuntime.cpp` and `game/indoor/IndoorWorldRuntime.cpp`). Outdoors they must also be
   within 5,632 units. A battle keeps at most **24 living enemies and 16 allies** on the map.
2. **Monsters cannot damage objects.** `devdocs/INDOOR_DESTRUCTIBLES.md`: "Monsters do not damage destructibles".
3. **No order "attack that actor"** for MM6 monsters. They pick targets by faction.
4. **Monster healing is self-only** (`applyMonsterSelfHealSpell` in `game/gameplay/GameplayActorAiSystem.cpp`).

## The pattern

A battle is a table of data that the helper reads. Its monsters are the campaign's own rows.

- A battle has **stages**, run in order.
- A stage **spawns** enemy groups at markers, each with an **order**: `hold`, `walk` (go there, fight what you meet),
  `run` (go there, ignore fights) or `party` (attack the party). It may spawn **allies** and may give a new order to a
  group already on the map.
- A stage **ends** on one condition: groups dead, a named actor dead, time passed, or the party at a place.
- A battle has **things that must live**. An **actor** dies by ordinary damage. A **meter** is a number from 100 to 0
  that drops while tracked enemies stand in its zone, or when a runner arrives.
- A battle has a **win** and a **loss** result: a QBit and a map event.

```lua
Battle.define{
    id = "crystal",                                -- state: map variables named battle.crystal.*
    markers = {tunnel = {...}, door = {...}, nave = {...}, crystal = {...}},
    mustLive = {
        crystal      = {kind = "meter", zone = "crystal", radius = 700, perEnemy = 2, onZero = "lose"},
        silvertongue = {kind = "actor", group = 310, onDeath = "note"},   -- changes the result only
    },
    stages = {
        {
            name   = "tunnel",
            voice  = "They are in the tunnel. Hold the door.",
            spawn  = {{monster = SOLDIER, count = 16, at = "tunnel", order = {"walk", "nave"}, group = 301}},
            allies = {{monster = BAA_PRIEST, count = 8, at = "nave", order = "hold", group = 311}},
            ends   = {dead = {301}},               -- or named = 305, after = 75, partyAt = {"door", 600}
        },
        -- more stages
    },
    win  = {qbit = Q.CrystalKept, event = 520},
    lose = {qbit = Q.CrystalLost, event = 521},
}
```

| Part | Built from |
|---|---|
| `spawn`, order `hold` | `evt.SummonMonstersById{monster, x, y, z, count, radius, group, hpScale, levelBonus, boss, loot, hostile, patrol, effect}`. It returns the actor indices. A spawned monster keeps its place and fights what comes |
| Order `walk` | The `patrol` field of that call |
| Order `run` | `evt.MoveActorTo(actor, x, y, z, arrivalEvent, true)`; arrival runs a map event |
| Order `party` | `evt.SetActorTarget(actor, "party")` |
| `allies` | `hostile = false` on the spawn, then `evt.TurnGroup(group)`: for good when no time is given |
| `ends.dead`, `ends.named` | `evt.CheckMonstersKilled(ActorKillCheck.Group, group, n, false)`, where n = 0 means all; a named actor is a group of one |
| `ends.after` | A counter the tick raises |
| `ends.partyAt` | `evt.GetPartyPosition()` and a distance test |
| Must-live actor | `RegisterMonsterKilledHook`: it fires indoors and outdoors, whoever made the kill |
| Meter | A map variable; the tick reads `evt.GetMapActorPosition` of the tracked enemies; `evt.StatusText` shows it |
| The 24-enemy limit | With s spawned from a group, "fewer than c alive" is `evt.CheckMonstersKilled(Group, g, s - c + 1, false)` |
| Tick | One `RegisterMapTimerEvent(eventId, 150, fn)` per map: 150 game seconds, which is 5 real seconds |
| Results | QBits, then `evt.PlayCinematic(id, doneEvent)`, `evt.SimpleMessage`, `evt.MoveToMap` |

**One shared helper: yes.** A single file, `kreegan_battle.lua` in the campaign's `events/common/` folder
([IMPLEMENTATION.md](IMPLEMENTATION.md) names the file), used by every battle and every town. It is about 300 lines
of Lua and no engine change: **New work (M)**. A spawn list larger than the limit is held back and sent as others fall.

## The town bell

A raid is the same helper with one endless stage. The words are [TOWNS.md](TOWNS.md)'s: a town has a **bell zone**, a
**standing garrison** at its posts and **waves** that arrive at its muster points.

**How it runs**

1. The map loads. If the town's fallen QBit is set, there is no bell.
2. The party is inside the bell zone and not under Shroud (`IsInvisible()`). The bell rings (`evt.PlaySound`,
   `evt.StatusText`). A shrouded party rings it with its first attack or spell, which ends Shroud.
3. Every `every` seconds, if fewer than `alive` wave defenders live and the reserve is not spent, a wave arrives at
   a muster point between 1,500 and 5,000 units from the party, so it is inside the active range. Its order is `party`.

**The numbers** are the eight rows of BALANCE.md's squad table, by town tier: a wave of 4 to 8 defenders (`wave`),
every 60 to 30 seconds (`every`), with 8 to 24 alive at once (`alive`).

**What each town supplies** (TOWNS.md): the zone (x, y, radius), the muster points, the squads a wave is drawn from,
those three numbers, and the group and QBit of the commander and of each general. A dead general's squads leave the
waves. The helper adds two values of its own: the **reserve**, the number of waves one raid can call (6 in easy, low
and medium towns, 8 in hard towns, 12 in very hard ones), and the stand-down time of 60 seconds.

**Wave defenders give no experience and drop nothing** (README.md). The standing garrison and the bosses do. No loot
is the `loot` field. No experience is **New work (S)**: an `experience` field beside it. Until then the wave
defenders are separate rows with no experience.

**What stops the bell**

- **The Fall.** The commander and every general are dead (the kill hook sets their QBits). The bell stops for good.
- **The reserve is spent.** No more waves this raid. The commander still stands; the party may go for him.
- **The party stays outside the zone** for 60 seconds.
- **The party leaves the map**, or dies and wakes at the Hive.

**Leaving the map** (`RegisterMapOnLeaveEvent`): the bell stops, living wave defenders are hidden
(`evt.SetMonGroupBit` with the invisible bit) and the wave count returns to zero. The reserve refills only as days
pass (README.md; TOWNS.md has the rate), so stepping out and in gains nothing.

**What the save keeps.** Map variables: bell on or off, wave count, reserve left, the day of the last raid. QBits:
each general dead, the town fallen. Living defenders are saved with the map's actors, so a save made in a raid loads
into the same raid. Generals are QBits because an outdoor map refills after some months; on load the helper removes
them again.

## The Four

The Four are monster rows of the campaign's own id range: one row per hero per meeting, 16 rows, and one for Falagar.
Monster modifiers and faction rules accept only ids of a world's own range (`devdocs/MONSTER_MODIFIERS.md`,
`devdocs/ENERGY_SHIELDS_AND_RELATIONS.md`).

### Numbers

From BALANCE.md. Hit points and armour class are in the order Zoltan / Roderick / Serena / Alexis.

| Meeting | Party level | Their level | Hit points | Zoltan's blow | Roderick's blow | Alexis, one target / all | Armour class |
|---|---|---|---|---|---|---|---|
| 1. The road (Act 1) | 8–12 | 20 | 800 / 700 / 450 / 400 | 4D6+16 | 4D5+12 | 25 / 15 | 40 / 35 / 25 / 15 |
| 2. The circus (Act 2) | 22–28 | 35 | 2,400 / 2,100 / 1,400 / 1,200 | 5D8+32 | 5D7+24 | 60 / 35 | 60 / 50 / 35 / 25 |
| 3. The crystal (Act 3) | 42–52 | 55 | 5,500 / 5,000 / 3,400 / 3,000 | 6D10+77 | 6D8+61 | 120 / 70 | 80 / 70 / 50 / 35 |
| 4. The siege (Act 5) | 70–75 | 80 | 12,000 / 10,000 / 7,000 / 6,000 | 8D10+136 | 8D8+108 | 200 / 110 | 100 / 85 / 60 / 45 |

### Attacks, spells and signatures

Spells are only those monsters can cast (`game/gameplay/MonsterSpellSupport.cpp`).

| Hero | Attack and spells | Signature, at every meeting |
|---|---|---|
| **Zoltan**, knight | Melee, Physical. No spells | **The charge.** Modifier `charge`: a dash with a warning and a knock-back, every 8 seconds. Also `never_staggers` |
| **Roderick**, paladin | Melee, Physical. Spirit Lash from meeting 2; Bless, Heroism and Heal on himself | **The dome.** Every 30 seconds a 400-unit dome for 12 seconds (`self:addWard`). Missiles from outside break on it: go in with claws |
| **Serena**, cleric | Mind Blast, later Psychic Shock; Harm, later Flying Fist; Dispel Magic from meeting 3. Their damage is BALANCE.md's | **She heals the others.** Every 6 seconds the most hurt hero within 2,000 units regains 6 % of his maximum |
| **Alexis**, sorceress | One target: Fire Bolt, Lightning Bolt, later Implosion and Incinerate. All: Fireball, at the siege Meteor Shower | **She keeps away.** Modifier `kites_party`: she holds her range |

- All four carry the `boss` modifier: a skull on the health bar. As README.md rules for named bosses and the Four,
  they cannot be dominated, and Hold stops them for only a few seconds (BALANCE.md has the figure, SPELLS.md the
  work).
- **Second powers, at the siege only.** By then Zoltan is a Champion and Alexis an Arch Mage. Zoltan has **second
  wind** (modifier `frenzy`: under half health he strikes faster). Alexis has **the blink** (modifier `blink`: she
  blinks away when hit). The party's second-Molt tasks take them away (table below).
- Serena's healing is a script, since monsters heal only themselves. Her behaviour runs a map event
  (`self:runEvent`); the event reads the others with `evt.GetMapActorHp`, raises one with `evt.SetMapActorHp` and
  shows it with `evt.SpawnActorEffect`. The lesson for the player: deal with Serena first.
- Meteor Shower indoors needs the modifier `indoor_meteor_shower`. Alexis does not get it; indoors she uses Implosion.

### Falagar

Falagar is the wizard who pulled the Four out of Sweet Water three years ago. He is why they cannot be finished early.

**Meetings 1 to 3: the recall.** He is not on the field.

- A hero at **a quarter of his hit points** or less stops, becomes untouchable (`self:setInvulnerable(true)`) and a
  second later is gone in a column of light (`self:leave(effect)`). The light is Falagar's recall.
- When **two** heroes have gone, his voice is heard, "Back. All of you. Not today.", and the other two go at once.
  The map event hides them (`evt.SetMonsterBit`, invisible) with the same light (`evt.SpawnWorldEffect`).
- That is the party's win in meetings 2 and 3.
- Scripts see damage but cannot cancel it. With the final numbers no single hit can kill a hero from above a
  quarter; if one does, the kill hook treats the death as the recall: the body goes in the light, without loot.

**The siege: the hold.** He marches with the crown's company in stage 3. He has nowhere left to send them, so he
holds them up: while Falagar lives, a hero at a quarter of his hit points or less cannot be hurt. His death ends
it, and then the Four can die. Each hero's behaviour sets `self:setInvulnerable` from his own health and a QBit
that the kill hook sets when Falagar dies, as Hesper's High Pyre does.

| | Falagar at the siege |
|---|---|
| Level, hit points, armour class | BALANCE.md |
| Attack | Lightning Bolt and Implosion on one target; the damage is BALANCE.md's |
| Behaviour | `kites_party`: he stays behind the soldiers. `boss`, with the same rule for Hold and Dominate |
| Line | "There is nowhere left to send you. Stand. I will hold you up." |

### What the party's choices change at the siege

The table in [STORY.md](STORY.md), turned into numbers. Each row is a QBit the helper reads.

| Thing | Effect on the last fight |
|---|---|
| Council seats (the six lords and Silvertongue's) | Each seat the Four won sends one company of 8 under a named captain, even if that lord died afterwards (STORY.md, "The council") |
| Prince Nicolai returned (meeting 2 lost) | One Royal guard company; every garrison grows (TOWNS.md) |
| Castle crystals the Four hold (0 to 3) | A blessing each: all four get +10 % hit points and +3 levels (`hpScale`, `levelBonus`) |
| Fourth crystal lost | A fourth blessing |
| Silvertongue alive | Four Baa priests fight beside the party at the Hive's door |
| The Four have blasters (all four or none) | Every hero gains a ranged Energy attack. Without the Ritual they go for the Queen inside the Hive, and her meter drops three times as fast |
| The Four have the Ritual | Inside the Hive they go for the reactor, with or without blasters |
| Each town still standing | One company; Castle Ironfist and Silver Cove send two. Free Haven always falls in Act 4, so it sends none |
| The party did the Warlord's Fortress task (`6d16`) | Zoltan never became a Champion: no second wind |
| The party did the Corlagon's Estate task (`6d11`) | Alexis never became an Arch Mage: no blink |

## Meeting 1: the road (Act 1)

Where: `outd3`, the road at the door of the Temple of Baa (`6t1`), outside Castle Ironfist's bell zone. It starts when
the party steps out of `6t1` after meeting the cult (STORY.md, "What starts each act"); the scene and the Voice's
lines are in [DUNGEONS_EARLY.md](DUNGEONS_EARLY.md).

One stage. The Four (meeting 1 rows) get the order `party`.

| It ends when | Result |
|---|---|
| The party is more than 5,000 units away, or leaves the map (the temple door counts) | Driven off |
| A second party member falls, or the party dies | Driven off: the Voice calls the party home (`evt.MoveToMap`) |
| The recall fires (unlikely) | The Four withdraw. No trophy |

The tick reads each member's state (`evt.ForPlayer`, `evt.Cmp`). Whatever the result, the story moves on: 4,000
experience, a QBit, the Four gone in Falagar's light, and the Voice gives the first Molt task. Running is always
possible: Zoltan's blow is a third of a Spawn's hit points and no spell of Alexis kills a healthy Spawn (BALANCE.md).

## Meeting 2: the circus (Act 2)

Where: the circus at Bootleg Bay (`outd2`; TOWNS.md, "Special places"). It starts the moment Prince Nicolai joins the
party as a follower; he is at the circus only once the Queen has given "The heir". The Four (meeting 2 rows) arrive
at TOWNS.md's marker `road`, the road junction 2,500 units from the tent, with the order `party`. The Voice: "The
Four are here for the boy. Do not fight for pride. Bring him home."

**What must live: the boy.** He is a follower, so he is where the party is. "The Four reach the boy" is a meter of
100 points: each hero within 400 units of the party costs it 2 points every 5 seconds.

| It ends when | Result |
|---|---|
| The party leaves the map with the boy: on foot, by Soar, or by the Hive Gate spell | **Won.** The boy is held in the Hive |
| The recall fires | **Won**, the same. No trophy |
| The meter reaches zero | **Lost.** Roderick has the boy, and the recall takes all five |
| The party dies | **Lost.** No second try |

- The Hive Gate is not a free way out. Below Grandmaster the cast fails while enemies are alerted (the Town Portal
  case in `game/party/PartySpellSystem.cpp`), and no one is a Grandmaster in Act 2. The party must first break away.
- Won also earns an Elder graft of the party's choice of kind, waiting in the Queen's chamber.
- Lost means the QBit "Prince Nicolai returned" and the follower removed (`evt.RemoveFollowerNpc`). The Voice: "The
  boy is theirs. The soft ones will be braver now."
- Either way the fight pays 20,000 experience when it ends (BALANCE.md), and its end starts Act 3.

## Meeting 3: the fourth crystal (Act 3)

Where: the Supreme Temple of Baa (`6t6`), indoors. From the start of Act 3 the Queen offers the topic "The fourth
crystal". Taking it settles the three castle crystals (any the party has not carried home, the Four have), and the
battle begins when the party next enters `6t6`. The Four do not cross Hermit's Isle: they come up the cult's tunnel
from the Free Haven Sewer.

Markers, from [HUB.md](HUB.md)'s table: `tunnel` (the mouth of the cult's tunnel), `door` (the entry hall, where the
passage from the tunnel room opens), `side` (the door of the south-west rooms, on the nave's upper level), `nave`
(the floor of the great hall), `cell` (the first cell of the east wing) and `crystal` (the north end of the bottom
chamber).

**What must live**

- **The crystal**: a meter, 100 points. It loses 2 points every 5 seconds for each hero within 700 units. One hero
  alone needs about four minutes; all four need one. At zero the battle is lost.
- **Silvertongue**: an actor with 1,200 hit points at `cell`, turned to the party's side with `evt.TurnActor`. Every
  enemy that sees him then attacks him: actors hostile to the party target actors that fight for it
  (`resolveFactionTargetPolicy` in `game/gameplay/GameplayActorService.cpp`). His death does not end the battle.

**Allies**: eight Baa priests at `nave`, their post. The temple's other staff are hidden while the battle runs.

| Stage | What happens | Ends when |
|---|---|---|
| 1. The tunnel | 16 soldiers at `tunnel`, order `walk` to `nave`, eight at a time | All are dead |
| 2. The Four | The Four and 8 soldiers at `tunnel`, order `walk` to `nave`. Four of the Regent's knives step out at `side`, order `walk` to `cell` | 75 seconds pass, or the recall fires |
| 3. The chamber | Zoltan and Roderick get the order `run` to `crystal`; Serena and Alexis `walk` after them. The meter runs | The recall fires, or the meter is at zero |

The party has one body: holding the `door` leaves Silvertongue to his priests, and going to his `cell` lets the Four
reach the crystal sooner. A runner ignores the party, so the party gets free blows, and bodies in a passage can
stop him: stuck for 10 seconds, he gives up and fights (`game/gameplay/ScriptedActorMoves.cpp`), and is sent again
30 seconds later. While the battle runs the helper sets the quest bit "the gate is shut" (SPELLS.md): the Hive Gate
spell and Beacon cannot be cast, and the temple's own ring does not answer.

**Results.** Two separate QBits.

| Result | Yes | No |
|---|---|---|
| The crystal is kept: the recall fires before the meter is at zero | Carried to the Hive. 60,000 experience and a Royal graft of the party's choice of kind | A hero lifts it and all four vanish. The Four gain a blessing. 30,000 experience |
| Silvertongue lives | He keeps serving; four Baa priests join the siege | No priests at the siege; his services end |

A loss does not end the game. The Voice: "It is gone. Remember their faces. They will come to us next." Either
result starts Act 4.

## Meeting 4: the siege of the Hive (Act 5)

It starts when the party takes the Queen's topic "Let them come", which she offers once the Oracle is silenced.
Whatever the party has not done by then, the Four have done.

### The army

A company is one wave of 8 soldiers from BALANCE.md's very hard Act 4 row: royal guard, knights and mages of levels
45 to 60. The helper counts companies from QBits when the battle starts.

| Source | Companies |
|---|---|
| The crown's company, with Falagar | 1, always |
| Each town still standing | 1; Castle Ironfist and Silver Cove 2. Never Free Haven: it falls in Act 4 |
| Each council seat the Four won | 1, with a named captain, even if the lord died afterwards |
| Prince Nicolai returned | 1 Royal guard |

At most 12 companies take the field. Each company above 12 gives all soldiers +5 % hit points instead. A company
arrives every 30 to 35 seconds while fewer than 24 soldiers live.

### Outdoors: Sweet Water (`outa1`)

Markers, from HUB.md's table: `road` (where the army arrives: the south slope below the plateau, 4,500 units from
the Hive's door, so that everyone is inside the active range), `ridge` (the lip of the plateau above that slope,
1,000 units from the door) and `gate` (the Hive's door).

**What must live: the gate**, a meter of 100 points. Its loss is not a defeat; it moves the battle inside.

**Allies**: 12 devils in two groups, plus four Baa priests if Silvertongue lives. Vassals do not fight.

| Stage | What happens | Ends when |
|---|---|---|
| 1. The towns | The town companies, order `walk` to `gate`. Two sappers in each company get the order `run` to `gate`; a sapper who arrives costs the gate 5 points and dies in his own blast | All are dead |
| 2. The banners | The council's companies and the Royal guard, each behind its captain | All are dead |
| 3. The Four | The Four (meeting 4 rows, with every blessing), Falagar and the crown's company, order `walk` to `gate`. Each hero within 700 units of the gate costs it 2 points every 5 seconds | The Four are dead, or the gate is at zero |

If the fourth hero dies here, the battle is won outdoors and the Hive is never entered. Leaving `outa1` does not
reset the siege: its stage and the gate's points stay in map variables. The quest bit "the gate is shut" is set
from the first stage to the ending.

### Inside: the Hive (`hive`)

This is the party's home map. When the gate reaches zero the party is moved to the gate ring in the Great Chamber
(`evt.MoveToMap`). The health of each living hero and of Falagar is carried over as a percentage
(`evt.SetGlobalVar`). Eight devils of the last guard stand with the party; the keepers of the home are hidden.
Markers, from HUB.md's table: `gate_hall` (the Great Chamber, at the foot of the Gallery stair, 1,500 units south of
the ring), `reactor` (the Reactor's dais) and `queen` (the Queen's chamber).

What the Four go for is STORY.md's table:

| The Four carry | They go for | If its meter reaches zero |
|---|---|---|
| The Ritual of the Void, with or without blasters | The reactor | **Defeat** |
| Blasters, no Ritual | The Queen | **Defeat** |
| Neither | The reactor, in despair: "If we cannot kill her, we end all of it." | **Defeat by fire** |

| Stage | What happens | Ends when |
|---|---|---|
| 4. The Great Chamber | The living heroes, Falagar if he lives and up to 8 soldiers enter at `gate_hall`, order `party` | 90 seconds pass, or two heroes are dead |
| 5. The Deep | The sealed doors open (`evt.SetDoorState`). The heroes get the order `run` to the goal's marker, `reactor` or `queen`. The goal is a meter of 100 points: 2 points per hero within 700 units every 5 seconds, three times that against the Queen with blasters | The Four are dead, or the meter is at zero |

The Queen and the Reactor are untouchable all through the campaign (`self:setInvulnerable(true)`), so no stray blow
ends the game. The meter is the goal's life in this battle.

### The three endings

| Ending | Exact trigger | What plays |
|---|---|---|
| **Victory** | The kill hook sees the fourth hero die, outdoors or inside | A victory cinematic (`evt.PlayCinematic`), the QBit, 120,000 experience. Each of the Four leaves a trophy (GRAFTS.md). Play continues |
| **Defeat by fire** | The reactor's meter reaches zero and the Four carry neither the Ritual nor blasters | `evt.ShowMovie("mm6end2", false)`, then `evt.ReturnToMainMenu()`: the original bad ending |
| **Defeat** | The Queen's meter reaches zero, or the reactor's meter reaches zero and the Four carry the Ritual | A defeat movie (the original good ending, seen from inside), then the main menu |

## Allies

- **Who.** Devils of the Hive and Baa priests, spawned by the battle. Broodlings hatched by the party count against
  the same limit of 16. Vassals never fight in battles.
- **How they fight.** `evt.TurnGroup(group)`: the group attacks every actor hostile to the party, and those attack
  it back, indoors and outdoors. Who is friendly and who is hostile on a map is set by that map's script
  (IMPLEMENTATION.md). Alone, allies hold their marker, fight what they see and come back to it.
- **What the party can order.** Before the siege, in talk with the Queen: where each group stands (`gate` or `ridge`).
- **What the party cannot order.** Follow me, hold fire, attack that one. Allies never change maps with the party.
  Such orders would be **New work (L)** and are not proposed.
- **Experience.** Under Standard rules only the party's own kills give experience (`game/rules/ExperienceRules.h`),
  so each battle pays a lump of experience when it ends.

## Dying in a battle

README.md: "A party that dies wakes at the Hive and keeps its gold." Each battle adds one rule.

| Battle | Rule | What happens |
|---|---|---|
| Town bell | **Reset** | Dying is leaving the map: the raid resets |
| 1. The road | **Continue** | Counts as driven off; the story moves on |
| 2. The circus | **Lost** | The boy is returned to the Regent. No second try |
| 3. The crystal | **Lost** | The crystal is lost and Silvertongue dies. No second try |
| 4. The siege, outdoors | **Continue** | The party wakes at `gate`, outside the Hive's door. The gate loses 25 points |
| 4. The siege, inside | **Lost** | The Four reach their goal: the ending for that goal plays |

The last row needs no new code: a world's `partyDeath` setting can say when a death is a wake-up and when it is a
lost game that returns to the autosave (`when`, `otherwise` in `game/content/ContentManifest.h`). The campaign
should also turn on `autosave: arrival`, so each battle has a save at its door.

## Turn-based mode and co-op

**Turn-based.** Allowed in every battle. Stages that end on deaths are not affected. Timers stand still on the party's
turn and advance by about 1.7 seconds each turn (`devdocs/TURN_BASED_COMBAT_AUDIT.md`), so a 45-second wave interval is
about 27 turns and a meter drops once every three turns. Monsters also act once a turn, so the pace against them
holds. Two things were not checked and need a scenario each: runners (`evt.MoveActorTo`) and allies taking turns.

**Co-op.** The host's game runs monsters, scripts and time (`devdocs/plans/MULTIPLAYER_LISTEN_SERVER_ARCHITECTURE.md`),
so a battle runs once for everyone. A defeat is only when every player is down, so the death rules above apply then.
"The party is at a place" must mean any player's party.

## New engine work

Only the helper is required. Every other item has a fallback that costs nothing.

| Item | Size | Where | Why | Fallback |
|---|---|---|---|---|
| The battle helper `kreegan_battle.lua` | **M**, Lua only | The campaign's `events/common/` (IMPLEMENTATION.md) | Every battle and town uses it | None: required |
| An `experience` field on `evt.SummonMonstersById` | **S** | Beside `dropsLoot` in `game/gameplay/GameplayMonsterSpawn.h` | Wave defenders give no experience | Separate wave rows with no experience |
| One quest bit in the campaign's range, "the gate is shut", checked by the Hive Gate spell and by Beacon | **S** | SPELLS.md owns it ("The gate is shut"); the helper only sets and clears the bit | No gate out of the crystal defence or the siege | Leaving `6t6` loses the battle; leaving `outa1` costs the gate 25 points |
| Outdoor actors with a script order join the active set first, as indoors | **S** | `selectOutdoorActiveActorMask`, `game/outdoor/OutdoorWorldRuntime.cpp` | Sappers and far companies otherwise stand still | Spawn within 4,500 units; keep 40 alive |
| A health floor: a boss cannot fall below 1 while a flag is set | **S** | Beside `invulnerable` in `game/gameplay/ActorBehaviorRuntime.cpp` | The Four never die early | The kill hook treats an early death as the recall |
| An objective bar on the HUD for a meter or a must-live actor | **S to M** | HUD draw list (`devdocs/HUD_RENDERING.md`), one new `evt` call | The player sees the gate, the crystal, the boy, the Queen | `evt.StatusText` at every 10 points |
| Order "attack that actor" for MM6 monsters | **M** | `setMapActorTarget` in both world runtimes; `chooseTarget` in `GameplayActorAiSystem.cpp` | A kill team that truly hunts one man | `evt.TurnActor` on the target |
| Monsters damage a destructible | **M** | Both world runtimes (`devdocs/INDOOR_DESTRUCTIBLES.md`) | Enemies visibly hack at the gate or crystal | The meter; `evt.DestroyDestructible` at zero for the look |
| Two scenarios: runners and allies in turn-based mode | **S** | `tests/scenarios/` | Not checked | None |

Content, not engine work: 17 rows for the Four and Falagar, soldier and captain rows, a bell sound, the recall's
light, the victory and defeat movies.

## Open questions

1. **The meters** (100 points; 2 a hero every 5 seconds; 5 a sapper; 25 a death) are untested. BALANCE.md lists the
   length of each meeting among the things to measure in play.
2. **The run inside the Hive.** From `gate_hall` to `reactor` is about 20,000 units through eight doors (HUB.md).
   Whether one `run` order crosses that was not checked. If it does not, HUB.md adds markers on the way.
