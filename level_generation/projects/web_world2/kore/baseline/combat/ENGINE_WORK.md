# Kore combat: engine work

Baseline, lane C; second pass 2026-12-04. Sizes: S is data or a few lines, M a contained feature, L a system.
**Nothing in the combat design needs M or L engine work.** Five small items would make it better (E-2 was
withdrawn in the second pass). **Ruling K-20 put E-1 and E-3 in**: the fights are written on them, and what would
have stood in for them is kept in the last column as a note only. The rest are tests, each with a fallback, so
none blocks a slice. Below them: what was checked and needs no work, and what the Kore build tool needs. The last
section, "Rulings K-15 to K-30", is the current state of every item.

## New work

| Id | What | Size | Why | Fallback (for E-1 and E-3 a note only: both are in) |
| --- | --- | --- | --- | --- |
| E-1 | **A monster where a missile lands.** A modifier `missile_spawn: {attack1: <monster id>, max_alive: 4}`: when that row's missile strikes, an actor of that id is placed at the impact point | S | **In (K-20, slice 1).** The Sower's pod roots where it lands: both Sower families carry the modifier (`monsters.yml`). Both world runtimes already place an MM9 Lobber's pod through `ActorSpawnRequest` (devdocs/mm9_rework/MM9_MONSTER_AI_PLAN.md, "Turrets"); this is the same request from the projectile's impact. The Husbandman's Seed Pods do not use it: they are no attack of its row, and its script places them with `self:summonAt` where its lobs land | Note only: `sower.lua` would have summoned the pod beside the Sower with `self:summon` |
| E-2 | *Withdrawn (second pass).* A party slow | - | Lane W found that a script cannot slow the party and took Speed at the honey tap instead (its W-5, "only if lane C asks"). Lane C does not ask: the Mister's spray leaves `Weak` | - |
| E-3 | **`onChargeEnd(self, s, hit)`** for actor scripts: the end of a `charge` modifier's dash and whether it hit | S | **In (K-20).** The First Bull's pillars, Old Share's hulks and fuel cells: the script must know that a charge missed and where it stopped | Note only: the script would have watched `self:position()` every 0.1 s for a fast move that stops beside a pillar |
| E-4 | **A test, not code:** the `mm9_ai` flier loop on a non-MM9 row, on an outdoor map | S | Pruners, damselflies and gleaners use it ("clip and retreat"). The modifier is in the general catalogue (`MonsterModifiers.cpp` line 310) and the loop is in the shared AI, but only MM9's rows use it today and MM9's maps are indoor | The native melee flyer: it comes down and stays in melee. Less character, same fairness |
| E-5 | **A world's own projectile effect bindings.** Today object bindings are read only from `engine/effects/projectiles.yml`; Hesper's build appends its `objects` block there (devdocs/PROJECTILE_VFX_ALL_PROPOSAL.md section 12, "a packaged world would want a world-level binding file (not done)") | S | Two worlds appending to one engine file is fragile | Kore's build appends its block the same way, after Hesper's |
| E-6 | **A test, not code:** `evt.AttachActorItem` and `evt.DetachActorItem` on a body that is not MM9's | S | The Seven-Crowned's crests fall and regrow | The crests stay on; a blood effect at the head's socket and the Lantern's line carry it |

Not asked for, on purpose: experience for kills the party only watched; a killer's id in the kill hook; the
MonsterDamage hook outdoors (the one fight that needs a damage type, the Seven-Crowned, is indoors, where the hook
runs); a monster charge against another monster; per-head hit zones.

## Checked: exists, no work

| Need | Where it is |
| --- | --- |
| Two hostile sides and the party; a rule that ends with a QBit ("Gardeners ignore the party after the ending") | `relations.yml`, `game/tables/MonsterRelationAddOns.cpp`; `until_qbit` re-applied on map load |
| Changing sides in a fight (the Sun Rail's mirrors) | `evt.SetMonsterGroup`, `evt.SetMonsterRelation` (map-local, saved) |
| Loot, experience and the kill hook when a monster kills a monster | `OutdoorWorldRuntime.cpp` 19534-19584, 19804; `IndoorWorldRuntime.cpp` 16300-16345; hook context `byParty` |
| Items into a corpse | `evt.AddMonsterLoot` (Hesper's `hesper_common.lua` `pay`) |
| Charge, stomp and flare, rage, vanish, homing, burst, rooted, no flinch, boss rules, gaze | Modifiers `charge`, `detonate` (it tests sight), `frenzy`, `blink`, `true_aim`, `missile_blast`, `anchored`, `never_staggers`, `boss`, `spell_conditions` |
| Armoured front, leash, hold a spot, untouchable, speed, leave without dying, shield down and up | `self:setArmoredFront`, `setLeash`, `moveTo`, `setInvulnerable`, `setSpeed`, `leave`, `suspendShield`, `restoreShield` (`ActorBehaviorRuntime.cpp` 1400-1428) |
| A dome that stops missiles from outside | `self:addWard` (`GameplayProjectileService`, `fs_shield_dome`) |
| Heal a monster, read its health, move it, hide it, wake it, play a clip on it, message its script | `evt.SetMapActorHp`, `GetMapActorHp`, `SetMapActorPosition`, `SetMonsterBit`, `WakeActor`, `PlayActorClip`, `TriggerActor` (queues `onTrigger` for any scripted actor, `ActorBehaviorRuntime::trigger`) |
| Summons with a group, no loot, a patrol, an effect | `evt.SummonMonstersById` |
| Telegraphed script strikes that hurt party and monsters | `evt.FireMissile` with a world token, `evt.DamagePlayer`, `evt.SpawnWorldEffect`, `evt.CameraShake` (Hesper's meteors and lightning) |
| Shield links and wards that need a source | `shields.yml` `link`, `requires_link`, `shield_fraction` |
| A burst when a monster dies | Monster table Special `explode,<dice>,<type>` (`MonsterTable.cpp` line 1184) |
| Destructibles that run an event when broken | `devdocs/INDOOR_DESTRUCTIBLES.md` `destroyed_event`; `evt.IsDestructibleDestroyed`, `evt.DestroyDestructible` |
| Fleet Foot for a whole world | `fleetFoot: true` (`ContentManifest.cpp`, `GameSession.cpp`) |
| Bolster for a late party | `bolster_maps.txt` `LowerToEqual` |

## Data limits found (no work, but the build must respect them)

- **Shield rules can be declared by one world only.** Hesper's `shields.yml` has the `rules` block; a second world
  declaring it stops the load (`MonsterShields.cpp` line 123). Kore declares none and plays under Hesper's flat
  rules. Both worlds are always mounted (the flat base), so this holds.
- **Shield grade names are global.** A name declared twice stops the load. Hesper owns `Ward`, `Standard`, `Light`;
  Kore uses `KoreWard` and `KoreField`.
- **A monster id must be below 32,768** where shields are concerned (the same file). 12000-12999 is fine.
- **Monster spells.** Only the projectile, self-buff and self-action spells of `MonsterSpellSupport.cpp` are cast.
  `Paralyze` and `Fear` need a `spell_conditions` modifier. The Special column understands only `explode`:
  MM's `shot,x3` and `Summon,...` are not read, so volleys and summons are scripts.
- **Shields are not saved.** They start full on every load. No Kore phase stores progress in a shield.
- **A relation rule `to: any` includes the rule's own faction.** Kore names its target factions.
- **Outdoor destructibles run no event when they break, and Studio cannot place them** (lane W's finding,
  `world/CHANGES.md` 14). Ruling K-15 puts that work (lane W's W-9) before slice 2 for the 61 deck structures.
  The sensor posts, hung hives, hung seed pods and decanting banks stay monster rows for good (faction
  `fixtures` and `banks`, abilities.md section 7) and act through the kill hook, as Hesper's pods do. Indoors the
  same things are lane W's decoration destructibles with `on_destroyed`.
- **A hanging fixture** is a row with `fly: Y` and `anchored`: the modifier holds a body at its placed coordinates
  (devdocs/MONSTER_MODIFIERS.md). Hesper has no hanging actor yet, so the first one is worth a look in slice 1.
- **Kore's package needs the engine and MM6 to MM8 only** (ruling 7). Every body is a `kr_*.glb` of Kore's own;
  every `borrow` is an engine row; `mm9_ai` is engine code. `tools/derive.py` refuses a row without its own file.

## The Kore build tool (not engine work)

Kore's `build_world.py` is Hesper's with these additions, all small: `damage_x`; `hp` (a fixture's own hit points);
a row's `sets_qbit`; `faction` and a `relations` block
with faction-to-faction rules (Hesper's writes only rules toward the party); `seed` into the Lua data for the kill
hook; `behavior` and `tactics` into `behaviors.yml`; missile tokens and objects; the `mm9_ai` modifier passed
through; `body` into each creature's binding and scale; `cut_with` to leave a row's dungeon out. `tools/derive.py`
in this folder already applies the number rules and the checks (ids, blocks, borrows, spells, factions).

## Art and animation the design counts on

| Item | Size |
| --- | --- |
| Seventeen new models, twelve of them rigid (abilities.md section 2), five of those lane W's fixtures | the concept's production list, corrected |
| Two humanoid rigs with a polearm clip set (Arborist; Warden in four skins) from the animation library | M each |
| A 2.4 s attack clip with its impact at 2.0 s for the Heliostat (the tell) | S |
| `Sleep` and `Wake` for the Sire; `dock` for the Winter Warden; `Decant` for the bank | S each |
| The First Griffin's second wing pair (optional) | M |
| Five projectile effects, four strike effects, two bursts (abilities.md section 4) | S each, generated recipes |

## Revision 2 (2026-12-04): rulings K-11 to K-14

**Still nothing M or L of this lane's own.** The ambushes, the water rules and the breakables in fights are built
from things that exist; what they wait on is lane W's list (W-7, W-9, W-10) and two tests.

| Id | What | Size | Why | Without it |
| --- | --- | --- | --- | --- |
| E-7 | **A test, not code:** a swimmer row of a world that is not MM9 (`S` or `YS` in the Fly cell) in a Studio map's water volume. Two things to see: a koi stays in its pool, and the Seven-Crowned, with `S`, holds at the surface of its well with its necks out when its target stands on the shelf | S | Koi, the Thawed and the Seven-Crowned are swimmers since revision 2. The rule is the engine's (`MonsterStatsEntry::swims`; devdocs/INDOOR_OPEN_SKY.md "Swimming") and only MM9's rows use it today | Koi fly low on a leash (`koi.lua`), as they do outdoors; the hydra is a walker on the shelf and its well is scenery |
| E-8 | **A test, not code:** a fixture row that is an unseen box (no faces, a collision cylinder, a name and a health bar) can be targeted and broken by blows, missiles and spells | S | Lane W's deck structures have such rows as stand-ins until W-9 (eleven kinds since K-15) | The box gets a plain model of the thing (a slab of hedge, a plate) |
| E-3 | `onChargeEnd` (first pass) gains a second use: Old Share ending a charge on a fuel cell | S | The script breaks the cell (`evt.KillMapActor`) and stalls the Tiller | Position polling, as for the Bull's pillars |

Checked for revision 2, exists, no work:

| Need | Where it is |
| --- | --- |
| Monsters that start out of sight, cannot be hit and do nothing until shown | Studio `actors[].hidden: true` with a `group`; effect `show_actors` (openyamm-studio/README.md; Hesper D05's wiring shows group 55 from a plate). The engine's Invisible bit: `GameplayActorAiSystem.cpp` |
| A slab, wall or pane that breaks on an event or on the party's blows and runs an event | devdocs/INDOOR_DESTRUCTIBLES.md; Verhoffin Ruins breaks its ceiling slabs with `evt.DestroyDestructible` and shows groups 10 and 11 (`verhoffinruins.lua` line 297) |
| "Three free seconds" for a wall broken first | The destructible's `on_destroyed` calls an event: `show_actors`, then a 3 s `timer` whose `lua` effect is `evt.SetMonGroupBit(group, Hostile, 1)` |
| Occupants seen waiting behind bars | Since K-20: `dormant: true` (lane W's W-10) and `evt.WakeGroup`. Before it: placed not hostile and immobile, woken by a `lua` effect |
| Swimming, breath, no bows under water, missiles through the surface, walkers on the bed at half speed | devdocs/INDOOR_OPEN_SKY.md "Swimming"; `game/indoor/IndoorWater.h` |
| A swimmer whose water is drained dies | The valve's event: `evt.KillMapActor` for the living actors of that pool's group. A script's kill pays no XP (`killedByParty` stays false) and leaves the corpse |
| Monsters and missiles on an indoor map that is open to the sky | devdocs/INDOOR_OPEN_SKY.md; MM9's regions are such maps |

Depends on lane W's items: **W-7** (water tied to a mover) for the siphon's rising water and for cisterns that fall
rather than step; **W-9** (outdoor destructibles), after which this lane drops its stand-in rows for lane W's
structures (ruling K-15 since: 61 placements of eleven kinds; hives, pods, posts and banks stay rows); **W-10**
(a dormant key in Studio) for cells and sleepers; and the proof of the ceiling drop, now slice 0's P4 and P5,
which every `drop` here rests on. The section below has the state after the rulings.

## Rulings K-15 to K-30 (2026-12-04)

**Still nothing M or L of this lane's own, and nothing new.** The rulings turned two items into work that is in,
moved two tests into slice 0, and added three things that are data.

| Id | State now | Slice |
| --- | --- | --- |
| E-1 `missile_spawn` | **In** (K-20). Both Sower families use it; no `sower.lua` | 1 |
| E-3 `onChargeEnd` | **In** (K-20). The First Bull's pillars; Old Share's hulks and fuel cells | before slice 4 (the Byre and the Tiller Yard are Lastleaf) |
| E-4 the `mm9_ai` flier loop on a row that is not MM9's, outdoors | A test, as before | 1 |
| E-5 a world's own projectile bindings | As before: Kore's build appends after Hesper's | 1 |
| E-6 attach and detach on a body that is not MM9's | A test, as before | 3 (the Seven-Crowned) |
| E-7 a swimmer row of a world that is not MM9 | **Slice 0, proof P6** (lane W's `SLICE_0.md`), with the Koi Serpent as the stand-in, also in turn-based mode. If it fails: koi become shore ambushers in shallow water and D09's pools lose their swimmers | 0 |
| E-8 an unseen-box row | **Slice 0, proof P13**, with the Thin Hedge Panel. It serves slice 1 only: the rows retire with W-9 (K-15) | 0 |

New with the rulings, all data, no engine change:

| What | Where it is | Proved in |
| --- | --- | --- |
| A fixture row that no spell breaks: shield grade `KoreTag` (a pool of 1, `spell: 0.0`, back in 0.05 s) | `worlds/kore/shields.yml`; `resolveMonsterShieldHit` absorbs a hit whose rate is 0 whole (`game/tables/MonsterShields.cpp` line 366); ranges checked: pool 1 to 1,000,000, `regen_delay_seconds` 0 to 600, `regen_seconds` 0.05 to 600, `intensity` 0 to 8 | Slice 0, P12: an arrow breaks the Hung Hive, a Fire Bolt and an Armageddon do not. Asked of lane W as one more line of P12 |
| Rows left out of MAW's map completion, and a fixture's own hit points under MAW | `rulesets/maw/worlds/kore/balance.yml` `completion_exclude` and `bosses` (any row, above 0 and at most 20): `MawMapLevels::loadWorldBalance`, `countsForCompletion`, `bossHealthMultiplier` | Slice 5 |
| The drop's second form: the room's own hidden group moved under the slab in the breaking event | `evt.SetMapActorPosition`. A flyer may be placed in the air today; a walker needs lane W's W-12 (one flag on that call). Five of the eleven drops hold flyers only | Slice 0, P4 and P5 |
| `dormant` bodies in view behind bars | Lane W's W-10 (Studio writes the scene's `dormant`; `evt.WakeGroup`) | 1 |
| One helper for "is a party near": `Kore.partyNear(point, radius)` | Lua in `kore_common.lua` over `evt.GetPartyPosition`; the co-op fix CO-111 changes that one function | 1 |

Checked for the rulings, exists, no work:

| Need | Where it is |
| --- | --- |
| What Armageddon does to a monster | 50 + skill to every actor on the map, as a party attack of the Spell tier, no resistance roll: `OutdoorWorldRuntime::resolveArmageddonDetonation`, `armageddonMonsterDamage` (`game/gameplay/ArmageddonSpell.cpp`). No map restriction forbids one spell (`game/maps/MapRuntimeRestrictions.h`), so the guard is the row's shield |
| Turn-based time | A completed turn is 213 ticks, 1.66 s of the clock; timers follow the clock; floor triggers fire on the step; movers and physics run on frame time; breath runs down by the turn: `devdocs/TURN_BASED_COMBAT_AUDIT.md` TB-13 to TB-15, `TurnBasedCombatRuntime.cpp`, `IndoorPartyRuntime::advanceTurnBasedHazards` |
| Wind-ups in turn-based mode | `charge` and `detonate` wait for the actor's next grant (`devdocs/MONSTER_MODIFIERS.md`, "Behaviour") |
| MAW's formulas | `resolveMawMonsterLevels` (`MawMonsterLevels.cpp`), `resolveMonsterByRules` (`MawMonsterRules.cpp` lines 560 to 712), `rewardMapProgress` and `eventExperience` (`MawExperienceRules.cpp`), the health curve in `devdocs/maw/data/balance_golden.csv` |

One thing to watch, not yet a work item: **the Heliostat's beam in turn-based mode.** Its tell is a 2.4 s attack
clip with the hit at 2.0 s, and the turn engine resolves a monster's action within one second
(`ActorActionResolutionMaxTicks`, `TurnBasedCombatRuntime.cpp`). Slice 1 plays the Hatch Warden and the first
Heliostat in turn-based mode (K-24). If the clip is cut, the beam is restated as a `detonate` wind-up, which
lasts to the Heliostat's next turn: data, no engine change.

Depends on lane W's items, all ruled in: **W-7** (water tied to a mover, before slice 3), **W-9** (outdoor
destructibles and trigger volumes, before slice 2: the eleven stand-in kinds retire then), **W-10** (`dormant`,
slice 1), **W-12** (a walker placed in the air, only if the first form of the drop fails: six rooms).

