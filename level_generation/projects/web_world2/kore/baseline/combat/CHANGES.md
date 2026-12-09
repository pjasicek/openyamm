# Kore combat: what this pass changed, and why

Baseline, lane C; second pass 2026-12-04 (its changes are the table P-1 to P-16 at the end, and the rows above
are brought up to date). The concept is `kore_data.py`; the rulings are DECISIONS.md K-1 to K-10. This file
lists every place where the combat baseline departs from the concept or fills it in, the three decider flags
marked C, and what the other lanes need to know.

## Blocked decisions

None. Every K-n ruling can be built as ruled. Two shape the combat design strongly and are honoured throughout:
K-7 (no Fly) gives the fairness rules F-1 and F-2 (abilities.md section 1), and K-5 (the Aviary and the Byre can
be cut) is carried by `cut_with` on the two families that live only there.

## The three flags marked C

| Flag | Resolution |
| --- | --- |
| Banks decant without end and maps refill: unlimited XP, seeds, implant credit | **Budgets.** A bank releases at most 12 young in a whole campaign (a saved global, so a refill does not reset it), 6 alive at once. Young are their own rows: a quarter of the XP, no loot, no seed. A shut bank stays shut (its own QBit, as Hesper's pods). Sweeps: 12 per deck in all, none after the deck's Almanac. Field seeds: two of each kind in a whole campaign (lane S's total), then none. Evolving-implant credit is the engine's and counts every party kill on every refilling map in the game; Kore adds at most 264 young and 30 sweeps to that. Tap buffs must replace, not stack: asked of lanes W and S (abilities.md section 6) |
| Three-way fights: what if Gardeners or the Regard kill a marked boss or a holotype | **Verified, then ruled** (abilities.md section 6). The engine gives no XP for a monster's kill, leaves the corpse with its loot, and runs the kill hook with `byParty = false`. So: the Directive completes and pays; the relic, seeds and graft go into the corpse through the hook whoever struck last; kill XP and implant credit stay party-only. It is also rare by construction: nothing thinks out of the party's sight, no sweep stops within four cells of a lair, the Regard works only on the Gold Fields |
| "21 reused bodies" hides rework | **Audited** against `actors.yml` and the clips in each GLB (abilities.md section 2). True reskins: 16 bodies. Reskin plus rigid parts: hydra, Comb Queen, greenwolf, Islandback, griffin. Changed: C-5 to C-9 below |

## Changes to the concept

| # | Concept | Baseline | Why |
| --- | --- | --- | --- |
| C-1 | One tier list per family; "Lastleaf: Vharakesh" | Levels on Hesper's bands (Rind 30-75, Firstleaf 45-92, Lastleaf 100-125, bosses 85 to 160). Families on both decks get a second block for Lastleaf (Pruner II, Arborist II, Sower II, Seedlight II, Koi II, Treant II) | Hesper's own pattern (its H-72): map 1's rows never change when map 2 is balanced |
| C-2 | Two sides: Gardeners and stock | Five relation groups: `gardeners`, `stock`, `herd` (grazers that notice the party only at 2,560), `banks` (Gardeners never attack them), `gleaners` (hostile only to a party carrying seeds) | A herd that charges from across the map is not a herd. If Gardeners could shut banks the purge would finish itself. Gleaners "mob whoever is carrying seeds" needs a switch, and a QBit rule is one |
| C-3 | "Standing back and letting the two sides thin each other is a tactic" | Kept, with its price stated: no XP for watched kills, the loot stays | The engine's rule; it makes the tactic a choice |
| C-4 | Bosses, canisters and banks give fixed seeds; "the field gives a rare extra" | Lane S's table stands (second pass): 28 seeds, four a kind; two a kind are fixed (canisters, Directives), two a kind come from the field. Each stock family has a seed kind; the first kill of a kind drops its first seed, the second comes by chance with a floor of 25 kills. Bosses and banks give none | Ruling 2: lane S owns the totals; lane C the mechanism |
| C-5 | Cull on the Xeen Swamp Thing | Culls are rejected drafts of the firsts: MM6's hydra body and MM6's wingless wyrm body | "Xeen Swamp Thing" is bound to `xeen_m479.glb`, the Treant body again, which has no walk clip. The new bodies walk, and a wingless dragon draft in the Cull pit answers the Sire in the wood |
| C-6 | First griffin: four wings | Griffins have two wings, a pheasant skin and a rigid tail fan and crest, the First Griffin too (K-23). A second pair may be added to the model later | The body has one wing pair and four clips. A second pair is bones, skinning and every clip again (M); it touches no row or map |
| C-7 | Blossom treant: slow bruiser | Rooted: a slam for whoever is close, thrown root shards for whoever is not | The MM7 Treant has Standing, Attack, Hit, Death and its row's move is `stand`. Rooted treants also make the best three-way: Arborists felling one |
| C-8 | Snapdragon and Bloomstag are new families | Snapdragon is a reskin of MM9's Lobber (a rooted plant that lobs). Bloomstag is a new mesh on MM9's goat rig with its clips | Found in the audit. Two of the concept's seven new families need no new rig |
| C-9 | Arborist on the Hesper Custodian frame; Sower on the Hesper turret rig; five Warden kitbashes | Arborist and the Wardens are two new humanoid rigs (one Warden rig, four skins: Winter, Spring, Harvest, Lamplighter). Sower is a new rigid tripod. Mister (drone rig) and the Hatch Warden (turret rig) hold as new meshes on Hesper rigs | The Custodian rig is a body, two arms and two discs: no legs, no hands, and the paintings show tall bipeds with polearms. The turret rig has no legs |
| C-10 | The Archivist and the Hatch Warden ride rails; the Lamplighter rides the carriage | The Archivist stands at its rail's end and its drawers and shelf walls move. The Hatch Warden is two turrets fixed at the rail's ends. The Lamplighter moves between three rail stops | An actor cannot be held to a line while it fights; a fixed body with a moving room, or stops, reads the same and is solid |
| C-11 | The Seven-Crowned, seven heads | Five living heads and two old burnt stumps | The MM7 Hydra has five head chains. The stumps cost nothing and teach the fight's trick |
| C-12 | The Islandback "a hill that walks" | It swims and wades in a shallow Lilymere and never leaves it | The MM8 Dragon Turtle has only swim clips |
| C-13 | The Sire, a gold dragon | It fights on the ground | K-7, and the MM8 dragon body has no flight clip |
| C-14 | Plumed couatl "flying caster"; Heliostat "floating ring" | The couatl walks (MM8's row is not a flyer). The Heliostat drifts over the ground: its model floats, its body walks | Rule F-1: a ranged flyer hovers out of sword reach outdoors. Only the Mister may |
| C-15 | Mister "its mist slows the party"; Misters on both decks | Slow needs engine work E-2 (S); until then `Weak`. Misters on Firstleaf only | The engine has no slow. On Lastleaf the Heliostat is the support piece; one fewer block of rows |
| C-16 | Sunbird "burns to ash and rises again" | It never truly dies before the last time: at 10 % it is untouchable ash for 6 s, then back at 60 % | A real death each time would pay kill XP each time |
| C-17 | Heliostat: a beam after a tell | Plus a mirror dome (missiles from outside stopped 8 s in 13) and a hook to the Regard | Six Gardener kinds each ask something different of the party: swarm (Pruner), duel (Arborist), kill the pods or rush (Sower), shoot it down (Mister), flank (Tiller), close in (Heliostat) |
| C-18 | Pruner "clips and retreats" | MM9's flier loop through the `mm9_ai` modifier | It is that behaviour, built and tested for MM9 (E-4 tests it here) |
| C-19 | The Aviary and the Byre share the decks' stock | The Aviary has its own birds (Shrikes) and the Byre its own bulls, both `cut_with` their dungeon | K-5: cutting either removes whole families and touches nothing else |
| C-20 | The First Griffin in D02 and the Islandback are in the bestiary but not among the bosses | Both get boss rows and arenas (QBits 121071 and 121072) | They are fights of that weight |
| C-21 | Counts: 7 new families, 21 reused bodies | 17 new models (12 rigid, of which 5 are lane W's fixtures; 2 humanoid rigs; 3 machines with rigs), 29 existing bodies or rigs as sources. Every one ships as Kore's own file | The audit, and ruling 7 |
| C-22 | Difficulty: four lines | difficulty.md: every band against Hesper's, MAW bands by Hesper's formula, bolster | K-10 |

## For lanes W and S

Superseded by the second pass: [REVIEW.md](REVIEW.md) section 3 is what lane W needs from this lane and what this
lane still needs from lane W; section 4 is the same for lane S.

## Still open

1. The five S items of ENGINE_WORK.md (E-2 is withdrawn): decide which to do. None blocks.
2. The Sower without E-1 drops its pods at its own feet. It plays, but the painting promises a lob.
3. MAW bands are the formula's first answer; Hesper's needed two corrections after play.
4. Hesper's dungeons are now summed (`tools/hesper_xp.py`): 12.81 M in fights, 13.41 M with fixtures. Lane S's
   estimate holds; TOTALS.md has the stage table (Kore at 98 % of Hesper for a member of four).
5. Spell skills were sized with MM7's damage formulas as Hesper's rows imply them; the build should check each
   against the engine's spell data.
6. Collision sizes are design values; each is confirmed when its model is bound.

## Second pass (2026-12-04): changes made to agree with lanes W and S

| # | Was | Now | Why |
| --- | --- | --- | --- |
| P-1 | About 80 seeds: 40 on bosses, 22 on banks, 4 in canisters, up to 14 of any kind from the field | No seed on any boss or bank. Field: two of each kind, the first for certain on the first kill of a family that carries it, the second by chance with a floor of 25 kills; saved globals per kind | Ruling 2; lane S's 28 |
| P-2 | Pollinators carry Quickpod | Pollinators carry Clover | Lane S: every kind before the Season Lock |
| P-3 | Gleaners hostile while a seed is carried | Hostile while a seed is carried **and** a Lastleaf Cradle is empty (QBit 121062) | Lane S's C-i: 14 spare seeds would keep them hostile for good |
| P-4 | Relics on the Thawed, the White Hart and the Sire; grafts "suggested" on the Hart, the Islandback and the Sire; Almanacs as key items | Lane S's item keys; grafts on the Thawed, the White Hart and the Sire; no relic on those three; the Islandback keeps its chest; Almanacs are QBits 121051 to 121053 | Lane S owns items |
| P-5 | QBits by name | Lane S's numbers (121060, 121061, 121062, 121071, 121072, 121151 to 121172, 121401 to 121408, 121411 to 121416) | Lane S owns the range |
| P-6 | Sensor posts, hung hives and icicles as outdoor destructibles polled by a timer | Five fixture families of monster rows (ice shelf x8, sensor post x6, hung hive, icicle, hung seed pod), faction `fixtures`, with lane W's counts and hit points | Ruling 5; lane W: outdoor destructibles run no event and Studio cannot place them |
| P-7 | Three Tiller fields with two posts each, four columns | Lane W's six lanes: two Tillers and one post each (the same twelve Tillers) | Lane W owns sites and counts |
| P-8 | Eight canisters in the Drift, four with stock | Lane W's fourteen: six with stock, eight with loot; lane S's four seeds in loot canisters 2, 4, 6, 8 | Lane W's count; lane S's C-d |
| P-9 | Cradle cells from the concept in the area notes; groups near what are now halts | A Cradle at each of lane W's fourteen halts; four groups moved (Nursery crew, Lock strongpoint, the two felling and tipping crews, the Apiary's marker); the first sweep comes down the Terrace ramp | Ruling 1 |
| P-10 | The Comb Queen on the Xeen hornet; bodies named by their source file | Every body is a `kr_*.glb` of Kore's own; the Comb Queen is MM8's wasp and hovers; the ten MM9-, Xeen- and Hesper-sourced bodies are listed with what is done (abilities.md section 2) | Ruling 7 |
| P-11 | Fights sized by lane C's own arenas | Each fight in lane W's room with lane W's counts: four orchid banks (was five), four shelf walls (three), four braziers (five gas jets), eight carpet spots (twelve), one mill sweep (two wheels), six icicles in the Pressure hall and over the Thawed (four) | Ruling 4; lane W owns space and counts |
| P-12 | The Lamplighter flares (`detonate`), three mirrors and consoles in its room | The flare is lane W's loop; the Lamplighter rides between three stops; its ward is fed by four Lamp Mirrors on the Heliostat array's mounts next door | Ruling 6; lane W's two shutters and four mirror mounts |
| P-13 | The Husbandman's four Great Blooms as monster rows that regrow, four planters | Lane W's six bloom nodes (destructibles); the ward stands while one does; no regrowth; no planters (distance is the answer to the sweep) | Lane W's room |
| P-14 | Smokers in the Royal cell | None there: lane W's three are on the dance floor (30 s calm, 120 s to relight) | Lane W |
| P-15 | The Mister's slow as engine work E-2 | Withdrawn: `Weak` | Lane W's W-5 is "only if lane C asks" |
| P-16 | The finale: "the lamp runs its rail" | The Lantern turns the lamp down; it does not cross the sky (bosses.md, the Husbandman) | Ruling 9 |


## Revision 2 (2026-12-04): rulings K-11 to K-14

The user asked for two outdoor maps, destructible geometry, swimmable water and surprise encounters like MM9's
Verhoffin Ruins. Lane W went first (`world/CHANGES.md` R-1 to R-14); this is lane C's side.

| # | Before | Revision 2 | Why |
| --- | --- | --- | --- |
| Q-1 | The Rind an outdoor map with six zones | The Rind's 134 monsters stand in the courts of `kr_rind.blv` (lane W's eleven rooms), the same rows and the same XP (0.36 M). The Dock, the track, the glass and the overlook are quiet | K-11 |
| Q-2 | Rime Walkers and canister stock revealed by distance | They are lane W's ambushes R-1 (six steaming canisters) and R-2 (six ice blisters off the cleared way). Rime Walkers off the rim walk keep the distance reveal | K-14 |
| Q-3 | No ambush table | `ambushes.yml` and the generated `AMBUSH_TABLE.md`: all 41 of lane W's spaces filled, 211 monsters, each with what the player sees and hears, why it is fair, and its Studio script. Seven kinds; seven meant to be remembered | K-14: "you go and suddenly wall explodes ... or they fall through a ceiling. I liked that" |
| Q-4 | Ambush occupants would be extra monsters | Almost all are the rooms' own monsters, started hidden. Kore's fighting monsters go from 1,480 to 1,477 and kill XP from 12.65 M to 12.55 M; against Hesper a member still earns 98 % | Ruling 8 holds without touching lane S's Directives |
| Q-5 | A wall is a wall | **Break it first: three free seconds.** One rule for every ambush wall with hit points | K-12: breaking is a verb the player chooses |
| Q-6 | Koi flew low on a leash everywhere; the Seven-Crowned walked a drained cistern; the Thawed was leashed to a wading pool | Swimmers: `YS` (koi, the Thawed) and `S` (the Seven-Crowned) in the Fly cell bind them to their water. Speed 180, so nothing in water outswims the party. The hydra fights from its well, the Thawed from a pool 768 deep | K-13 |
| Q-7 | No rules for a swimming party | abilities.md section 9: seven rules and a table of every pool. The first swim is quiet; breath is spent once on the main way; a drained swimmer dies and pays nothing | K-13 |
| Q-8 | D09 a wading dungeon with koi and hydras in every hall and a koi spawn slot | A diving dungeon: koi are placed, not spawned; the spawn slot is hydras; four basilisks wait behind the First cistern's grates; two hydras stand on the Second cistern's bed in view; three koi guard the third valve's wheel; a Cistern Dragon keeps the Drowned seedbank; the siphon floods | K-13, K-14 |
| Q-9 | Ice Shelf 1 to 8 and Icicle as monster rows | Dropped: indoor destructibles now (lane W's R-5). Their QBits are set by lane W's events | K-11 |
| Q-10 | Three kinds of fixture row for outdoor things | Ten more kinds for lane W's 43 deck breakables, as unseen boxes with hit points, until lane W's W-9 | K-12; lane W's corrected finding on outdoor destructibles |
| Q-11 | Fuel cells did not exist | Four round Old Share's floor: 150 to 300 Fire within 512 to everything; on Old Share a 3 s stall with its prow down | K-12 in a fight |
| Q-12 | D14's Lamp Room guarded; the Lily tank with three koi; D01's Window gallery with spawn markers | Lane W's quiet rooms are quiet; one koi in the Lily tank (lane W's count) | Lane W owns rooms and counts |
| Q-13 | A sweep arrived at the monorail halt nearest the party | It comes down from the rail between two halts, six cells or more from every halt, Cradle, type bed, beacon lamp and the seed canister, and five or more from the party; 19 drop points a deck (TOTALS.md). The first sweep moved from (40, 76) to (38.5, 58) | Lane S's review, 9.5 item 1: a halt has a Cradle beside it |
| Q-14 | The Drift's ice-cased canisters not numbered | Loot canisters 6 and 7 of lane W's eight; 6 holds the Clover seed, 7 loot only. Seeds stay in 2, 4, 6, 8 | Lane S: exactly one cased canister holds a seed. Lane W has since written 6 and 7 into its files |
| Q-15 | D02-3 quoted the Lantern one sentence short | The whole line, as `systems/directives.yml` has it | Lane S owns the words |

Rows: 173 (was 172): 9 dropped, 10 added. Generated again: `ROWS.md`, `BODIES.md`, `TOTALS.md`, `maw_balance.yml`,
and the new `AMBUSH_TABLE.md`. `tools/derive.py` now also refuses an ambush space nobody waits in, an occupant too
tall for its recess or too wide for its opening, a walker in a pit without a slope, and a count of deck fixtures
that differs from lane W's. After lane S's review it also refuses a rail leg with no drop point, a fixed sweep off a drop
point or within six cells of a protected site, and an ice-cased pair that does not hold exactly one seed.

## Rulings K-15 to K-30 (2026-12-04)

A second panel of deciders ruled on every open question. What changed in this lane's files:

| # | Ruling | Before | Now |
| --- | --- | --- | --- |
| R-1 | K-26 | The Docking Cradle and the Cradle of the Lamp | **The Dock** and **the Lamp Room**, lane W's names, in every file. Only a planting bed is a Cradle |
| R-2 | K-15 | Fifteen kinds of fixture row, all "until W-9" | Four kinds **stay rows** for good (`stays: true`): Sensor Post, Hung Hive, Hung Seed Pod, Decanting Bank, 44 placed. Eleven kinds **retire with W-9** (`retires_with`): the ten of revision 2 and a new Glasshouse Pane (12580, 18 placed), 61 in all, lane W's count. `tools/derive.py` checks both lists against `world/breakables.yml` |
| R-3 | K-15 | Nothing kept a spell that strikes a whole map off a fixture | Checked in the code: Armageddon gives every actor 50 + skill through the Spell tier with **no resistance roll**, and no flag forbids it, so a resistance or flag cannot do it. A shield can: grade `KoreTag`, one point that takes nothing from spells and returns in 0.05 s. On posts, hives and pods. The price: no spell breaks those three; blows, arrows and blasters do. The banks carry none (20 and 42 casts) |
| R-4 | K-15 | MAW would count fixtures toward a map's clearing and size a hive as a monster (about 700 hit points) | `maw_balance.yml`: `completion_exclude` lists the 41 rows (posts, hives, pods, banks, stand-ins); `bosses` gives each its own hit points as a share of a monster of its level |
| R-5 | K-25 | Ice blisters and the Byre's pillars could not be broken; slabs and plates only by their trigger | Blisters 100, pillars 600, slabs 150, plates 100, all tagged. Checked against the fights: R-2 is six fights of one from the cleared way; the Bull's pillar may be shot down on it (8 %, no stun) and may be lost to a blast; any drop or hatch may be sprung from the door. "Three free seconds" covers all of them |
| R-6 | K-19 | One form of the ceiling drop, "wall bursts" if it failed | Each of the eleven drops has a `fallback` in `ambushes.yml`: where the same group waits hidden and that it is moved under the slab in the breaking event. Never a summon. Five drops hold flyers only and need no W-12; six hold walkers. Lane W's last resort is shown beside each in AMBUSH_TABLE.md |
| R-7 | K-24 | Nothing said about turn-based mode | `ambushes.yml` `turn_based`: a completed turn is 1.66 s of the clock (verified); three free seconds are two turns; 2 s and 3 s tells two turns; ten seconds seven; the flood rises in real time and its koi come after eight turns; breath is nine turns and every dive fits (3 to 6); wind-ups last to the monster's next turn. One tell to watch: the Heliostat's long beam clip |
| R-8 | K-20 | E-1 and E-3 optional, each with a fallback in the fights | In. Sowers carry `missile_spawn` and have no script; the Bull and Old Share use `onChargeEnd`. The fallbacks are notes in ENGINE_WORK.md only. The Husbandman's pods never used E-1: its script places them where its lobs land |
| R-9 | K-20 | Occupants seen behind bars were "not hostile and immobile" | `dormant` (lane W's W-10): the Byre's four bulls and Midsummer's Deep Tiller stand in view. The Tree's two treants stay hidden behind bark |
| R-10 | K-23 | The First Griffin's second wing pair "optional (M)" | Two wings. Its body work is `attach`, as its family. A second pair is a later model change |
| R-11 | K-16 | The Rind's rim groups placed for a track at the south | Re-checked against lane W's rooms: the Dock and the track hold nobody; the track meets the rim south-south-east, so the east flight keeps north of the Drift's arch (16 cells from the first look) and no pair of Rime Walkers lies on the arc between the track and that arch. The de-icing flight's arches are 22 and 27 cells from the look. The tool refuses a group in a room lane W calls quiet, and a room name that is not lane W's |
| R-12 | K-29 | MAW bands only | MAW's formulas for both planets in `tools/derive.py` (levels, health, experience, first clearings, Directives), three settings, a table each in TOTALS.md. A member's stage: within a tenth in stages 1 to 3; stage 4 is +24 %, +32 % (free progression) and -20 % (horizontal). difficulty.md section 8 says why and what corrects it in slice 5 |
| R-13 | K-30 | Deck triggers "ask for the party's place" on a one-second timer | One helper, `Kore.partyNear(point, radius)`, on one deck clock of half a second. Seven kinds of caller, 40 callers, listed by the tool; it refuses a deck group that asks where a party is outside them |
| R-14 | K-27 | No stand-ins named for slice 0 | `placement.yml` `slice0`: three Rime Walkers a slab (P4, P5), a Koi Serpent (P6), a Hung Hive (P12), a Thin Hedge Panel (P13), and three Pruners for a flyer run of P4 |

Rows: 174 (was 173): the Glasshouse Pane added. Fighting monsters and kill experience are unchanged (1,477;
12.55 M). Fixtures placed: 108 (was 90): the 18 panes. `tools/derive.py` now also refuses: a room name that is not
lane W's; a group in a quiet room; a `built: row` kind without `stays`, tag and (for fixtures) the KoreTag shield;
a `built: structure` kind without a retiring stand-in; counts other than 44 and 61; a breakable of lane W's
without a tag; a drop without a second form, with a summon, or with a slab that is not 150; an ambush kind with no
turn-based entry; a slice 0 proof without a stand-in; a deck group that asks where a party is with no caller
class; an ice-cased pair that differs from lane W's numbers.


## Production, wave 0 (lane W, 2026-12-05): PLAN.md 10.8 and 10.17

| # | Source | Was | Now |
| --- | --- | --- | --- |
| W0-1 | 10.8 | One deck clock of half a second | One second (`placement.yml` `party_near.clock_seconds: 1`; the engine's shortest map timer). A run covers 768 units a tick: `Kore.partyNear` tests the party's way since the last tick, not its point, so no reveal ring of 400 to 700 is crossed unseen |
| W0-2 | 10.17 | Rows 12471 and 12472 named `kr_cull_wyrm.glb` only in the family's note; the Great Cull's scale 0.55 and `size: 1.2` both scaled its binding | Both rows carry their own `body` (`kr_cull_wyrm.glb`, `scale_x: 0.45`); the Great Cull's `size: 1.2` scales it once (0.54) |
| W0-3 | 10.17 | R-2 a pit | Already a floor-level dome here (`ambushes.yml`, from the third pass); nothing to change |
| W0-4 | 10.17 | "R-3": a request for six more blisters at the Rimeworks foot | Withdrawn: the Rime Sentries there stay revealed by distance (`rind.rime.sentries`, `reveal: 900`) |
| W0-5 | 10.17 | `maw_balance.yml` without `implants` | `implants.evolve_factor: 3.0` (Hesper's), written by `tools/derive.py`; version 4 |

Rows: 174. `tools/derive.py` reports no error; its numbers are unchanged.

## Production, wave 1 (lane W, 2026-12-05)

- `monsters.yml`: the stand-in rows Ice Block (12572) and Glasshouse Pane (12580) take `kill_hook: fl_ice` and
  `fl_pane` (lane O's Firstleaf hooks, as P13's).
- `ambushes.yml`: the scripts no longer name group numbers (77, 91, 95 to 100 were design placeholders): each map lane
  numbers its ambush groups inside its hand-off's `ambush` block and writes them into built.json (PLAN.md 10.2).
- `placement.yml` `kr_firstleaf.canisters`: the Fall's canister holds loot only (treasure level 3, no fixed item); the
  Terrace's seed canister an Ironwood nut and a Quickpod (environment.yml), now in the hand-off.
- `abilities.md` section 5, the Mister (orchestrator's ruling, 2026-12-05): in a free fight a Mister keeps its missile
  range while the melee Gardeners close and drew more than 1,024 from them, so it never mended. Now, with no wounded
  Gardener within 1,024, it flies to the nearest wounded one within its missile reach (5,120), to 512 short of it, and
  mends on arrival (`kore_things.lua` `Kore.healPass`, `Kore.misterArrived`; `directives.yml` event `mister_arrived`
  64227). The mend itself is unchanged (6 %, 1,024, once a 5 s a Mister). No clip changes.

### Production, wave 3 (lane W, 2026-12-05)

- `monsters.yml` culls: `behavior: kore/regrow` (abilities.md section 5 names Culls with the hydras; the family had no
  key). The Mould Carpet tier (treants2 D): `behavior: ''`, so it does not take the Mycoids' death cloud from its
  family. `derive.py`: ROWS.md, BODIES.md, TOTALS.md and maw_balance.yml unchanged in substance.
- Wave 3's scripts as written (world/behaviors/, kore_lastleaf.lua), choices the baseline left open: the Sire's
  Dragon Breath never comes by chance (its row's spell at chance 0) and is told every 12 s (1.5 s glow); a brazier's
  coals never land the killing blow (the party does); the regrowth's "not hurt for 6 s" is checked by the map at its
  4 s pass; a lane's parked Tillers are not hostile, immobile and at relation 0 to the party.

### Production, wave 4 (lane W, 2026-12-05)

- `monsters.yml` the Husbandman: `drops.sets_qbit` 121060 -> 121070. Its kill sets 121070 (`directives.yml` `kills`:
  "The helm is behind it. Let me."); 121060, the year turned, is set by Turn the Year when the Lantern takes the helm
  (`directives.yml` `year`, `when: {called: year}`), so the clock jumps to the next 21:30 first (progression.md section
  2). bosses.md's "The kill hook sets QBit 121060" is read so. Nothing derived changes (the build reads the kill's bit
  from `directives.yml`).
- Wave 4's scripts as written (world/behaviors/, kore_midsummer.lua), choices the baseline left open: the flare's glow
  shows an effect at the party at the cycle's start (no `evt.SetLight` id from a map yet); the Lamplighter rides to a
  random other stop after each flare's burn; its sunbeam (attack2) keeps its row's timing and its two-second tell is
  a `cast` clip before its Light Bolt every 10 s; a turned Lamp Mirror goes to its own group (990 + mount), at 0 to the
  party and hostile both ways with the Gardener rows in the map; the Husbandman's Pruners come six every 30 s while
  fewer than twelve of the flight live, its Seed Pods land round the party (one place for the whole party in this
  engine), a pod hatches a random Greenwolf, Mycoid or Garden Basilisk (the A tiers) at most six times in the map's
  life.
