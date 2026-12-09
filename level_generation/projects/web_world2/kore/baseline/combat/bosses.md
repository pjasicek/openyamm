# Kore: bosses and marked hunts

Baseline, lane C; second pass 2026-12-04. Fourteen dungeon bosses, four marked hunts, and two unique monsters (the
First Griffin in D02, the Islandback in the Lilymere). Numbers are from [ROWS.md](ROWS.md) (`tools/derive.py`).
Every trick names the engine feature it uses; the features are verified in [abilities.md](abilities.md) section 1
and in ENGINE_WORK.md.

**Second and third pass.** Each fight stands in lane W's room (`world/dungeons.yml`, each dungeon's `arena`;
`world/outdoor.yml` for the four hunts) and uses lane W's names and counts: four orchid banks, four shelf walls,
four index lamps, four braziers, eight carpet spots, six bloom nodes, four mirror mounts, three rail stops, two
shutters, two brake levers, six starter coils, eight hulks, one mill sweep. Lane W has placed everything this
file asked for (its `REVIEW.md` section 4), so every entry's room is **as built** and nothing is still needed.
Drops use lane S's keys (`systems/items.yml`): no stat seeds on any boss; the Almanacs are QBits, not items.
**Revision 2.** The Rind is an indoor map (K-11): the Thawed's pocket is its room 10. Two bosses live in water
the party can dive in (K-13): the Thawed and the Seven-Crowned are swimmers, bound to their pools; the rules for a
swimming party are abilities.md section 9. Breakables in boss fights are abilities.md section 10; the Tiller Yard
gains four fuel cells.

**Rulings K-15 to K-30.** Everything a fight asks the party to break carries lane W's fault tag and has hit
points, the First Bull's pillars too (600). The engine items E-1 and E-3 are in (K-20): the fights below use them
and name no stand-in. The First Griffin keeps two wings (K-23). Old Share's fuel cells are deck structures (K-15).
In turn-based mode (K-24) a wind-up of `charge` or `detonate` lasts until the boss's next turn, a clock-timed
warning keeps its length in turns of 1.66 s, and breath is nine turns (abilities.md sections 9 and 11); slice 1
plays the Hatch Warden that way.

**Rules for all bosses.** Each row has the `boss` modifier (the skull, and crowd control at MAW's reduced rate
under Standard) and `never_staggers`. HP is 2 to 4 times the elite's, as on Hesper. Nothing here has a hard lock:
a party without the "right" answer can still win, more slowly. Every boss that summons has a cap. A boss's relic,
graft and type seed go into its corpse through the kill hook, whoever struck last (abilities.md section 6).
Shields start full on every map load and are not saved (the engine's rule), so no phase stores progress in one.
A **destructible** is a scene destructible (`devdocs/INDOOR_DESTRUCTIBLES.md`): the party's blows, missiles and
script blasts break it, monsters do not, and indoors its breaking runs a map event.

| Boss | Where | L | HP | Shield | Hit | Body (radius x height) | Directive |
| --- | --- | --- | --- | --- | --- | --- | --- |
| The Hatch Warden (two) | D01 | 90 | 1,250 each | 800 each | 68 | 100 x 200, fixed | Through the Lock |
| The First Griffin | D02 | 85 | 1,250 | - | 78 | 100 x 240, flies | - (QBit 121071) |
| The Archivist | D02 | 100 | 2,350 | - | 115 | 160 x 420, fixed | - |
| The Winter Warden | D03 | 110 | 2,350 | 1,175 | 145 | 80 x 420 | Winter's Almanac |
| The Thawed | the Rind | 95 | 1,950 | - | 100 | 170 x 420 | Marked |
| The Pale Lady | D04 | 100 | 2,950 | - | 115 | 90 x 330 | Break the Glass |
| The Comb Queen | D05 | 105 | 2,950 | - | 130 | 140 x 380, hovers | Smoke the Hive |
| The Spring Warden | D06 | 115 | 3,550 | - | 167 | 80 x 420 | Spring's Almanac |
| The White Hart | Firstleaf | 105 | 2,450 | 1,500 | 130 | 80 x 260 | Marked |
| The Islandback | Firstleaf | 110 | 3,550 | - | 145 | 480 x 700 | - (QBit 121072) |
| The Sunbird | D07 | 120 | 3,550 | - | 188 | 150 x 330, flies | Douse the Sunbird |
| The Miller | D08 | 130 | 5,400 | 1,782 | 220 | 140 x 440 | Empty the Silos |
| The Seven-Crowned | D09 | 130 | 5,400 | - | 220 | 240 x 520 | Drain the Terraces |
| Old Mould | D10 | 135 | 5,400 | - | 230 | 300 x 620, rooted | Turn the Rot |
| The First Bull | D11 | 135 | 5,800 | - | 230 | 190 x 420 | The First Bull |
| The Harvest Warden | D12 | 140 | 5,800 | - | 240 | 90 x 440 | Harvest's Almanac |
| Old Share | Lastleaf | 125 | 4,500 | - | 210 | 380 x 520 | Marked |
| The Sire | Lastleaf | 150 | 7,750 | - | 260 | 330 x 600 | Marked |
| The Lamplighter | D13 | 145 | 5,800 | 2,900 | 250 | 80 x 420 | Put Out the Eye |
| The Husbandman | D14 | 160 | 7,750 | 3,875 | 280 | 330 x 1,400, rooted | Turn the Year |

Every boss is confined to its arena (lane W's boss gates, 768 x 640 or 1,024 x 768, are wider than all but Old
Mould, the Islandback, Old Share, the Sire and the Husbandman, none of which goes through a door). Hesper for
comparison: Crucible Mother L90 1,200; Custodian L100 2,100 and 2,500 shield; Brood Mother L100 2,350; Sin-Harvester
L120 3,550; Forgemaster L130 5,400; Cinder Matriarch L140 5,800; Hierarch L145 5,800 and 2,775 shield; Hive Queen
L160 7,750 and 3,875 shield.

---

## The Rind

### The Hatch Warden (D01, the Pressure hall) {#hatch-warden}

Two turrets on one ceiling rail. The east hatch opens when both are down.

- **Room: as built.** 3,328 x 3,328, ceiling 1,536; the rail a beam at 1,280 whose ends are 2,560 apart, the
  floor under each end clear; four pressure tanks 256 across, off the rail's line, for cover; six icicles
  overhead (destructibles, 40).
- **Body.** Each turret is a gun pod on a mast that hangs from the rail to the floor, so its body (100 x 200)
  stands on the floor under a rail end and a sword can reach it.
- **The fight.** Each turret fires energy bolts (68 a hit) and turns at 90 degrees a second, so crossing behind a
  tank breaks its aim. Each feeds the other's shield: 800 points that come back twice as fast while the twin lives.
  Split the damage and both keep refilling. Kill one and the other's shield falls with it, and it overclocks for
  8 s (fires 1.6 times as fast), then stalls for 3 s: the window. An icicle shot down onto a turret empties its
  shield for 6 s.
- **Engine.** One row placed twice. Shield `link` on the row (both are source and receiver, `drop_on_death`);
  `frenzy` with `on_shield_break`, `spent_seconds: 3`; `anchored`; tactics traverse. `hatch_warden.lua`: the
  icicle's `on_destroyed` event finds a turret within 192 and calls `evt.TriggerActor`; `onTrigger` calls
  `self:suspendShield(6)`.
- **Turn-based (K-24, played in slice 1).** The turrets' shields, the overclock and the stall run on the
  monsters' own time, which in turn-based mode passes in the wait stage and their actions
  (devdocs/TURN_BASED_COMBAT_AUDIT.md, "Not changed"): shields refill between the party's turns, not during them,
  so splitting damage inside one turn is punished less than in real time. The 8 s overclock and the 3 s stall
  count on that time too (the wait stage is half a second, an action up to one). To watch for: the stall must
  still be open on the party's next turn. If it is not, `spent_seconds` is restated as a count of turns.
- **Drops.** `hatch_seal` in the second turret's wreck.

### The First Griffin (D02, the Thaw bay) {#first-griffin}

The holotype in the tube that cracks by itself. Not a Directive: a set piece (its death sets QBit 121071).

- **Room: as built.** An octagon 2,560 across, ceiling 1,280 (it flies); lane W's thirteenth tube stands here.
- **The fight.** The bay starts as a fight with eight thawed stock. When four are dead the tube cracks (two
  seconds and a camera shake) and the griffin comes out. It dives: a 0.8 s tell, a dash of up to 2,816 at 1,700
  units a second, a knock-back of 512; a miss leaves it stumbling for 2 s on the floor.
- **Engine.** Summoned by the map script at the tube (`evt.SummonMonstersById`); `charge`. It is stock: a
  Gardener still alive in the Tube gallery next door will fight it if led there.
- **Body.** Two wings, the family's body at twice the size (K-23). A second pair is a change to the model file
  alone and may be added in a later slice; no row, map or script changes with it.
- **Drops.** Its row's loot only.

### The Archivist (D02, its stack) {#archivist}

A filing machine at the end of its ceiling rail. It thaws reinforcements and the shelf walls re-shape the room.

- **Room: as built.** 3,840 x 3,584, ceiling 1,792; four shelf walls (1,536 long, 768 high) that slide 1,024; a
  ceiling rail with the Archivist fixed under its east end (160 x 420); four drawer banks in the long walls, each
  with an **index lamp** (a destructible, 400).
- **The fight.** It lobs cold canisters (115, a burst of 192) and casts Ice Bolt. At 66 % and 33 % of its health
  the shelf walls move, closing the lanes the party was using and opening others. Every 25 s (20 s below a third)
  a drawer of a random lit bank opens and two frozen stock step out (Yetis, Rime Sentries or Glass Widows by bank),
  six alive at most. They are stock: they go for whoever is nearer, the party or the machine, and its canisters
  burst on them too. Shoot out a bank's lamp and that bank thaws nothing more.
- **Engine.** `anchored`, `move: Stationary`; `missile_blast`; `archivist.lua` (a timer, `self:summonAt` at the
  bank's points with a frost effect, `self:runEvent` for lane W's shelf walls and for
  `evt.IsDestructibleDestroyed`).
- **Drops.** `archivists_monocle`.

### The Winter Warden (D03, the Fin crown) {#winter-warden}

It docks at coolant couplings to raise its shield. Break the couplings and it cannot.

- **Room: as built.** 4,096 x 3,584 under the black sky, parapet and unseen walls; four couplings near the corners
  (destructibles; lane C asks 600 hit points each).
- **The fight.** An ice spear (145, cold), Ice Bolt and Ice Blast, paralysis on a hit. Its shield is half its
  health (1,175) and never comes back by itself. At 75 %, 50 % and 25 % of its health the Warden walks to the
  nearest standing coupling and docks for 5 s; then the shield is whole again. Break that coupling while it is
  docked and it is stunned for 4 s and gets no shield. A coupling broken beforehand cannot be used at all: break
  all four and the fight is only its health. Below a third it rages (faster for 6 s, then spent).
- **Engine.** Shield grade `KoreField` with `regen_delay_seconds: 600`; `winter_warden.lua`: `onHealthBelow` 0.75,
  0.5 and 0.25 call `self:runEvent` (the map Lua answers with the nearest coupling not destroyed), then
  `self:moveTo`, `self:perform{clip = "dock", seconds = 5}` and `self:restoreShield()`; the coupling's
  `on_destroyed` during the dock cancels it through `evt.TriggerActor`; `frenzy`.
- **Drops.** `rimefin_mantle`. Its death sets Winter's Almanac (QBit 121051: the Lantern keeps it; there is no item).

### The Thawed (marked, the Rind's last room) {#the-thawed}

A koi serpent hung in the ice since the breach.

- **Room: as built** (lane W's R00, room 10). The Spill canyon, 1,024 wide, opens into the Thawed's pocket: round,
  3,584 across under a vault of clear river ice at 2,560, a shore 512 wide all round a meltwater pool 2,560 across
  and **768 deep**, three **ice floes** 512 across and 48 over the water, six icicles hanging from the vault 640 over
  the water (destructibles, 40), a sunk canister on the bed.
- **The fight.** It is frozen in the far wall until the party steps into the pocket. It is a swimmer: it never
  leaves the pool, and it is slower in it than a swimming party (360 against 384). A bite (100) for whoever is at
  the water's edge, on a floe or in the water; a cold spit with a burst of 224 for the shore; and a tail slam: 2 s
  of warning, then 1.5 hits to everyone within 512 who is in its sight. Every 14 s it dives and comes up elsewhere.
  While it is under, arrows and spells still reach it (missiles pass the surface) and a party that dives after it
  fights with blows and spells for as long as its breath lasts. An icicle shot down onto it costs it a tenth of
  its health and stuns it for 4 s (on anything else an icicle does lane W's 40 to 80 within 192). The fight is
  won from the floes; the dive is for the canister afterwards, the first dive lesson on Kore.
- **Engine.** `YS` in the row's Fly cell binds it to the pool's water volume (devdocs/INDOOR_OPEN_SKY.md,
  "Swimming"); hidden (Studio `hidden: true`) until a `step` event on the pocket's threshold; `detonate`; `blink`
  with `every_seconds: 14`. An icicle's `on_destroyed` fires the strike and, if the Thawed is under it,
  `evt.SetMapActorHp` and `evt.TriggerActor` for the stun.
- **Drops.** The graft `mycelial_net` (lane S).

---

## Firstleaf

### The Pale Lady (D04, the Stove house) {#pale-lady}

The first orchid mantis. She stands in a bank of white orchids and is not there until she strikes.

- **Room: as built.** An octagon 3,840 across under a glass dome, ceiling 1,792; four banks of white orchids 768
  across, 1,280 from the centre (lane C asks: destructibles, 400 each).
- **The fight.** She hides in one bank, unseen and untouchable. The bank she is in sways for 3 s: that is the
  tell. Then she lunges (a 0.5 s wind-up, 1,536 units, 115 and paralysis) and fights for about 12 s, bursts into
  petals and is in another bank. Break the bank she hides in and she is thrown out, stunned for 4 s. Each bank
  broken is one hiding place fewer; with none left she cannot vanish. Below a third she is 30 % faster.
- **Engine.** `pale_lady.lua`: `self:leave("petal burst")` (the Invisible bit: no death, nothing to target), a
  timer, `self:runEvent`; the map Lua picks a standing bank, moves her (`evt.SetMapActorPosition`), sways the bank
  (`evt.PlayDecorationClip`) and reveals her (`evt.SetMonsterBit`); a bank's `on_destroyed` reaches the script
  through `evt.TriggerActor`; `charge` for the lunge; `self:setSpeed(1.3)`.
- **Drops.** `pale_ladys_petal` and `mantis_type_seed`.

### The Comb Queen (D05, the Royal cell) {#comb-queen}

She calls the brood each time she loses a third of her health.

- **Room: as built.** A hexagon 4,096 across its flat sides, which face west (the gate) and east, ceiling 1,792; six
  brood cells, one in each wall (lane C asks:
  destructibles, 500 each); a honey ring 512 wide round the wall, where the party wades at half speed.
- **The fight.** She hovers at head height (the wasp body; indoors a flyer stays in sword reach). A sting (130,
  poison), honey globs that burst (256) and Deadly Swarm. At two thirds and at one third of her health every
  standing cell opens: two Brood Pollinators each, and a Soldier for every two cells, so fifteen at most and none
  if the party broke the cells first. The cells are in the wall behind the honey: breaking them means wading, or
  shooting. Below a third she rages. The three smokers are on the dance floor, not here (lane W).
- **Engine.** `comb_queen.lua` `onHealthBelow` 0.667 and 0.334: `self:runEvent`; the map Lua summons at each cell
  not destroyed. `missile_blast`, `frenzy`.
- **Drops.** `royal_jelly_crown` and `queen_type_seed`.

### The Spring Warden (D06, the crown of the First Tree) {#spring-warden}

She fights in a petal storm, and Arborists come down on cables.

- **Room: as built.** A round bough platform 4,608 across under the open sky, ceiling 2,560, a living-wood parapet
  with unseen walls; four cable anchors (lane C asks: destructibles, 500 each). The lamp hangs ahead in the east at
  the party's eye (lane W's crown preset), the deck far below.
- **The fight.** Shears (167) and a lunge with a knock-back of 384. Every 30 s she raises a **petal vortex** for
  12 s: a dome of radius 640 that stops arrows, bolts and spell missiles from outside, while she throws blades out
  of it. Step inside it or wait. At 75 %, 50 % and 25 % two Senior Arborists come down, one on each standing
  cable; a cut anchor brings nobody.
- **Engine.** `spring_warden.lua`: `self:addWard{radius = 640, seconds = 12, visual = {color = blossom}}`,
  `self:setSpell{spell = "Blades"}` while it is up; `onHealthBelow` runs the map event that summons at the standing
  anchors; `charge`. Lane W shows the storm as mist and scrolling shells.
- **Drops.** `heartwood_staff`. Her death sets Spring's Almanac (QBit 121052), which opens the Season Lock.

### The White Hart (marked, the River Meads) {#white-hart}

It leads a herd of twelve along the river.

- **Room: as built.** Round (83, 104.5) lane W keeps a square of 8 by 8 cells flat, with no tree within 1,024 of the
  herd road (68.5, 99.5) to (85, 104.5) to (104.5, 106.5), so that a charge has a lane (the 180 grid of K-33).
- **The fight.** A charge of up to 3,072 with a knock-back of 512, and a light bolt. Its shield (1,500) holds only
  while a Royal Bloomstag of its herd lives within 2,048; there are two. Kill them and the shield cannot return.
  When the shield breaks it vanishes into blossom and stands 768 to 1,536 away. The herd defends it: a hit on any
  of them rouses all thirteen.
- **Engine.** Shield `requires_link`, the Royals' `link`; `charge`; `blink` with `on_shield_break`. No script. A
  pruning sweep that reaches the herd fights it: abilities.md section 6 says who gets what.
- **Drops.** The graft `pollinators_eye` (lane S).

### The Islandback (the Lilymere) {#islandback}

A turtle the size of a hill with a canister on its shell. Not a Directive (its death sets QBit 121072).

- **Room: as built.** The Lilymere is shallow everywhere (the party wades at full speed outdoors).
- **The fight.** Passive until the canister is touched (a click). Then a bite (145), a water jet with a burst of
  256, and a wake: 3 s of warning, then a blast of 896 round it. It is slow (120) and never leaves the water: walk
  out of the lake and the fight is over, and it calms after a minute.
- **Engine.** Hostility by `evt.SetMonsterBit`; `detonate`; `islandback.lua` leash and the calm timer; armour 137
  and 70 physical resistance.
- **Drops.** Lane W's canister on its shell (a level-6 chest). No graft (lane S).

### The Sunbird (D07, the nest; optional, built last) {#sunbird}

The first phoenix. It burns to ash and rises until its nest is doused.

- **Room: as built.** A platform 3,072 across on a column in the dome, 1,536 of air over it, two bridges 640 wide;
  the valve wheel on its own deck, reached by a ladder from the gardens.
- **The fight.** Fire bolts with a burst, Incinerate, Fireball. At a tenth of its health it falls to ash: it cannot
  be hurt, the ash glows for 6 s, then it rises with a ring of fire (1.5 hits to everyone within 768 who can see
  it) at 60 % health. This repeats without end. After the first rising the Lantern says that something in this
  dome is meant to put fires out. With the sprinklers on it cannot rise, is 20 % slower, and dies at the next fall.
- **Engine.** `sunbird.lua`: `onDamaged` at 10 % calls `self:setInvulnerable(true)`, `self:perform` (the Dead
  pose), a 6 s timer, then `self:runEvent`: `evt.SetMapActorHp`, the strike `KRRebirth` through `evt.FireMissile`.
  It never dies before the last time, so there is no XP to farm. The valve sets a map variable; the map Lua tells
  the script (`evt.TriggerActor`).
- **Drops.** `sunbird_plume` and `phoenix_type_seed`.

---

## Lastleaf

### The Miller (D08, the Mill room) {#miller}

Millstone arms, in a room a great sweep turns through.

- **Room: as built.** 3,840 x 3,840, ceiling 1,792; lane W's four-arm sweep, 3,072 across, turns once in 12 s (an
  arm through a member: 50 to 90 and a push of 384); four corner bays 768 deep out of its reach; a **brake lever**
  in the north-east and in the south-west bay (a click stalls the sweep for 20 s; 45 s to reset).
- **The fight.** Blows of 220, Rock Blast, and a slam: 2.5 s of warning, 1.25 hits within 640. The sweep's arms
  pass over the Miller and do not hurt it. While the sweep turns it has a shield of a third of its health that
  refills after 5 s. Pull a brake lever: the sweep stalls for 20 s, the shield drops and cannot refill, and the
  Miller is 30 % slower. Each lever needs 45 s to reset, and the two stand in opposite bays, so using both means
  crossing the room. If the sweep cannot be stopped and started in the build (lane W's W-6), the levers go and the
  shield simply refills after 5 s without damage.
- **Engine.** `miller.lua`: on the lever's event (`evt.TriggerActor`) `self:suspendShield(20)` and
  `self:setSpeed(0.7)`, then back; the sweep through `evt.SpinMover` (lane W's W-6); `detonate`.
- **Drops.** `millers_stone`.

### The Seven-Crowned (D09, the deep cistern) {#seven-crowned}

The first hydra. A head that is cut grows back unless it is burnt.

- **Room: as built.** Round, 4,096 across, ceiling 1,792. A shelf 1,024 wide round the wall under 64 of water,
  with six broken columns for cover and four braziers on the rim. In the middle **the hydra's well**, 2,048 across
  and 768 deep, with a chest on its bed.
- **The fight.** The hydra is a swimmer bound to its well: it holds at the surface with its necks out, bites
  whoever stands on the inner half of the shelf (it reaches about 550 beyond the well's edge) and spits at the
  rest of the room, where the columns are the cover. A melee party fights at the well's edge, inside its reach; a
  party that swims in is among all five heads and cannot use bows. Five living heads and two old burnt stumps:
  seven crowns once. Each fifth of its health is a head. When one falls its crest drops and a 10 s clock starts.
  If 150 fire damage lands on the hydra in that time the stump is sealed for good. If not, the head grows back
  and it regains 20 % of its health (10 % the second time; a head regrows twice at most). It attacks faster the
  more heads it has. **The braziers are fire for every party:** a click on one flings its coals at the hydra,
  wherever it is in the well (150 to 200 fire, 30 s before that brazier burns up again). Spells and burning weapons
  count too. The chest on the well's bed is a 4 s dive: tempting during the fight, free after it.
- **Engine.** `S` in the row's Fly cell binds it to the well's water volume, speed 180; `seven_crowned.lua` with
  `onDamaged` thresholds; the indoor MonsterDamage hook gives the damage type (`RegisterMonsterDamageHook`); the
  brazier is a click event with `evt.FireMissile("Fire", ...)` at `evt.GetMapActorPosition`; `evt.SetMapActorHp`
  for the regrowth; `evt.DetachActorItem` and `evt.AttachActorItem` for the crests (E-6);
  `self:setSpeed(0.6 + 0.08 x heads)`.
- **Drops.** `seventh_crown` and `hydra_type_seed`.

### Old Mould (D10, the Glowcap cathedral) {#old-mould}

A colony. It spreads a carpet that heals it.

- **Room: as built.** 5,120 x 3,584, ceiling 2,304; six cap pillars 512 across; **eight marked spots** on the
  floor, 1,024 apart, where Mould Carpets grow (lane C's row: 460 health, fire at full, weapons at a fifth); a
  mound 1,280 across and 128 high at the east end, on which Old Mould (300 x 620) sits rooted.
- **The fight.** It spits (230, a burst of 256), casts Toxic Cloud and Poison Spray. Three Mould Carpets lie on
  three of the spots at the start and one more grows every 20 s on an empty spot, six alive at most. Each living
  carpet within 2,000 gives it back 1 % of its health every 4 s. At two thirds it calls four Mycoids, at one third
  four Puffcaps. It bursts when it dies. Spore sacs are no weapon here: fungus shrugs off Body damage.
- **Engine.** `old_mould.lua` (timers, `self:summonAt`); the heal is `Hesper.forgeHeal`'s code with a green beam;
  the monster table's `explode`.
- **Drops.** `mouldheart`.

### The First Bull (D11, the pen; optional, built last) {#first-bull}

The first gorgon. Lure it into the pillars.

- **Room: as built.** Round, 3,584 across, ceiling 1,536; four ceramic pillars 384 across, 1,024 from the centre,
  each with 600 hit points and the fault tag (K-25: nothing tagged is unbreakable).
- **The fight.** From the front it takes a fifth of the damage. It charges: 1 s of warning, 3,072 units at 1,500, a
  knock-back of 512. A charge that misses and ends at a pillar breaks it: the roof above comes down on the bull
  (8 % of its health), it is stunned for 5 s and its plates do not protect it for that time. Four pillars, four
  chances; a party standing within 300 of the pillar takes the roof too. Its bellow paralyses on a hit.
- **The party and the pillars.** The party's blows and blasts break a pillar as well (600, about a tenth of the
  Bull's health in damage). The roof still falls on whatever stands within 300, the Bull included, but nothing is
  stunned and its plates stay up: a pillar shot down on a passing Bull buys 8 % and spends a stun. A blast thrown
  beside a pillar can cost one by accident, so the fight asks for aimed blows near the pillars. With no pillar
  left the Bull is still beaten from behind, more slowly: no hard lock.
- **Engine.** `charge` with `stumble_seconds: 2.5`; `first_bull.lua`: `self:setArmoredFront(100, 0.2)`; a missed
  charge at a pillar is seen by `onChargeEnd(self, s, hit)` (E-3, in by K-20); then `self:runEvent`:
  `evt.DestroyDestructible` (a monster cannot break one itself, as lane W notes) and the stun and the armour
  cleared for 5 s. The roof (`KRRoofFall`) is the pillar's own `on_destroyed` event, so it falls the same way
  when the party breaks the pillar.
- **Drops.** `bullhorn` and `bull_type_seed`.

### The Harvest Warden (D12, the Driver's cab) {#harvest-warden}

A scythe-reel arm, and every Tiller in the hangar on its side.

- **Room: as built.** 4,096 x 4,608, ceiling 2,048, its floor level with the last sieve deck and the hangar; two
  gates 1,024 x 768 in its west wall, from the sieve decks and from the hangar, which a Tiller (168 x 246 at most)
  passes with room to spare; windows high in the east wall, sky only, the low gold light across the floor. Six
  Tillers sleep in the hangar's bays, with a **starter coil** on each bay's wall (a destructible, 300).
- **The fight.** The scythe (240, armour-breaking), Shrapmetal and Blades, and the reel sweep: 2 s of warning, 1.5
  hits within 640. At two thirds and at one third two Tillers start and drive in, charging in straight lines; only
  Tillers whose coil is whole can start, so a party that went through the hangar first and broke the coils fights
  the Warden alone. Below a third the engine runs over-speed: the Warden rages for 10 s at a time. The running
  drum and belts outside are lane W's hazards; in the cab there are none.
- **Engine.** `detonate`, `frenzy`; `harvest_warden.lua` `onHealthBelow`: the map Lua wakes two dormant Tillers
  with whole coils (`evt.WakeActor`, `evt.SetActorTarget`).
- **Drops.** `reapers_share`. Its death sets Harvest's Almanac (QBit 121053), which opens the Sun Rail.

### Old Share (marked, the Tiller Yard) {#old-share}

A Tiller three times the size, rusted green, that never left the yard.

- **Room: as built.** Lane W's Tiller Yard: between the rows of bays a clear floor of 5,120 x 4,096 round
  (142.5, 128); eight dead **hulks** in the bays (solid, 512 x 768, 448 tall); four **fuel cells** round the floor
  (deck structures, 150, tagged: outdoor destructibles with W-9, stand-in rows before it); six parked Tillers in
  the north row. Old Share is 380 x 520: it uses no door.
- **The fight.** Its prow turns aside 85 % of what hits it from the front 60 degrees. It turns at 30 degrees a
  second. It charges from as far as 4,096: 1.5 s of warning, up to 5,120 at 1,400, a knock-back of 768. A charge
  that ends against a hulk leaves it stuck for 3 s with its back open. A fuel cell broken beside it (by the
  party's shot, or by its own charge ending on one) burns it for 150 to 300 and drops its prow for 3 s: full
  damage from the front. Four cells, and the blast takes a careless party too (512). At half health two of the six
  parked Tillers start.
- **Engine.** `charge`; tactics traverse; `old_share.lua`: `self:setArmoredFront(60, 0.15)`, the wake call, and
  `onChargeEnd` (E-3): a charge that ends within 300 of a whole fuel cell breaks it (the cell's own event does the
  blast and the stall). It wakes when a party is within 2,000 units (`Kore.partyNear`, K-30).
- **Drops.** `old_shares_coulter` (a machine: no graft).

### The Sire (marked, the Russetwood) {#the-sire}

The first gold dragon, asleep under the leaves. The hardest fight outside Midsummer.

- **Room: as built.** Lane W's hollow, a clearing 12 cells (6,144) across ringed by 24 trunks 256 thick, about 800
  apart: the only cover from its breath.
- **The fight.** It sleeps until it is hit or the party comes within 600, so the party chooses the first blow. It
  stays on the ground (K-7; the body has no flight clip). A bite (260), a fire bolt with a burst of 320, a tail
  sweep (2.5 s of warning, 1.25 hits within 768) and Dragon Breath: it rears and glows for 1.5 s first, and a trunk
  between it and the party stops the breath. Below a third it rages. It resists everything at 60 to 90.
- **Engine.** Dormant until `evt.WakeActor` (a map trigger on distance, or the damage); `the_sire.lua` telegraphs
  the breath as Hesper's `cinder_matriarch.lua` does; `detonate`, `frenzy`, `missile_blast`.
- **Drops.** The graft `heartwood_graft` (lane S).

---

## The Sun Rail and Midsummer

### The Lamplighter (D13, the Lamp approach) {#lamplighter}

It rides the rail beam. Its death puts out the Regard.

- **Room: as built.** 4,608 x 3,840, open, ceiling 2,560; the rail runs down the middle on a beam 256 high with
  three marked **stops** (west, middle, east), the floor clear for 512 beside each; two shutters. **The flare here
  is lane W's** (ruling 6): a 20 s cycle, 3 s of rising glow, then 3 s in which a member outside a shutter's shadow
  takes 40 Light a second. The Lamplighter has no flare of its own.
- **The fight.** A staff (250), a sunbeam after its two-second tell, Light Bolt. After each flare it rides to
  another stop, so which shutter the party can reach in time changes. Its **ward** (2,900) takes nothing while a
  Lamp Mirror feeds it, and the mirrors are next door: the four on the Heliostat array's mounts. A mirror can be
  killed (1,550) or turned with its hand wheel; a turned mirror changes side, fires on the array's guard and feeds
  nothing. A party that dealt with all four on the way in meets a Lamplighter with no ward. A party that did not
  sees four beams come through the gate and goes back. Below a third it rages.
- **What the flare does to monsters:** nothing. It is the Gardeners' own lamp.
- **Engine.** Shield `KoreWard` with `requires_link`; the Lamp Mirrors' `link` at radius 6,000 (Hesper's Throne
  Conduits feed the Hierarch across a ship the same way); a link needs the same side, so a turned mirror stops
  linking (`evt.SetMonsterGroup`, `evt.SetMonsterRelation`); `lamplighter.lua` moves it between stops
  (`evt.SetMapActorPosition` with a streak effect); `frenzy`.
- **Its death** sets QBit 121061 through the kill hook. Lane W's Regard loop on Lastleaf and the flare loop in D13
  read that bit and stop; lane S's Directive Put Out the Eye completes on the same kill.
- **Drops.** `lamplighters_lens`.

### The Husbandman (D14, the bridge) {#husbandman}

The ship's tending mind: a torso and six arms on the tree grown through the bridge. Prune, sow, bloom.

- **Room: as built.** 5,632 x 4,608, ceiling 2,560; the tree off centre, trunk 1,024 across (the Husbandman is the
  tree: 330 x 1,400, rooted); six bloom nodes on the walls (destructibles; lane C asks 900 each, fire at full);
  room for seed pods to land.
- **Prune (100 % to 70 %).** Six-arm sweeps: 3 s of warning, then 1.25 hits to everyone within 1,280 of the trunk.
  The room is 5,632 long: the answer is to be farther out. Thrown shears that curve, Blades. A flight of six
  Pruners every 30 s, twelve alive at most.
- **Sow (70 % to 40 %).** Every 20 s it lobs three **Seed Pods** (310 health), each to where a party member
  stood when it was thrown (its script picks the points and places the pods with `self:summonAt` as the lobs
  land; this is not the Sowers' E-1, which serves an attack's missile). A pod hatches after 6 s into
  Lastleaf stock (a Greenwolf, a Mycoid or a Garden Basilisk) unless it is broken first; six hatched at most. What
  hatches is stock: it goes for the nearer of the party and the Husbandman.
- **Bloom (40 % to 0).** Its **ward** (half its health, takes nothing) rises and it heals 1 % every 4 s for each
  bloom node that still stands. Cut the last node and the ward is down for good. The nodes can be cut at any
  time, so a party that cuts all six before 40 % never sees the ward: the same reward for looking round the room
  as the coils, cells and anchors give elsewhere. Below 15 % it attacks half again as fast.
- **Engine.** `anchored`, `move: Stationary` (Hesper's Hive Queen); `detonate`; `true_aim`; shield `KoreWard`,
  held down by `husbandman.lua` (`self:suspendShield()`) until 40 % and raised only if a node stands
  (`self:restoreShield()`), dropped by the last node's `on_destroyed` (`evt.TriggerActor`), as Hesper's Ward bosses
  are scripted (`conductor.lua`); `onHealthBelow` 0.7, 0.4, 0.15; `self:summonAt`; the heal is the Forgemaster's.
- **Drops.** `husbandmans_shears`.
- **Its death is the finale** (ruling 9). The kill hook sets QBit 121060, the year turned. From then on the
  Gardeners ignore the party (`relations.yml` `until_qbit: 121060`) and go on pruning stock. The Lantern takes the
  helm, cancels the planting, and **turns the lamp down**: the lamp does not move and does not cross the sky; it
  dims in its dock at dusk and brightens at dawn (lane W's W-2). The words are lane S's (`directives.yml`).
