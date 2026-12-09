# Kore: what the monsters do, in engine terms

Baseline, lane C, 2026-12-04. Every ability and trick is mapped to something the engine does today (with the file
that shows it) or listed as new work with a size (S: data or a few lines; M: a contained feature; L: a system).
The numbers of each row are in [ROWS.md](ROWS.md); the bosses are in [bosses.md](bosses.md); the new work is
collected in [ENGINE_WORK.md](ENGINE_WORK.md).

Terms. **Modifier**: a rule from the engine's fixed catalogue, given to a monster row in a world's `modifiers.yml`
(`devdocs/MONSTER_MODIFIERS.md`). **Actor script**: a small Lua file run for one monster on top of the shared AI
(`devdocs/ACTOR_SCRIPTING_INVESTIGATION.md`, API at the top of `assets_dev/engine/behaviors/behavior.lua`).
**Map Lua**: the world's shared event script (Hesper's is `hesper_common.lua`); Kore's is called `kore_common.lua`
here. **Tactics**: scriptless AI settings in a world's `behaviors.yml`.

## 1. How a fight works on Kore (verified engine facts)

These decide what is fair for a party that cannot fly (K-7).

| Fact | Where it is in the code | What Kore does with it |
| --- | --- | --- |
| The party walks at 384 units a second and runs at 768. Fleet Foot multiplies the run by 1.25, 1.5 or 1.75 (and by 1.25 again while no hostile is near) | `OutdoorMovementDriver.h`; `fleetFootSpeedMultiplier` in `GameSession.cpp`; `fleetFoot` read in `ContentManifest.cpp`, MM9's `world.yml` sets it | `fleetFoot: true` in Kore's `world.yml`, as K-7 rules |
| A monster chases at twice its `Spd` column | `PursueMoveSpeedMultiplier`, `GameplayBolsterRuntime.cpp` | A running party escapes anything with speed 384 or less. Only four light families are faster (Pruner 420, Damselfly 440, Gleaner 420, Greenwolf 400); Fleet Foot at Expert outruns all four |
| A flyer with only melee attacks comes down to the party (party feet + 96). A flyer with a missile or spell hovers at the party's height + its radius + 512 outdoors | `OutdoorWorldRuntime.cpp` near line 11354 | **Rule F-1:** outdoors, only one flying row has a missile: the Mister, a weak support body meant to be shot down. Every other flyer is melee and comes into reach |
| The party's melee reaches 407 units plus the monster's radius, in three dimensions | `CharacterMeleeAttackDistance`, `GameplayActionController.cpp` | A hovering Mister (512 up) is out of sword reach and in bow, spell and blaster reach |
| Indoors every flyer aims for party feet + 192 | `IndoorWorldRuntime.cpp` lines 12414, 12704 | Indoor flyers are always in melee reach; bosses that fly (the Sunbird) are indoors |
| Monsters shoot from up to 5,120 units. Missiles fly 4,000 to 8,000 units a second and do not lead the target | `monsterRangedAttackReach`, `GameplayActorAiSystem.cpp`; `object_list.txt` speeds | **Rule F-2:** no outdoor row with a missile moves faster than 240, so the party can always close on it or leave. At range a sidestep beats a shot |
| A monster picks the nearest of: the party (if noticed) and any monster it is hostile to within that relation's range and in sight | `resolveOutdoorTargetFacts`, `OutdoorWorldRuntime.cpp` line 4174; the indoor twin | The two sides fight each other while the party is the farther target. Standing back works |
| A monster hit by a monster turns on it | `lastActorAttackerId`, `applyMonsterAttackToMapActor` | Fights between the sides hold once started |
| A monster's missiles and blasts spare its own faction and hit the other | `isProjectileSourceFriendlyToActor`, `buildProjectileAreaImpact` | A Sower's pod bursts on stock as on the party |
| Outdoors only monsters within 5,632 units of the party think, and at most 48 of them. Indoors within 10,240 if they have noticed the party or share its sector | `selectOutdoorActiveActors`, `MaxActiveActorUpdates`; `selectIndoorActiveActors` | The sides never fight out of the party's sight, so nothing important dies unseen. No set piece holds more than 36 bodies |
| Armageddon gives every actor on the map 50 + the caster's Dark skill, as a party attack of the Spell tier, with no resistance roll. A raised shield whose grade takes 0 from that tier absorbs it whole | `OutdoorWorldRuntime::resolveArmageddonDetonation`, `applyPartyAttackToMapActor`; `resolveMonsterShieldHit` in `game/tables/MonsterShields.cpp`; `engine/data_tables/spells.txt` row 98 | Section 7 (K-15): a resistance cannot guard a fixture row, a one-point shield can. No map or row flag forbids one spell (`game/maps/MapRuntimeRestrictions.h`) |
| In turn-based mode the clock stands still while the party acts and each completed turn passes 1.66 s; map timers follow the clock, floor triggers fire on the step, physics and movers run on frame time, breath runs down by the turn | `devdocs/TURN_BASED_COMBAT_AUDIT.md` (TB-13, TB-14, TB-15); `TurnBasedCombatRuntime.cpp` `CompletedTurnGameTimeTicks`; `IndoorPartyRuntime::advanceTurnBasedHazards` | Section 11 (K-24): three free seconds are two turns, breath is nine |
| MAW sizes every row from its level on the map: health from its family's B row, experience from its own level; a world's balance file may leave rows out of a map's clearing and multiply a row's health | `game/rules/maw/MawMonsterLevels.cpp`, `MawMonsterRules.cpp` `resolveMonsterByRules`, `MawExperienceRules.cpp` | TOTALS.md (K-29); `maw_balance.yml` `completion_exclude` and `bosses` (K-15) |
| A kill by a monster gives no experience. The corpse keeps its loot (rolled at death). The kill hook runs with `byParty = false` | `OutdoorWorldRuntime.cpp` 19534-19584 and 19804; `IndoorWorldRuntime.cpp` 16300-16345; `ExperienceRules.cpp` | Section 6 |

## 2. Bodies: which reuses are true reskins

Checked on 2026-12-04 against `assets_dev/worlds/*/models/actors.yml` (the descriptor exists under that name) and
the clip list inside each GLB. "Reskin" means new textures only. The concept's "21 reused bodies" holds for 16;
five need more, and two of the concept's "new" families turn out to be reuses.

**Every Kore body is a model file of Kore's own** (`kr_*.glb` in Kore's package; `monsters.yml` `body.file`). The
build copies mesh, rig and clips from the source named below (`assets_source/worlds/<world>/models/`) and paints
new textures. Nothing is referenced at run time, so Kore needs only the engine and MM6 to MM8 mounted (second
pass, ruling 7). Each row's `borrow` (movement, hostility type, sounds) names a row of the engine's merged MM6-MM8
monster table, which `tools/derive.py` checks. The section's last table lists the bodies whose source is MM9, Xeen
or Hesper and what was done about each.

| Kore creature | Body (file, descriptor today) | Clips in the file | Verdict |
| --- | --- | --- | --- |
| Pollinator | MM8 `mm8_m556.glb`, "Wasp Warrior A" | Fly, FlyFast, Attack, Fidget, Hit, Death | Reskin |
| Comb Queen | MM8 `mm8_m556.glb`, "Wasp Warrior C", at 2.4 (second pass: not the Xeen hornet) | Fly, FlyFast, Attack, Fidget, Hit, Death | Reskin plus rigid abdomen and crown (attach). She hovers |
| Orchid mantis, Pale Lady | Xeen `xeen_mantis.glb`, "Xeen Mantis A" | Standing, Walking, Running, Attack, Fidget, Hit, Death | Reskin |
| Blossom and russet treant | MM7 `mm7_m479.glb`, "Treant A" | **Standing, Attack, Hit, Death only** | Reskin, but it cannot walk: rooted on Kore (CHANGES C-7) |
| Unicorn | MM8 `mm8_m544.glb`, "Unicorn A" | Standing, Walking, Walk2, Running, Attack, Cast, Fidget, Hit, Death | Reskin |
| Griffin | MM7 `mm7_m258.glb`, "Griffin A" | **Fly, Attack, Hit, Death only**; three wing bones a side | Reskin plus rigid tail fan and crest. The First Griffin has two wings too (K-23: a holotype is the standard of its kind). A second pair is a change to `kr_griffin.glb` alone and may come in a later slice without touching a row, a map or a script |
| Damselfly | MM7 `mm7_m186.glb`, "Dragonfly A" | Fly, Attack, Cast, Hit, Death | Reskin |
| Islandback | MM8 `mm8_m580.glb`, "Dragon Turtle C" | **SwimIdle, Swim, Bite, Fidget, Hit, Death** | Reskin plus rigid meadow and canister. It only swims: it never leaves the Lilymere |
| Koi serpent, the Thawed | MM7 `mm7_m394.glb`, "Sea Monster A" | Standing, Walking, Attack, Hit, Death | Reskin |
| Plumed couatl | MM8 `mm8_m408.glb`, "Couatl (winged snake) A" | Standing, Walk, Run, Attack, Cast, Fidget, Hit, Death | Reskin |
| Seedlight | MM8 `mm8_m528.glb`, "Will ' O Wisp A" | Standing, Walking, Attack, Hit, Death | Reskin |
| Peacock hydra, Seven-Crowned | MM7 `mm7_m266.glb`, "Hydra C" | Standing, Walking, Running, Run2, Attack, Fidget, Hit, Death; **five heads** | Reskin plus rigid crests on the head bones (attach). Not seven heads (C-11) |
| Furrowback | MM8 `mm8_m516.glb`, "Thunder Lizard C" | full walk, run and sprint set | Reskin, scaled 2.2 |
| Greenwolf | MM8 `mm8_wolf.glb`, "Dire Wolf C" | full set | Reskin plus a rigid leaf mane (attach) |
| Basilisk | MM9 `mm9_basilisk.glb`, "MM9 Basilisk A" | full set and Aware, Taunt, Search | Reskin |
| Brass bull, First Bull | MM8 `mm8_m564.glb`, "Gorgon C" | full set and Sprint | Reskin |
| Mycoid, Old Mould | MM9 `mm9_jelly.glb`, "MM9 Jellyspore A" | Standing, Walking, Running, AttackMelee, AttackRanged, Fidget, Hit, Death | Reskin; Old Mould adds rigid shelf fungus |
| Cull | Concept: Xeen Swamp Thing. **That descriptor is bound to `xeen_m479.glb`, the Treant body again** | no walk clip | Replaced: MM6 `mm6_hyd.glb` ("BHydra A") and `mm6_wyrm.glb` ("DragonLand A"), both with Walk clips; reskins (C-5) |
| Gleaner, Shrike | MM9 `mm9_crow.glb`, "MM9 Bird A" | Standing, Walking, Running, AttackMelee, Perch, PerchFidget, Hit, Death | As it is, or a reskin |
| Rime Walker | MM8 `mm8_m596.glb`, "Crystal Walker A" | full set and Cast | Reskin |
| Yeti | MM9 `mm9_bigfoot.glb`, "MM9 Bigfoot C" | 19 clips, two attacks, Taunt, LyingDown | Reskin (MM9's C tier is already called Yeti) |
| Frost weaver | MM7 `mm7_m402.glb`, "Spider A" | full set | Reskin |
| Sunbird | MM8 `mm8_m572.glb`, "Phoenix C" | Standing, Walking, Running, Attack, Cast, Fidget, Hit, Death | Reskin |
| The Sire | MM8 `mm8_m492.glb`, "Dragon C" | Standing, Walking, Running, Attack, Cast, Fidget, Hit, Death; **no flight clip** | Reskin plus one clip pair, Sleep and Wake (S). It fights on the ground |
| **Snapdragon** (concept: new) | MM9 `mm9_lobber.glb`, "MM9 Lobber C": a rooted plant that lobs pods | Standing, AttackRanged, Cast, Fidget, Aware, Hit, Death | **Reskin.** One new family fewer (C-8) |
| Snap Pod | MM9 `mm9_lobberpod.glb`, "MM9 Lobber A" | walks, lunges, Land, Projectile | Reskin |
| **Bloomstag**, White Hart (concept: new, quadruped route) | New stag mesh on MM9 `mm9_goat.glb` ("MM9 268 Goat", 38 bones) | Standing, Walking, Running, AttackMelee, **RunAttack**, Fidget, Hit, Death | New mesh on an existing rig and clips (the MM9 rig-reuse route), not a new rig |
| Mister (concept: Hesper drone rig) | `hh_drone_corrupt.glb`, "HH Machine A", 18 bones | Standing, Walking, Running, Attack, Fidget, Hit, Death | New mesh on that rig: holds |
| Hatch Warden | `hh_lightning_turret.glb`, "HH Lightning Turret B", 7 bones | Standing, Attack, Charge, Hit, Death | New mesh on that rig: holds |
| Sower (concept: Hesper turret rig) | The turret rig is a root, a head, a barrel and a recoil bone: no legs | - | **Does not hold.** A rigid tripod with its own small rig (new, cheap) (C-9) |
| Arborist, the three season Wardens, the Lamplighter (concept: Hesper Custodian frame) | `hh_custodian_grafted.glb` has 12 bones: body, two shoulders, two elbows, two discs, a sensor. No legs, no hands | Standing, Walking, Attack, Shoot, SweepTelegraphed | **Does not hold.** The paintings show tall bipeds with polearms. Two new humanoid rigs on the rig-first route: one Arborist, one Warden with four skins (C-9) |
| Archivist, Miller | no existing rig fits a hanging seven-armed carriage or a two-millstone torso | - | New rigid models with their own rigs |

New models in all, sixteen: four rigid machines (Pruner, Tiller with Old Share, Heliostat, Sower), two humanoid
rigs (Arborist; Warden in four skins), three machines with rigs of their own (Archivist, Miller, the Husbandman)
and seven rigid prop-actors (decanting bank, Seed Pod, Mould Carpet, sensor post, hung hive, hung seed pod, and one
file of unseen boxes for lane W's ten deck breakables). Twenty-nine existing bodies or rigs are the sources of the rest.

### Bodies whose source is not the engine or MM6 to MM8

Ruling 7 of the second pass: Kore's package must not need MM9 or Xeen mounted. None of these is referenced; each
is rebuilt as Kore's own file. Where an MM6 to MM8 body served as well, the source was changed.

| Kore body | Source | What is done instead of referencing it |
| --- | --- | --- |
| Comb Queen | was Xeen `xeen_hornet.glb` | **Changed** to MM8's wasp at 2.4 (`kr_comb_queen.glb`). She hovers instead of walking |
| Orchid mantis, Pale Lady | Xeen `xeen_mantis.glb` | `kr_mantis.glb`: Kore's own copy of mesh, rig and seven clips, new skin. MM6 to MM8 have no mantis |
| Snapdragon | MM9 `mm9_lobber.glb` | `kr_snapdragon.glb`: Kore's own copy. The rooted lobbing plant exists nowhere else |
| Snap Pod | MM9 `mm9_lobberpod.glb` | `kr_snap_pod.glb`: Kore's own copy |
| Bloomstag, White Hart | MM9 `mm9_goat.glb` (rig and clips only) | `kr_bloomstag.glb`: a new stag mesh; the rig and clips are copied into Kore's file |
| Yeti | MM9 `mm9_bigfoot.glb` | `kr_yeti.glb`: Kore's own copy. Fallback inside MM6-MM8: MM8's troll body (`mm8_m476.glb`), less fitting |
| Basilisk | MM9 `mm9_basilisk.glb` | `kr_basilisk.glb`: Kore's own copy. Fallback: MM8's own basilisk rows wear the Thunder Lizard body, which Kore's Furrowback already uses |
| Mycoid, Old Mould | MM9 `mm9_jelly.glb` | `kr_mycoid.glb`: Kore's own copy. Fallback: MM7's ooze (`mm7_m298.glb`) |
| Gleaner, Shrike | MM9 `mm9_crow.glb` | `kr_crow.glb`: Kore's own copy. Fallback: MM7's harpy rows' body |
| Mister | Hesper `hh_drone_corrupt.glb` (rig and clips only) | `kr_mister.glb`: a new mesh; rig and clips copied in. Kore does not need Hesper's models either |
| Hatch Warden | Hesper `hh_lightning_turret.glb` (rig and clips only) | `kr_rail_turret.glb`: a new mesh; rig and clips copied in |

The `mm9_ai` modifier that Pruners, damselflies and gleaners use is engine code and a row of Kore's own
`modifiers.yml`; it needs no MM9 data. The effects named in this file (`openyamm:fx/...`) are the engine library's.

## 3. Abilities by family

"Exists" means the named feature is in the engine today and Kore only supplies data. "Lua" means a short script
over existing calls. E-n is an item of ENGINE_WORK.md. E-1 and E-3 are ruled in (K-20) and are the design here; what would have
stood in for them is a note in ENGINE_WORK.md only. The other items are tests, each with a fallback.

### Gardeners

| Family | Ability | How it is built | Status |
| --- | --- | --- | --- |
| Pruner | **Clip and retreat.** Flights of six make passes, back off upward and swoop again | The `mm9_ai` modifier with `archetype: flier` (strafing passes, back-off, swoop: `AI_Mm9FlyMove` in `GameplayActorAiSystem.cpp`; the modifier is in the general catalogue, `MonsterModifiers.cpp` line 310). Fallback: the native melee flyer | Exists; first use outside MM9 and on an outdoor map, so E-4 (a test) |
| Pruner | Light bodies | `hp_x: 0.6`, `damage_x: 0.7`: one area spell clears a flight | Data |
| Arborist | **Saw disc that bends round cover.** A quarter to a third of its attacks throw a spinning blade | Attack 2 with the world missile `KRSawDisc`; the `true_aim` modifier at 90 degrees a second for 1.5 s, so it curves round a pillar and then flies straight | Exists |
| Arborist B, C | Does not flinch | `never_staggers` | Exists |
| Arborist C | Blade volley | Spell `Blades` (a supported monster projectile spell, `MonsterSpellSupport.cpp`) | Exists |
| Sower | **Lobbed pods that root and bite.** The pod bursts (192 to 256) and leaves a Snap Pod | `missile_blast` for the burst. The pod roots where it lands: the `missile_spawn` modifier (E-1, in by K-20 for slice 1), at most four alive a Sower | Burst exists; E-1 is in |
| Sower | Keeps its distance | `kites_party` 1,024 to 3,072 | Exists |
| Snap Pod | Rooted biter, at most four per Sower, gone after 45 s | Row with `move: Stationary`, `anchored`, no XP; `snap_pod.lua` ends it with `self:leave()` on a timer; the Sower's script counts its pods with `self:targets(radius)` | Lua |
| Mister | **Mends machines.** Every 5 s the most damaged Gardener within 1,024 gains 6 % of its health along a cyan beam. With none wounded within 1,024 it flies to the nearest wounded Gardener within its missile reach (5,120), to 512 short of it, and mends on arrival (it keeps its range from the party while the melee Gardeners close, so in a fight they draw apart). One mend a Mister in 5 s | `mister.lua` `onThink` calls `self:runEvent`; the map Lua does it with `evt.GetMapActorHp`, `evt.SetMapActorHp` and `evt.Beam`, exactly as `Hesper.forgeHeal` (hesper_crown.lua line 866), and sends the Mister with `evt.MoveActorTo` (which overrides its target) and the arrival event `mister_arrived`. One pass per 5 s for all Misters | Lua |
| Mister | **Soaks the party.** Its spray weakens | The row's `Bonus` is `Weak`. The concept's slow is dropped: the engine cannot slow the party from a script (lane W's W-5), and lane C does not ask for it | Exists |
| Mister | The thing to shoot down | A ranged flyer, so it hovers 512 up outdoors (rule F-1); 60 % health | Exists |
| Tiller | **Straight charge.** A 1.2 s wind-up, then 3,584 units in a line with a knock-back of 512; a miss ends in a 2.5 s stumble | `charge` modifier | Exists |
| Tiller | **Prow.** Hits from the front 70 degrees do 30 % | `tiller.lua`: `self:setArmoredFront(70, 0.3)` (applied in both world runtimes) | Exists (Lua, one line) |
| Tiller | Turns slowly | Tactics `traverse_degrees_per_second: 45` | Exists |
| Tiller | Columns on straight lines | Scene `patrol` waypoints | Exists |
| Tiller | A sensor post stops its lane | Lane W's six lanes have one post each. A post is a fixture row (`Sensor Post`, 200 health; an outdoor destructible runs no event). Its death in the kill hook sets the lane's QBit (121411 to 121416) and the lane's two Tillers go not hostile and immobile for good (`evt.SetMonGroupBit`, `evt.SetActorImmobile`) | Lua |
| Heliostat | **Beam after a two-second tell** | Attack 1 with the world missile `KRSunbeam`; the tell is the attack clip (2.4 s, impact at 2.0 s) with the hub glowing from its start (`actors.yml` `events.attack_ranged.glow`, as every 3D caster) | Exists (clip and data) |
| Heliostat | **Mirror dome.** For 8 s in 13 a dome of 320 units stops missiles and spell projectiles from outside; step inside or wait for it to open | `heliostat.lua`: `self:addWard{radius = 320, seconds = 8}` on a 13 s timer (projectile wards, `GameplayProjectileService`) | Exists |
| Heliostat | Calls the Regard | While one stands within 4,096 units the Regard's circles come 50 % more often (two or more: twice as often). Lane W owns the Regard; this is the hook lane C asks for | Lua, with lane W |

### Stock

| Family | Ability | How it is built | Status |
| --- | --- | --- | --- |
| Frost weaver C | **Web shot.** Paralysis for two game minutes, half the time | Spell `Paralyze` with the `spell_conditions` modifier (`paralyzed`, minutes 2) | Exists |
| Rime Walker | **Stands up out of the ice** | Placed with the Invisible bit (a hidden actor cannot be fought, `isActorUnavailableForCombat`); a 1 s map timer reveals a group when the party is within its `reveal` distance (`evt.SetMonGroupBit`, `evt.SpawnWorldEffect` for the ice burst), as Hesper hides and shows groups | Lua |
| Rime Walker | Cold bolt | Attack 2 with the engine's `Cold` missile (object 3030) | Exists |
| Yeti | Thrown rock; rage below a third of its health | Attack 2 with `Rock`; `frenzy` | Exists |
| Bloomstag, Unicorn | **Charge** | `charge` modifier (the goat rig's RunAttack clip as `charge_strike`) | Exists |
| Bloomstag C | Feeds the White Hart's shield | Shield `link` in `shields.yml` | Exists |
| Unicorn | **Cures its herd.** Every 8 s the most hurt grazer within 1,024 gains 6 % | `unicorn.lua`, the Mister's mechanism with a white beam and the Cast clip (`self:perform`) | Lua |
| Unicorn B, C | Heals itself | Spell `Heal` (a supported self-action) | Exists |
| Snapdragon | Rooted spitter that scans | `move: Stationary`, `anchored`, tactics `traverse` and `scan`; `KRSpit` with `missile_blast` 160 | Exists |
| Pollinator | Swarm, poison | Data (`Bonus` Poison) | Exists |
| Pollinator | **Smoke calms them** | Lane W's three smokers on the Apiary's dance floor: lighting one sets the room's pollinator group not hostile for 30 s (`evt.SetMonGroupBit`) and back on a timer; a smoker works again after 120 s. Calmed pollinators do not defend themselves, and the Gardeners go on killing them | Lua |
| Orchid mantis | **Ambush.** Unseen among flowers until the party is close | The Invisible bit and a reveal distance, as the Rime Walker; a petal burst on reveal | Lua |
| Orchid mantis | Vanishes when hit | `blink` with `on_hit_chance: 0.15` | Exists |
| Treant | Rooted; slam and thrown root shards | `Stationary`, `anchored`; attack 2 `Earth` with `missile_blast` | Exists |
| Griffin | **Dive** | `charge` (a flyer keeps its height over the floor in the dash) | Exists |
| Damselfly | Fast passes | `mm9_ai` flier loop, as the Pruner | Exists (E-4) |
| Koi serpent | **Keeps to its water** and spits at the shore | Revision 2: a swimmer. `YS` in the row's Fly cell: on a map with water volumes a monster that starts inside one swims in it and never leaves it (devdocs/INDOOR_OPEN_SKY.md, "Swimming"). Outdoors, where water has no volumes, it flies low and `koi.lua` leashes it (`self:setLeash`). Attack 2 `Water` with `missile_blast`. Speed 180: section 9 | Exists; first swimmer outside MM9 (E-7, a test) |
| Couatl | Walks, keeps its distance, casts lightning | Row `Fly: N` as MM8's; `kites_party`; `Lightning Bolt`, `Sparks` | Exists |
| Seedlight | **Drains spell points** | `Bonus` DrainSP; `Mind Blast` | Exists |
| Peacock hydra, Cull | **Regrows.** 2 % of its health every 4 s while it has not been hit for 6 s | `regrow.lua`: `onDamaged` stamps the time, `onThink` calls `self:runEvent`; the map Lua heals | Lua |
| Furrowback | **Trample and stomp** | `charge`; `detonate` (a 2 s tell, then a blast of 512 to step out of) | Exists |
| Greenwolf | Outruns a party without Fleet Foot | `Spd` 400 | Data |
| Greenwolf C | Howl: haste every 25 s | `frenzy` with `every_seconds` | Exists |
| Basilisk | **Stone gaze** | Spell `Paralyze` carrying `stoned` (B, C) or `paralyzed` (A) by `spell_conditions`, with the member's save | Exists |
| Brass bull | Charge; plated front | `charge`; `bull.lua`: `self:setArmoredFront(90, 0.4)` | Exists |
| Mycoid | **Bursts when it dies** and leaves a cloud | The monster table's Special `explode,<dice>,body` (parsed in `MonsterTable.cpp` line 1184); `mycoid.lua` `onDeath` plays `openyamm:fx/impact/toxic_cloud` (Hesper's `bile_bloat.lua`) | Exists |
| Gleaner | **Mobs seed carriers** | The relation rule `after_qbit: 121062`. A 5 s map timer on Lastleaf sets that QBit while the party carries a stat seed (`evt.CountItems` over the seven) **and** one of Lastleaf's seven Cradles is still empty; otherwise it clears it. Plant the deck full and the crows lose interest for good, though the party still carries spare seeds. In the Granary, the Byre and the Combine they are hostile always | Lua |
| Decanting bank | **Decants young** | `bank.lua` asks every 40 s while the party is within 2,500; the map Lua summons two young (`evt.SummonMonstersById` with `loot = false`) if fewer than six of that bank's young live and its lifetime count (a saved global, `evt.SetGlobalVar`) is under twelve | Lua |
| Decanting bank | Shut for good | Its death sets its own QBit (121151 to 121172, one row per bank, as Hesper's pods); a shut bank is retired on every map load (Hesper's `keepDead`). A single bank gives no seed: the deck's Directive does (lane S) | Lua |

## 4. New projectiles and effects

Each is a world missile token (`worlds/kore/monster_projectiles.yml`), an object copied from an engine object
(`object_descriptors`), and a binding by object name for its effects, as Hesper's cannon orb. Effects are authored
recipes in the effect library (`tools/fx/generate_projectile_effects.py` `world_effects`). Object ids 24001+ are
proposed. See E-6 for where a second world's bindings live.

| Token | Used by | Flies as | Impact | Light | Sound | Damage, shield tier |
| --- | --- | --- | --- | --- | --- | --- |
| `KRSawDisc` | Arborist, Husbandman | A verdigris saw blade, 48 across, a 3D model spinning at 4 turns a second on its edge, a thin pale trail. Speed 3,500. Curves (`true_aim`) | Sparks and two bouncing teeth; a short metal ring | none in flight; pale flash 200 | a rising whirr in flight (new), `swing with blunt weapon` family on impact | Physical; tier `physical` |
| `KRSeedPod` | Sower, Husbandman | A brown-gold pod the size of a melon, tumbling on an arc (gravity on, like the engine's `Rock` 560). Speed 2,400 | A burst of husk and seed in a ring (radius by `missile_blast`); a green shoot effect where a Snap Pod roots | none | a hollow thump on launch, a dry crack on impact (new) | Earth; tier `spell` |
| `KRSpit` | Snapdragon, Old Mould | A yellow-green glob with a short drip trail, straight. Speed 3,000 | A splash and a low cloud that hangs 3 s (visual only; the damage is the burst) | green 160 in flight | a wet snap on launch (new); the engine's acid impact | Body; tier `spell` |
| `KRSunbeam` | Heliostat, Lamplighter | A white-gold lance: a fast object (8,000, the speed of `Elec` 2060) drawn as a 600-long streak with a soft glow, so it reads as a beam | A scorch flash and a ring of heat shimmer | warm white 400 in flight, 700 at impact | a two-second rising whine in the attack clip (the tell), a crack on release (new) | Light; tier `spell` |
| `KRHoney` | Comb Queen | An amber glob on an arc, slow (2,000), stringing | A honey splat that stays on the floor 6 s as a decal; burst 256 | amber 200 | a thick glug (new) | Body; tier `spell` |

Script strikes fire tokens with `evt.FireMissile(token, from, to, damage, type, radius, seconds, strikesParty)`
(`EventRuntime.cpp`; Hesper's meteors and lightning use it):

| Token | Used by | Looks like | Numbers |
| --- | --- | --- | --- |
| `KRRebirth` | Sunbird's rebirth | A column of white fire from the ash, then a ring rolling outward | 1.5 x her hit, Fire, radius 768, 3 s tell |
| `KRIcicle` | lane W's icicles (the Thawed's pocket, D01, D03: all indoor destructibles since revision 2) | An icicle the height of a man falls point first; shards skitter | Lane W's 40 to 80 Physical within 192 to anything under it. On the Thawed also a tenth of its health and 4 s stunned; on a Hatch Warden turret its shield is out for 6 s |
| `KRRoofFall` | the First Bull's pillars | A slab of ceramic and brass drops with a dust ring | 8 % of the bull's health; 200 to 300 to a party within 300 |
| `KRHiveFall` | lane W's hung hives | The comb drops and splits; bees boil out | Lane W's 20 to 40 Physical within 256, and four Pollinators (row A) that attack whatever is nearest |

Effects without a projectile: the cyan **mend beam** (Mister) and white **cure beam** (Unicorn) are
`openyamm:fx/arc_beam` recoloured; the **ice burst** (Rime Walker) and **petal burst** (mantis, Pale Lady) are new
one-shot recipes for `evt.SpawnWorldEffect`; the **mirror dome** and **petal vortex** are the ward dome
(`fs_shield_dome`) with `visual = {color = ...}`; shields use the grades `KoreWard` (signal cyan) and `KoreField`.

## 5. Scripts

All under `worlds/kore/behaviors/`, listed in `behaviors.yml`. The family scripts are a few lines each, like Hesper's.

| Script | Rows | What it does |
| --- | --- | --- |
| (no `sower.lua`) | Sowers | Gone with E-1 (K-20): the `missile_spawn` modifier roots the pods and holds the cap of four; `kites_party` keeps the Sower at its range |
| `snap_pod.lua` | Snap Pods | `leave()` after 45 s |
| `mister.lua`, `unicorn.lua`, `regrow.lua` | Misters, Unicorns, Hydras and Culls | Ask the map Lua for a heal pass |
| `tiller.lua`, `bull.lua` | Tillers, bulls | Set the armoured front on start and on load |
| `heliostat.lua` | Heliostats | The 8 s in 13 mirror dome |
| `koi.lua` | Koi serpents | The leash to its pool |
| `mycoid.lua` | Mycoids | The death cloud |
| `bank.lua` | Decanting banks | Asks for a decant every 40 s while the party is near |
| `seed_pod.lua` | the Husbandman's pods | Hatches after 6 s unless broken |
| one per boss | bosses.md | Phases |

Map Lua (`kore_common.lua`): the kill hook (Directives, relics into the corpse, banks, seeds), the heal passes,
the bank decant, the hide and reveal timer, sweeps, the seed QBit, sensor posts, the Regard hook.

**One helper asks where a party is (K-30): `Kore.partyNear(point, radius)`.** It is true, with that party's place,
when any player's party stands within `radius` of `point`. Today it wraps `evt.GetPartyPosition()` (the host's
party); the co-op fix (CO-111, the per-party test) changes this one function. No deck script of this lane reads
the party's place itself. Its callers, listed with their groups in TOTALS.md: the sweep clock (2), the first
sweep (1), the bank decant (22), reveal by distance (2), the eight deck ambushes, the two sleeping hunts' wake,
and the Regard hook (3 Heliostat groups). One deck clock of one second drives them all. One rule asks what a
party carries, not where it is (the gleaners' seed test, `evt.CountItems`): it reads the host's party until
CO-111 and is on the co-op list, not behind this helper.

## 6. Three sides: who gets what

Settled here because the deciders flagged it. All of it follows from engine behaviour that exists.

| When this happens | Experience | Loot | Directive | Other |
| --- | --- | --- | --- | --- |
| The party kills anything | The row's XP, as always | Its corpse | Counts | A field seed may drop (party kills only; section 8) |
| A Gardener kills stock, or stock a Gardener | None (the engine's rule) | The corpse and its loot stay for the party to take | Counts where a Directive counts deaths | No seed, no credit to evolving implants (the engine counts party kills only) |
| The other side, the Regard or a hazard kills a **boss or marked hunt** | None for the kill | Its relic, graft and type seed go into its corpse through the kill hook (`evt.AddMonsterLoot`, with `evt.GiveItem` if there is no corpse), whoever struck last | **Completes, and pays its reward** (the Directive's XP is not kill XP) | The Lantern says the line for it ("Something else finished that. It is yours all the same.") |
| The other side shuts a decanting bank | - | - | - | Cannot happen: Gardeners are friendly to banks |
| The party stands back and lets a sweep clear a herd | None | The herd's corpses | - | The price of the tactic is the XP; the gain is safety and time |

Why not pay XP for watched kills: the engine does not, MM6-MM8 never did, and it would make standing still the best
way to play. Why the Directive still completes: a Directive is "this thing is ended", and a player who lured a
Tiller column onto Old Share has earned the line.

Protections so that it stays rare for bosses: dungeon bosses have no opposing side in their arenas except where
bosses.md says so; no sweep stops within four cells of a marked hunt's lair; the Regard works only on the Gold
Fields, where no marked hunt lives; and out of the party's sight nobody thinks at all (section 1).

**Budgets** (the decider flag about endless decanting): a bank releases at most twelve young in a whole campaign,
kept in a saved global so that a map refill does not reset it; young give a quarter of the XP, no loot and no seed.
A deck's sweeps are twelve in all (six on the Rind) and end with its Almanac. Field seeds are two of each kind and
no more (section 8). Buffs from taps and wells do not stack: lane W's taps carry a per-member day mark.

## 7. Fixtures and hazards: lane W's things, lane C's rules

**Ruling K-15.** Lane W's deck breakables are of two kinds (`world/breakables.yml`, `built`). **Structures** (eleven
kinds, 61 placed: hedge panels, panes, piers, walls, plates, logs, fuel cells) become outdoor destructibles with
lane W's W-9, before slice 2. **Rows** stay monster rows for good: sensor posts, hung hives, hung seed pods and the
decanting banks (44 placed). On the Rind and in the dungeons everything that breaks is an indoor destructible and
has no row.

- **A row that stays** (faction `fixtures`, `stays: true`): no attack, no XP, no loot, no seed. Monsters never
  target it and a monster's burst spares it (it is friendly to every side); only the party breaks it. The kill
  hook does the rest. It carries lane W's fault tag (K-25): hung 64 under a hive or a pod, tied to a post or a bank.
- **Guard against spells that strike a whole map.** Armageddon gives every actor on the map 50 + skill with no
  resistance roll (section 1), so a resistance cannot keep it off a hive of 60 hit points, and one cast would drop
  eight hives, eight pods and park every Tiller lane. The row data that does it is a shield: grade `KoreTag`, a
  pool of one point that returns in 0.05 s and takes nothing from the Spell tier. A blow, an arrow or a blaster
  bolt breaks the point and passes on all but one of its damage. **The price: no spell breaks a hung hive, a seed
  pod or a sensor post.** Indoors lane W's hives are destructibles and a spell's missile does break them. The
  banks carry no such shield: a party of mages must be able to shut one, and 2,100 or 4,600 hit points are 20 or
  42 casts of Armageddon at a Dark skill of 60.
- **MAW.** MAW sizes every row as a monster of its level, so a hive would have about 700 hit points there. Each
  row that stays has a multiplier in `maw_balance.yml` (`bosses`) that keeps its own hit points as a share of a
  plain monster of its level, and all of them are in `completion_exclude`: a deck counts as cleared without its
  hives, pods, posts and banks.
- **A stand-in** (the `breakables` family, `retires_with: W-9`) is an unseen box that takes the blows aimed at a
  structure until W-9 lands. Eleven kinds; slice 0's proof P13 and slice 1 use them; no deck is released with one.
  They carry no shield: a destructible breaks under a spell's missile and its stand-in should.

Counts and hit points are lane W's; TOTALS.md has the table with each row's tag, guard and MAW numbers.

| Row | Count (lane W) | Health | Body | When it breaks |
| --- | --- | --- | --- | --- |
| Sensor Post 1 to 6 | 6, one to a Tiller lane | 200 | 50 x 360, on the ground | Sets its lane's QBit (121411 to 121416): the lane's two Tillers park for good |
| Hung Hive | 8 in the Blossom Orchards (4 more in D05 are lane W's destructibles) | 60 | 70 x 160, hangs | 20 to 40 Physical within 256 under it and four Pollinators that attack whatever is nearest: stock, so they go for a Gardener as soon as for the party |
| Hung Seed Pod | 8 over the Russetwood's rides | 60 | 60 x 140, hangs | A Sower's pod burst (192) under it and one Snap Pod rooted there for 45 s. A Snap Pod is a Gardener's thing: it bites the wolves under it and the party alike |
| Decanting Bank 1 to 22 | 10 on Firstleaf, 12 on Lastleaf | 2,100 and 4,600 | 152 x 260, on the ground | Sets its QBit (121151 to 121172); section 3 |
| *Stand-ins, retiring with W-9:* Thin Hedge Panel, Glasshouse Pane, Cracked Pier, Ice Block, Wax Cap (Firstleaf); Cracked Silo Wall, Brass Fence Panel, Crust Plate, Hollow Log, Fuel Cell, Side Hatch (Lastleaf) | 12, 18, 1, 1, 6; 2, 8, 6, 2, 4, 1 (lane W's 61 structures) | 120, 30, 400, 150, 80; 400, 200, 100, 300, 150, 300 | an unseen box the size of the thing | What lane W's `breakables.md` says for each: a gap, a way into a glasshouse, a ramp, a freed canister, loot or two larvae, a way in, a pit, a ride opened, a blast, a tool bay |

Hanging rows are `fly: Y` with `anchored`: a flyer holds the height it is placed at, so they are out of sword reach
on purpose and in bow and blaster reach (not a spell's: the KoreTag shield). A refill brings hives, pods and the
deck structures back; posts and banks stay gone (their QBits).

**The monsters' share of lane W's hazards** (ruling 6: lane W owns where and when, lane C what they do to monsters).
Each is an event missile at the same roll the party takes, so resistances apply. A hazard's kill pays no XP (it is
not the party's blow) and leaves the corpse's loot.

| Hazard (lane W) | The party takes | Monsters take | Who shrugs it off |
| --- | --- | --- | --- |
| The Regard (Gold Fields, the Fallow) | 120 to 240 Light, half beyond 256 | The same roll, to every monster in the circle | Heliostats (immune to Light); Gardeners resist Light most. It never strikes within four cells of a marked hunt's lair, and neither lives on those fields |
| Flour dust (D08) | 80 to 160 Fire, once | **Four times the roll** (320 to 640 Fire): the loft holds sixteen light bodies of 650 to 890 health, and the blast should clear most of them | Nothing in the loft is immune |
| Spore sacs (D10) | 30 to 60 Body within 384, Poisoned | The same roll | Mycoids, Culls and Old Mould (immune to Body) and every Gardener (immune to Body). In the Rot a sac is a hazard for the party, not a weapon |
| The lamp's flare (D13) | 40 Light a second outside a shutter's shadow | Nothing | It is the Gardeners' own lamp |
| The mill sweep (D08), the drum and belts (D12) | lane W's numbers | Nothing: the Miller and the Warden's Tillers are part of the machine | - |
| Leaks (the Rind) | 20 to 40 Water and a throw | Nothing (stock gathers at the warmth) | - |
| Coolant, the Cold room (D03) | 12 to 15 Water every 2 s | Nothing: a hazard for the party only | - |

When the Lamplighter dies the kill hook sets QBit 121061. Lane W's Regard loop and D13's flare loop read it and
stop; the Heliostats' hook to the Regard (section 3) ends with it.

**Open-sky dungeons and outdoor spell rules** (lane W's question): none. The Fin crown, the Tree's crown and the
Sun Rail are single rooms of dungeons that are mostly closed, and `openAirMaps` is a setting of the whole map: it
would take Inferno and Prismatic Light away in every closed room to give Meteor Shower in one. No Kore monster
casts a spell that needs the outdoor rule.

## 8. Seeds

Lane S fixes the totals (`systems/cradles.md` section 2.1): 28 stat seeds, four of each of seven kinds, of which
two a kind are fixed (canisters and Directives) and two a kind come from the field. Lane C's share is the field.

| Kind | Families that carry it | First met |
| --- | --- | --- |
| Aim-grain (Accuracy) | Frost weavers; snapdragons, mantises; gleaners | the Rind |
| Stonefruit pit (Endurance) | Rime Walkers; hydras, basilisks, Culls | the Rind |
| Ironwood nut (Might) | Yetis; treants; furrowbacks, bulls | the Rind |
| Quickpod (Speed) | Bloomstags; greenwolves | Firstleaf |
| Clover seed (Luck) | Pollinators (moved from Quickpod at lane S's request); mycoids | Firstleaf |
| Pearl seed (Personality) | Unicorns, koi serpents, damselflies | Firstleaf |
| Skyseed (Intellect) | Griffins, couatls, seedlights | Firstleaf |

- **The first** party kill of any family that carries a kind drops that kind's first field seed, for certain.
- **The second** drops by chance on later such kills (2 % for an A row, 3 % for B, 5 % for C) and for certain on the
  25th such kill after the first. Every kind has at least 34 such bodies on the outdoor maps alone, so a party that
  has cleared both decks once holds all fourteen.
- **Then none.** Two saved globals a kind (`kr_seed_field_<kind>`, `kr_seed_kills_<kind>`); a refill gives no third.
- Bosses, banks, young, summons and fixtures drop no stat seed. Gardeners carry none.
- The Drift's fourteen canisters (lane W): six hold stock, eight hold loot. Counting the loot canisters 1 to 8 from
  the Drift's west edge, lane S's four fixed seeds are in 2 (Skyseed), 4 (Pearl seed), 6 (Clover seed) and 8
  (Aim-grain): every second one, so half the Drift still finds two. Two loot canisters are cased in ice (lane W,
  150 hit points): 6 and 7. Exactly one of the pair holds a seed (lane S), the Clover seed in 6; 7 holds loot only.
  The six that steam hold stock and nothing else. `placement.yml` carries the table and the tool checks it.

## 9. Water: rules for a swimming party (revision 2, K-13)

The party swims and dives in three places (lane W): the Thawed's pool on the Rind, the Lily tank in the Glasshouse,
and the Sunken Terraces, which is a diving dungeon. Outdoor water cannot be dived in (an outdoor scene takes no
water volumes), so the Sluice, the Lilymere and the paddies are waded as before.

**The engine's rules** (`devdocs/INDOOR_OPEN_SKY.md`, "Swimming"; `game/indoor/IndoorWater.h`):

| Rule | What it is |
| --- | --- |
| Speed | 384 a second in any direction, the speed of a walk; a still party sinks at 102 |
| Breath | 15 s with the eye under water, whole again at once in air; then a sixth of each member's maximum health every 2 s |
| The party's attacks | With the eye out: everything. With the eye under: blows and spells; bows, crossbows and thrown weapons do not fire |
| Missiles | They pass the surface both ways: the shore can shoot into the water and the water out |
| Swimmers | A row with `S` in its Fly cell that starts in a water volume swims in it and never leaves it |
| Walkers in water | Half speed, sinking, walking the bed |
| Falling in | No harm |

**Lane C's rules on top of them:**

1. **Nothing in the water is faster than a swimmer.** Koi serpents, the Thawed and the Seven-Crowned have speed 180
   and chase at 360 against the party's 384. A party that turns for the shore gets there.
2. **Three kinds of body.** *Swimmers* (koi, the Thawed, the Seven-Crowned) are bound to their pool: out of the water
   the party is out of their bite, though not of their spit. *Walkers* (hydras, basilisks, everything else) cross a
   bed at half speed: deep water is a refuge from them and a place to shoot them from above. *Flyers* ignore it.
3. **The first swim is quiet.** Nothing is in the First cistern while the party crosses it. No shooter is placed
   with sight of water the main way must cross.
4. **Breath is never spent on the main way but once.** Lane W keeps every stretch under water to 5 s of the 15;
   the one dive the main way needs is the third valve's wheel (4 s). Its three koi can be killed from the ramp
   first, with bows and spells, before anyone goes under.
5. **Nothing holds the party under.** No monster grabs, no current pulls from air, and the one rising water leaves
   576 of air and both doors.
6. **A swimmer whose water is gone dies where it lies.** The valve's event kills the living swimmers of that
   volume (`evt.KillMapActor`): no XP, as for any hazard's kill, and the loot stays. So a valve is a weapon: the
   party may fight the koi for their XP or drain them for nothing. This holds for the Third cistern, the Root
   siphon and the Drowned seedbank (which drains with the Second cistern).
7. **Under water the party fights with blows and spells**, so no swimmer is immune to both: koi resist nothing
   but water.
8. **In turn-based mode breath is nine turns** (K-24): the clock moves 1.66 s a completed turn and a turn's swim is
   about 390 units, so a breath carries 3,500 units against 5,760 in real time. Every dive lane W built fits: the
   Lily tank's chest 3 turns, the third valve 4, the Thawed's sunk canister 5, the Drowned seedbank 6. After the
   ninth turn a sixth of each member's health goes about once a turn. A fight under water spends one turn of
   breath a turn, so the party surfaces by the seventh. Slice 0's proof P6 plays it; the breath meter should show
   ninths (lane S).

| Water | Who is in it | Who is on its bed | What the party does |
| --- | --- | --- | --- |
| The Thawed's pool (Rind; 2,560 across, 768 deep) | The Thawed | - | Fights from the floes and the shore; dives for the sunk canister afterwards: the first dive lesson |
| The Lily tank (D04; 1,536 across, 512 deep) | One Brocade Serpent; four damselflies over it | A chest | A 3 s dive, optional |
| The Sluice stair's two pools (D09) | A Paddy Serpent each, leashed | - | Walks past them, or not |
| First cistern (D09; 448 deep) | Nobody | A chest; four basilisks behind two grates (ambush D09-1) | Swims across on the surface: 11 s, no breath |
| Second cistern (640 deep) | Nobody | Two Peacock Hydras, seen from above (D09-3) | Shoots them from the surface, dives past them to the culvert, or drains it and fights them dry |
| Drowned seedbank (640 deep, 128 of air) | A Cistern Dragon | A chest | A 5 s dive through the culvert; or drain the Second cistern first and walk in |
| Third cistern (640 deep) | Two Lotus Serpents and a Cistern Dragon | The third valve's wheel | Clears them from the ramp, then a 4 s dive |
| Root siphon when flooded (448 deep) | Three Paddy Serpents (D09-2) | - | Fights or reaches the drain wheel at the high end |
| The hydra's well (768 deep) | The Seven-Crowned | A chest | bosses.md |
| River pools, the Lilymere's reeds, the paddies (outdoors, shallow) | Koi, flying low and leashed | - | Wades, or shoots from the bank |

## 10. Breakables in fights (revision 2, K-12)

Lane W lists the breakables (`world/breakables.md`). Since K-25 each carries one mark, the Gardeners' fault tag,
nothing untagged breaks and nothing tagged is unbreakable. Monsters never break one (the engine's rule), so a wall
the party has not broken is a wall for both sides. What this lane's fights do with them:

| Breakable (lane W) | Where | In a fight |
| --- | --- | --- |
| A vault's wall or pane (lane W's number), a ceiling slab (150), a floor plate or an ice blister (100) | every burst, drop and hatch (AMBUSH_TABLE.md) | **Break it first: three free seconds, or two turns.** The occupants are shown at once and turn hostile 3 s later. A drop sprung by an arrow from the door is the same drop, with the party out from under it |
| Ice blisters (6, 100) | The Rind's Antenna Field (R-2) | Two arrows from the cleared way wake one Rime Walker (270 hit points) alone: six fights of one instead of a field of six |
| Ceramic pillars (4, 600) | D11, the First Bull's pen | The Bull's missed charge breaks one and stuns it (bosses.md). The party's blows and blasts break one too: the roof still falls on whatever stands within 300, the Bull included, for 8 % of its health, but nothing is stunned. Four pillars are four stuns at most, so a blast thrown beside a pillar costs the party a chance |
| Scan-bar emitters (3, 60 each) | D01 Decon vestibule | With all three out the ceiling drawers never open. What never comes out pays nothing |
| Spray pipe valve (80) | D04 Palm house | No mist ever again: the baskets never tip, and the mantises in the beds are shown at once with three free seconds |
| Coolant valve covers (2, 80) | D03 Coolant gallery | One channel stops hurting: room to fight the flights on the bridges |
| Stall gates (4, 200) | D11 Stall rows | One bull at a time instead of four. The bulls stand in view, dormant (K-20) |
| Hung hives, hung seed pods, icicles | Orchards, D05; the Russetwood; the Rind, D01, D03 | Dropped on whatever stands under them (section 7) |
| Fuel cells (4, 150) | The Tiller Yard | 150 to 300 Fire within 512 to everything, machines too. On Old Share: it stalls for 3 s with its prow down (full damage from the front). A Tiller that charges into one sets it off itself |
| Thin hedge panels (12, 120) | The Parterre | A gap 512 wide: the way out when a sweep comes down a walk; a Sower cannot follow its pods through a hedge it cannot break |
| Crust plates (6, 100) | The Midden | Broken from a distance: the Cull under it climbs toward a party that is ready |
| Boss things | bosses.md | Couplings, orchid banks, wall cells, cable anchors, index lamps, starter coils, bloom nodes, brake levers |

## 11. Ambushes (revision 2, K-14)

[AMBUSH_TABLE.md](AMBUSH_TABLE.md) has all 41: for each, lane W's space, trigger and tell, who waits and how many,
what the player sees and hears, why it is fair, and how a Studio map scripts it. The words are in `ambushes.yml`,
the occupants in `placement.yml`. In short:

- **211 monsters wait in the 41 spaces**, a seventh of Kore's fighting monsters. They are not extra: almost all were
  standing in those rooms before and now start out of sight. They pay XP and loot like any placed monster.
- **Seven kinds, not one.** 11 ceiling drops, 9 wall bursts, 7 floor hatches, 5 sets of cells, 5 reveals, 3 thaws
  and 1 flood. Stock falls, crawls and thaws; Gardeners arrive with one calm line from the ship.
- **Each tell is taught gently, then used.** The Lock's lit ceiling drawers (six light Pruners) teach the drop;
  the Rimeworks' shape in the ice teaches the burst and returns in Midsummer; the Glasshouse's swaying baskets
  return in Midsummer; the Rot's breathing crust returns on the Midden; Heartwood's slack cables are the Spring
  Warden's.
- **Many are three-ways.** An ambush of stock in a Gardener room (D02-1, D02-2, D03-1's webs, D12-2) or of Gardeners
  in a stock room (D04-2, F-2, D10-3's gantry) starts a fight between the sides as well as with the party.
- **The ones meant to be remembered:** *Unscheduled reader* (D02-3: the wall bursts while the Lantern reads the
  manifest), *Filed overhead* (D02-1: the party's own click delivers frozen stock from the ceiling), *The cold
  frame* (D04-2: Gardeners burst out and weed the snapdragons), *The wall opens its eyes* (D06-1: a treant in a
  knot of the Tree), *The drift* (D08-1: a Tiller starts up under sinking seed), *The siphon floods* (D09-2) and
  *The shears come close* (F-2: the deck's distant snip of shears arrives through a hedge).
- **Lane C's standing camouflage is not in the 41:** mantises in flower beds, Rime Walkers off the cleared lanes
  of the Rind and under the Fall's snow. They are revealed by distance, as before, and need no space.
- **If the ceiling drop fails its proof (K-19).** Each of the eleven drops names its second form in `ambushes.yml`
  (`fallback`): the slab hangs empty, the same group waits hidden in the room at a named place, and the event
  moves it under the slab at the recess's height before the slab breaks. Never a summon: the bodies are the room's
  own. Five of the eleven hold flyers only (D01-1, D05-1, D07-1, D08-2, D10-2): a flyer may be placed in the air
  today, so they need neither lane W's W-12 nor a last resort. Six hold walkers (D02-1, D04-1, D06-3, D12-1's two
  Arborists, D13-1, D14-2) and need W-12, or lane W's last resort for the room.
- **What is seen waiting stands in the open (K-20).** The Byre's four bulls and Midsummer's Deep Tiller are
  `dormant`, in view behind their bars. The Tree's treants stay hidden: only their eyes show through shut bark.
- **Turn-based mode (K-24).** `ambushes.yml` `turn_based` says what each kind does. A plate fires on the step;
  slabs, bars and lids move in real time; those shown join the next attack stage. Three free seconds are two free
  turns; a 2 s or 3 s tell two turns; ten seconds of standing by seven; breath nine. A wind-up (`charge`,
  `detonate`) lasts to the monster's next turn. The one tell that may be cut is the Heliostat's long beam clip:
  slice 1 plays it with the Hatch Warden, and its restated form is a wind-up to the next turn.
