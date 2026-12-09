# Kore: difficulty from the Rind to Midsummer

Baseline, lane C, 2026-12-04. The rule is one sentence: **Kore uses Hesper's formulas and curves unchanged and
puts its maps on the same levels as Hesper's.** A party that can play one planet can play the other, in either
order (K-3). All numbers below come from `tools/derive.py` (ROWS.md, TOTALS.md, maw_balance.yml).

## 1. The formulas (Hesper's, from its `world/source/monsters.yml` and `tools/build_world.py`)

- Health = L x L / 10 + 3 L, rounded to 10 (to 50 from 1,000). This is MM6-MM8's own rule (Great Wyrm L100: 1,300).
- Experience = L x (L + 10).
- Armour class, average damage of one hit, resistances and recovery are read from four curves by level. Lane KB of
  Hesper made them from MM6-MM8's strongest monsters: at L90 a hit of 85 is MM's top quarter, at L125 a hit of 210
  is 1.5 times a Blood Titan's (2D20+120, 141), at L160 a hit of 280 is twice it.
- A boss has 2 to 4 times the health of its region's elite.

Kore adds two multipliers for bodies that come in numbers: `hp_x` and `damage_x` below 1 on Pruners, pollinators,
damselflies, seedlights, gleaners and Misters (0.5 to 0.8), and `hp_x` above 1 on the big slow ones (treants,
hydras, furrowbacks, Culls, Tillers: 1.2 to 1.5). A second attack does 0.7 of the first, as on Hesper. A spell's
skill is chosen so that its average matches the row's hit (Hesper's method: its Sin-Harvester's Fire Bolt at skill
94 averages 188, the curve's value at L120); area spells sit at about 0.6 of it.

## 2. The curve, map against map

| | Kore | Levels | A hit | Health of a common body | Bosses | Hesper | Levels | Bosses |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 1 | The Rind, D01-D03 | 30-75 | 26-65 | 140-790 | 85-110: 1,250 to 2,350 (+1,175 shield) | Kreegfall's lowlands, D01-D03 | 30-85 | 90-100: 1,200 to 2,100 (+2,500) |
| 2 | Firstleaf, D04-D07 | 45-92 | 30-91 | 170-1,400 | 100-120: 2,450 to 3,550 | Kreegfall's Creepmire, D04-D07 | 50-95 | 80-120: 1,750 to 3,550 |
| 3 | Lastleaf, D08-D12 | 100-125 | 69-210 | 650-2,850 | 125-150: 4,500 to 7,750 | Vharakesh, D08-D12 | 95-125 | 115-140: 3,100 to 5,800 |
| 4 | The Sun Rail, Midsummer | 105-125 | 80-210 | 780-1,950 | 145 and 160: 5,800 (+2,900) and 7,750 (+3,875) | The Hive-Ship, the Brood Throne | 110-125 | 145 and 160: 5,800 (+2,775) and 7,750 (+3,875) |

The one row that is not parallel is the Sire (L150, 7,750 health, resistances 60 to 90): a marked hunt harder than
anything on Hesper but its Queen. It is optional, it is asleep, and it pays 250k.

**What a hit means.** A party that has just finished MM7 or MM8 has roughly 400 to 700 health a member, after MM6
more (an estimate; slice 5 measures it with real saves). A Rind hit takes a twentieth of that; a Lastleaf elite's takes a third, as a Crown elite's does on Hesper.
That is the same contract Hesper made, and it is why the first map is gentle: it has to take a party from "finished
a campaign" toward level 100.

**Experience on the way** (second pass, ruling 8; the table is in TOTALS.md, written by the tool).

- Kill XP standing on Kore (revision 2): 12.55 M (the Rind 0.36 M, Firstleaf 1.24 M, Lastleaf 3.53 M, the fourteen
  dungeons 7.42 M), 0.44 M more in fixtures that pay when broken (the banks), and at most 1.41 M in budgets (sweeps
  and bank young). The Rind's move indoors and the 41 ambushes changed the total by less than one part in a
  hundred: ambush occupants are the rooms' own monsters, started out of sight.
- Kill XP standing on Hesper, by the same rule and the same tool (`tools/hesper_xp.py`): 18.80 M in fights (the
  two outdoor maps 5.99 M, the fourteen dungeons 12.81 M) and 1.32 M in fixtures (pods, eggs, hearts, columns).
  **Lane S's estimate of Hesper's dungeons, 13.41 M, holds:** it is the fights plus the fixtures there.
- Kore's rooms are bigger and its groups fewer (K-9), so it holds about two thirds of Hesper's kill XP overall:
  about level on the first two stages, four fifths on Lastleaf's, and under a third in the last two dungeons.
  Lane S's Directives carry the difference: 6.65 M on Kore against 5.25 M on Hesper (`systems/directives.yml`;
  the concept's 2.5 M is superseded).
- For one member of a party of four (kills are shared, a Directive pays each member), with fixtures counted on
  both planets and half of Kore's budgets: **Hesper 10.28 M, Kore 10.07 M, 98 %.** By stage: 95 %, 98 %, 97 %,
  100 %. Inside a tenth, as ruling 8 asks. Lane S's own table says 99 %; the point between them is the fixtures,
  which lane S counted in Hesper's dungeons only.

## 3. Where the difficulty comes from, map by map

| Map | What makes it hard | What makes it fair |
| --- | --- | --- |
| The Rind | Space: long walks between fights; ambushes off the track; the first three-way | Few enemies, light bodies, the track is safe, nothing shoots from the air |
| Firstleaf | Numbers: swarms (pollinators in fives, flights of six), herds that answer a hit together, sweeps on a clock | Swarm bodies have 60 to 70 % health; herds can be walked round; the two sides thin each other |
| Lastleaf | Open ground: Tiller charges, the Regard, Heliostat beams, a pack faster than a run | Every one of these has a tell of 1 s or more and a way out (step aside, leave the circle, close in, Fleet Foot); the wood has none of the machines |
| The Sun Rail | Light: the flare cycle and beams from several mirrors | Shutters; mirrors can be turned |
| Midsummer | Everything at once, in phases | Room to step out of the sweeps; pods and bloom nodes can be broken |

**No Fly.** Hesper let a party fly over Kreegfall. On Kore every outdoor fight is met on foot, so the rules in
abilities.md section 1 apply: melee flyers come down, one weak flyer shoots, shooters are slow, and only four
light families are faster than a run. Fleet Foot (the spell Fly becomes on Kore) is the party's answer to all four.

## 4. Bolster: a party that comes after Hesper

Every Kore map gets a `LowerToEqual` row in `bolster_maps.txt` with spells and summons on, exactly Hesper's default
(`hesper_hive/world/source/maps.yml` `defaults.bolster`). A monster below the party's level is raised to it; a
monster above is left. So a level-140 party fresh from the Hive Queen meets level-140 Pruners on the Rind, and a
level-60 party meets them at 35. This is what K-3 asks for, and it needs nothing new.

## 5. MAW

MAW sizes monsters from each map's band, not from the table's levels (`devdocs/maw/BALANCE_MODEL.md`; Hesper's
`maw_balance.yml`). Kore uses Hesper's rule: each native family's B level gives X = 105 + 0.6 x (B - 40); a map's
band is the low, middle and high X of its three spawn slots; the Beyond Madness level is five times the high.
`maw_balance.yml` in this folder is that file, written by `tools/derive.py`.

| Kore map | Band | Hesper map | Band |
| --- | --- | --- | --- |
| The Rind | 106, 111, 114 | Cinder Reach | 105, 114, 117 |
| D01-D03 | 106-114 | D01-D03 | 105-123 |
| Firstleaf | 117, 120, 124 | Kreegfall | 114, 117, 120 |
| D04-D07 | 117-129 | D04-D07 | 117-120 |
| Lastleaf | 146, 146, 148 | Vharakesh | 147, 148, 148 |
| D08-D12 | 146-151 | D08-D12 | 144-150 |
| D13, D14 | 146, 150, 150 | D13, D14 | 146-148 |

What else MAW needs, each as Hesper did it:

- **Bosses.** `bosses:` lists each boss row's `hp_x`; MAW sizes the boss from its map's band times that
  (Hesper's DECISIONS H-86). Shields given as `shield_fraction` follow the health MAW gives (`monsterShieldPool`).
- **Scripted strikes** (rebirth ring, icicles, roof fall, spore sacs, and lane W's Regard) take MAW's monster-damage
  factor for the map, as Hesper's meteors do (`regard.damage_factor: 1.0` until tuned).
- **The modifiers** `charge`, `detonate`, `frenzy` use the monster's own hit, so they scale with MAW by themselves.
- **Night buffs.** MAW gives monsters night bonuses by the clock; under K-2 the decks have no night until the
  ending. Lane W's ruling on "day by the sky a map shows" covers it; nothing here depends on the hour.
- **Open point for slice 5** (balance): Hesper's first bands were lowered and raised again after play (its
  changelog versions 3 and 4). Kore's bands are the formula's first answer and want the same test: a level-280 MAW
  party should need more than 5 s for a Lastleaf elite.

## 6. What to test first (for slice 1 and slice 5)

1. A finished MM7 party (about level 55 to 65) on the Rind: does a Pruner flight die to one Fireball, and does the
   Hatch Warden's twin shield read?
2. The same party against the Pale Lady (L100, 2,950, paralysis): the first real wall. Hesper's equal is the Brood
   Mother (L100, 2,350).
3. A three-way at the First Tree with the party watching from 3,000 units: do the sides hold on each other?
4. A Greenwolf pack against a running party with and without Fleet Foot.
5. MAW, the same four.

## 7. Revision 2: what the four changes do to difficulty

| Change | Harder | Fairer |
| --- | --- | --- |
| The Rind indoors (K-11) | Courts are fights of their own: a party cannot walk round one at a distance as on open ice | Monsters notice by sight through arches, so one court at a time. Indoors every flyer stays in sword reach. The cleared lanes are safe; the first rooms are quiet |
| Ambushes (K-14) | 211 monsters, a seventh of the planet, start out of sight and arrive beside the party | Each kind has one tell; the first of each kind is the weakest (six Pruners of 140 health in the Lock); a wall with hit points can be broken first for three free seconds; none seals the way back; several can be cancelled |
| Water (K-13) | Under water the party has no bows and 15 s of breath; the Seven-Crowned and the Thawed own their pools | Nothing in water outswims the party; swimmers cannot leave their pool; walkers crawl on the bed; the main way spends breath once, for 4 s; a valve kills what swims |
| Breakables (K-12) | Nothing | The party breaks, monsters never do: every breakable is the party's tool. Hazards that kill pay no XP, so the easy way has its price |

MAW: ambush occupants are ordinary rows of their map's band, so they scale with it. Drowning is a share of maximum
health and needs no MAW number. The Sunken Terraces' band rises from 146-148 to 146-150 because its spawn slot is
now hydras (B 115) instead of koi (B 112).

## 8. Rulings K-15 to K-30: what they do to difficulty

| Ruling | Harder | Fairer |
| --- | --- | --- |
| K-25: every breakable is tagged and has hit points | The Bull's pillars (600) can be lost to the party's own blasts: four stuns at most | Slabs (150), plates and blisters (100) can be broken first: any drop or hatch may be sprung from the door for three free seconds. Six Rime Walkers under the Antenna Field become six fights of one |
| K-15: hives, pods and posts ignore spells | A party without a bow or a blaster cannot drop a hung hive or pod (they hang 512 up); a mage cannot break a sensor post with a spell | One Armageddon cannot park every Tiller lane and loose 32 pollinators. Posts stand on the ground, in a staff's reach. Hives and pods are tools, never a lock |
| K-19: the drop's second form | Nothing: the same bodies fall from the same slab | - |
| K-20: dormant bodies stand in view | Nothing | The Byre's bulls and Midsummer's Deep Tiller are seen and counted before the lever |
| K-24: turn-based mode | Breath is nine turns; a fight under water leaves about six | Three free seconds are two whole turns; every wind-up lasts until the monster's next turn; clock tells are never shorter in turns than in seconds |

### MAW, both planets by MAW's own formulas (K-29)

`tools/derive.py` now carries MAW's formulas (the engine's, ported: `MawMonsterLevels.cpp`, `MawMonsterRules.cpp`,
`MawExperienceRules.cpp`, the balance model's health curve) and computes Kore from `maw_balance.yml` and Hesper
from its installed balance file. TOTALS.md has the tables for three settings. The gap is what one member of five
earns in a stage (kills as MAW pays them, first clearings, Directives), Kore over Hesper, less one.

| Stage | Free progression, no banks | Free, 100 levels banked | Horizontal | Monsters' health (the work) |
| --- | --- | --- | --- | --- |
| 1. The Rind, D01-D03 | +4 % | +7 % | 0 % | -4 to -11 % |
| 2. Firstleaf, D04-D07 | -1 % | -1 % | +2 % | +2 to +9 % |
| 3. Lastleaf, D08-D12 | +3 % | +5 % | -7 % | -17 to -19 % |
| 4. The Sun Rail, Midsummer | **+24 %** | **+32 %** | **-20 %** | **-68 %** |
| All | +6 % | +9 % | -7 % | -21 to -27 % |

- **Stages 1 to 3 are within a tenth** in every setting. Mean monster levels agree within 5 % (one band rule).
- **Stage 4 is over a tenth, both ways.** Kore's last two dungeons hold 104 bodies against Hesper's 360 and pay
  in Directives (1.90 M against 0.90 M). MAW pays a kill by the monster's level and health, not by its table
  experience, so the stage tips toward Kore where kills are cheap (free progression) and toward Hesper where they
  are dear (horizontal, monsters near level 340). Under Standard rules the same stage is even.
- **What corrects it, in MAW's own file, in slice 5.** A map's `density` and `band` move kills and clearings:
  a density of 2.0 on D13 and D14 brings the horizontal gap from -20 % to about +3 % and widens the free gap
  from +24 % to about +40 %. The other lever is a Directive factor for MAW in the same file, read by the
  Directive Lua as Hesper's Lua reads its meteor factor: 0.8 on stage 4's Directives brings free progression to
  about +3 % and horizontal to about -30 %. So no one number closes both settings: slice 5 decides which setting
  MAW's Kore is balanced for (free progression is the ruleset's default, `RulesetOptions.h`). The Standard
  Directive numbers do not change (K-29).
- **Kills alone are a fifth to a quarter lower on Kore** (-21 to -24 %): fewer, larger fights, as under Standard
  rules, made up by Directives.
- **What MAW does not read.** A row's `hp_x` and `xp_x`: MAW gives each family the health of its B row's level and
  pays by level. Kore's light bodies (Pruners, pollinators, seedlights at 60 to 70 % health) are whole monsters
  under MAW, as Hesper's are; young and pods that pay nothing or a quarter under Standard rules pay by their
  level and health. Fixtures were the bad case: a hung hive of 60 hit points would have had about 700. Since
  K-15 each fixture and bank has a `bosses` multiplier in `maw_balance.yml` that keeps its share (a hive 0.15 of
  a monster of its level, a bank 3), and all of them are in `completion_exclude`.
- **Left out of the desk check:** sweeps, bank young and summons (the budgets), MAW's extra 500 experience a
  banked level on each Directive (the same on both planets for the same number of Directives), and MAW's own
  density by difficulty.

