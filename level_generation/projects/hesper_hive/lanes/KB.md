# Lane KB: monster balance (HP, damage, AC, resistances; MAW)

Owner: a Claude agent of the map-2 program (MAP2_PLAN.md). Scope: Hesper's monster curves and stat fields in
`world/source/monsters.yml` and their generation in `world/tools/build_world.py`; the MAW comparison. The user
(2026-11-25): "make the damage scaling of the monsters and hp scaling of the monsters make a bit more sense. like lets
assume its endgame after mm6/7/8 - get the strongest mobs from mm6/7/8 [...] extrapolate (and round hp) [...] bosses
being 2-3x more hp than the 'elite' monsters is fine. the damage - strongest there stronger like 1.5-2x than strongest
in mmmerge mm6-mm8 = OK I guess. but like check that. MAW should then scale on its own (like this world should be harder
than land of the giants or lincoln or hive)."

Work files: `output/hesper_hive/KB/` (`tools/table.py` before/after rows, `hesper_rows.md` the full table,
`tools/maw_compare.py`, `tools/spell_skills.py`, `tools/apply_monsters_edits.py` the exact monsters.yml edits,
`tools/old_tables.py` + `root_before/` the pre-KB tables on a scratch root, `make_fights.py`, `parse_fights.py`,
`run.sh`, logs in `runs/`).

## State

2026-11-25: curves and rows applied, root rebuilt (build.py), fights and the slice route run. Open: the MAW bands (a
proposal), MAW bosses, boss shields (Requests).

## 1. Measured: MM6-MM8's top band (merged engine table, MMerge rows 1-652)

MMerge gives every MM6-MM8 row HP = L^2/10 + 3L exactly (L100 1300, L125 1937). Per level band (all rows, median / top
quarter / max): damage per hit L81-90 63/68/80, L91-100 80/90/141; AC L81-90 100, L91-100 80-100; elemental resistances
L91-100 median 70 (top quarter 90), physical median 70 (top quarter 90); L81-90 40-60 and 50.

| Game | Monster | L | HP | AC | Attack (avg) | Spell (avg) | Resist (fire air water earth mind spirit body light dark phys) |
| --- | --- | --: | --: | --: | --- | --- | --- |
| MM6 | Supreme Titan | 95 | 1187 | 80 | 2D20+120 (141) | Psychic Shock M25 (174) | 80 Imm 80 80 Imm 80 80 80 80 80 |
| MM6 | Gold Dragon | 100 | 1300 | 100 | 16D8 (72) | | 90 all, mind/spirit/body Imm |
| MM6 | Demon Queen | 100 | 1300 | 40 | 2D8+20 (29) | Incinerate M14 (127) | Imm 50 50 50 Imm Imm Imm 50 50 50 |
| MM6 | Devil King (Hive) | 70 | 700 | 45 | 2D8+20 (29), 5D8 fire | Incinerate M14 (127) | Imm 50 50 50 Imm Imm Imm Imm Imm 50 |
| MM6 | Terminator Unit | 90 | 1080 | 100 | 20D5+20 (80) | | 60, mind/spirit Imm, phys 50 |
| MM7 | Blood Titan | 95 | 1187 | 80 | 2D20+120 (141) | Psychic Shock G16 (116) | 80 Imm 80 80 Imm 15 80 30 30 80 |
| MM7 | Red Dragon | 100 | 1300 | 100 | 16D8 (72) | | Imm 70 70 70 70 15 Imm 30 30 70 |
| MM7 | Mega-Dragon | 100 | 1300 | 100 | 20D8 (90) | | as Red Dragon |
| MM7 | Assassin Droid (Lincoln) | 90 | 1080 | 100 | 20D5+20 (80) | | 60 30 30 60 Imm Imm Imm 25 25 50 |
| MM7 | Devil Captain (Colony Zod) | 70 | 700 | 45 | 2D6+20 (27) | Incinerate M12 (111) | Imm 40 40 40 Imm 25 40 40 40 40 |
| MM8 | Ruby Dragon | 125 | 1937 | 100 | 16D8 (72) + 16D8 (50 %) | | 30 all, light/dark 20, phys 40 |
| MM8 | Great Wyrm | 100 | 1300 | 100 | 16D8 (72) | | 45 all, phys 30 |
| MM8 | Crystal Guardian | 100 | 1300 | 0 | 25D4 (62) + 25D4 (55 %) | | 30 all, phys 0 |
| MM8 | Plane Overlord | 90 | 1080 | 100 | 10D8+20 (65) | Paralyze | 30 all, phys 0 |

The hardest hitter is the Titan C (Blood/Supreme, 141 a hit; Psychic Shock up to 174); the bosses are ordinary rows of
their level (Demon Queen 1300 HP, 1.9x a Devil King).

Hesper before KB (all rows in `output/hesper_hive/KB/hesper_rows.md`): regular HP already MM's rule, but damage 24-104
a hit (L160's Queen 104 < a Blood Titan's 141), physical resistance 0-30 at every level, resistances 50-60 at L100-160;
bosses 4-10x their own level's HP (Hive Queen 30,400 = 23 Demon Queens; Hierarch 20,300; Sin-Harvester 14,400).

## 2. The new curves (applied)

- **HP**: MM's rule L^2/10 + 3L (its extrapolation lands on MM8's L125 Ruby Dragon), rounded to 10, to 50 from 1,000.
- **Bosses**: hp_x (2-4) x their elite's HP, the elite being the family's top spawn tier (A-C), or `elite_level` for a
  placed-only family (Queen 125, the Crown's elites; Gullet Maw 75, D06's). build_world.py refuses a boss outside 2-4.
  2 = mini-boss, 2.5 = dungeon boss, 3 = major boss, 4 = only the Hive Queen.
- **Damage per hit** (curve `damage`): L30 26, 50 42, 70 58, 90 85, 100 115, 110 145, 125 210 (1.5x the Blood Titan),
  145 250, 160 280 (2x). At or above MM's top quarter in every band.
- **AC**: L30 25, 50 40, 70 60, 90 80, 100 90, 125 110, 145 125, 160 135.
- **Resistances**: elemental base L30 15 ... 90 45, 100 55, 125 65, 145 72, 160 75; new **physical** base
  (`phys_base`) L30 5, 50 10, 70 20, 90 30, 100 35, 125 45, 145 50, 160 55; themes: Kreegan phys +10, Ancient +20,
  hellbeasts the base. Fire immunity of the hive (K10, H-37) unchanged; pods, eggs, ganglia, hearts keep phys 0.
- **Spells**: skills raised (never lowered) so a single-target bolt does about the row's melee curve, a Fireball 0.6x,
  a Meteor Shower rock 0.3x (`tools/spell_skills.py`); Dragon Breath kept (260/312).

| Level | 30 | 50 | 70 | 90 | 100 | 110 | 125 | 145 | 160 |
| --- | --: | --: | --: | --: | --: | --: | --: | --: | --: |
| HP | 180 | 400 | 700 | 1100 | 1300 | 1550 | 1950 | 2550 | 3050 |
| damage before | 24 | 39 | 51 | 65 | 72 | 77 | 85 | 95 | 104 |
| damage after | 26 | 42 | 58 | 85 | 115 | 145 | 210 | 250 | 280 |
| AC before / after | 22/25 | 36/40 | 52/60 | 71/80 | 80/90 | 88/98 | 100/110 | 112/125 | 120/135 |
| resist before / after | 15/15 | 25/25 | 35/35 | 45/45 | 48/55 | 50/59 | 50/65 | 55/72 | 60/75 |
| phys (Kreegan) before / after | 20/15 | 20/20 | 20/30 | 20/40 | 20/45 | 20/49 | 20/55 | 20/60 | 20/65 |

Bosses, HP before -> after (elite HP x hp_x): Vharg 4320 -> 1950 (790 x 2.5), Three-Jaws 6500 -> 2100 (700 x 3),
Ashjaw 4750 -> 1750, Crucible Mother 5400 -> 1200 (Crucible Imp 400 x 3), High Pyre 9240 -> 2650, Custodian 6500 -> 2950,
The Brood Mother 6500 -> 2350, The Swollen 3520 -> 1950, Gullet Maw 8505 -> 2350, Ossuary Tyrant 9240 -> 2950,
Sin-Harvester 14400 -> 3550 (Pit Tyrant 1200 x 3), Forgemaster 14560 -> 5400, Vreth 9688 -> 4850, Hierarch 20300 ->
5550, Conductor 13365 -> 4650, Ssekh 10400 -> 3700, Mraal 13365 -> 4650, Xith 11900 -> 4650, Gatekeeper 13365 -> 4650,
Cinder Matriarch 19040 -> 5800, Ruin Warden 6670 -> 3100, **Hive Queen 30400 -> 7750** (4 x 1940). Link objects kept
below their bosses: Queen's Egg Sac 6160 -> 3100, Throne Conduit 4620 -> 3100, Ganglion 2100 -> 1400; placed D tiers
Brood Mother 2932 -> 1950, Elder Brood Mother 5812 -> 3900. Energy shields (Ward 3000-6000) unchanged.

## 3. MAW

MAW ignores the table's HP and dice (only A/C-to-B HP ratios and attack 2 / attack 1 survive): HP and damage come from
its expected character at the row's resolved level, and the level from the map's band
(devdocs/maw/BALANCE_MODEL.md 6-7). Hesper's MAW balance file has no `maps`, so every Hesper map reads band {1, 1, 1}:
its natives resolve to **level 5 in horizontal progression** and to about the party's own level in free progression,
non-natives to about half their level. Hesper under MAW today is far easier than the Hive. Horizontal, MAW difficulty,
5 members (`tools/maw_compare.py`, golden CSV): Land of the Giants natives L178-198 (HP 3.4k-4.5k), Colony Zod 204
(4.8k), the Hive 206-226 (4.9k-6.4k), the Lincoln 241 (7.7k).

Applied 2026-11-25 (orchestrator's decision; `world/source/maw_balance.yml` version 2, `maps`, madness level 5x the
band's high). As proposed:

Proposal (Hesper's MAW file `world/source/maw_balance.yml` -> rulesets/maw/worlds/hesper/balance.yml):
`maps:` bands from each map's natives, X = 105 + 0.6 (B level - 40): map 1 [105-123], e.g. Kreegfall [114, 117, 120]
(horizontal L 280-287, HP 12k-13k = 1.6x the Lincoln), D01 [105, 111, 117], D03 [117, 120, 123]; map 2 [144-150], e.g.
Vharakesh [147, 148, 148] (L 360, HP 26k = 3.4x the Lincoln), D14 [146, 147, 148]; madness levels above the Hive's 500
(map 1 510-560, map 2 600-700). Full list in `tools/maw_compare.py`'s output.

Hesper's bosses under MAW: a boss row is its own family's B row, so MAW gives it a plain monster's HP at its level (hp_x
not read; only MAW's own random bosses get 2.5-7.5x). With the bands above the Queen comes out at 1.03x the C natives
of D14, the Hierarch 0.86x, the Sin-Harvester 0.89x. Making them 2-3x needs engine work (e.g. a `bosses: {row:
health_mult}` key in a world balance file read by MawMonsterRules); not done.

## 4. Fights (headless, Standard rules)

`output/hesper_hive/KB/scenarios/fights_<party>.yml` (make_fights.py) on Cinder Reach's Gate Mesa: each member makes 40
real attacks on the target (healed after each; party DPS = applied damage / recovery, misses included), then one copy
hits the party in four 3-second windows from full health. "Before" ran on `KB/root_before` (the pre-KB tables rebuilt by
`tools/old_tables.py`, checked identical to the old root's), "after" on the root; binary `KB/bin` (V-W's 20:36 snapshot).
Parties: the finished MM6 party (L60, 1,599 HP) and the same four at L100, stats +40, every skill 20 at its own mastery
(2,783 HP; no endgame save exists in output/hesper_hive). One target each, so a pack of three dies 3x as fast and kills
3x as fast. `parse_fights.py` gives, as seconds to kill it / seconds for it to kill the party:

| Target | L60 before | L60 after | L100 before | L100 after |
| --- | --- | --- | --- | --- |
| Pit Tyrant (Kreegfall elite, L95) | 15 / 59 | 19 / 34 | 7 / 73 | 9 / 90 |
| Sin-Harvester (map-1 boss, L120) | 179 / 44 | 60 / 18 | 94 / 64 | 31 / 33 |
| Crown Harrower (map-2 elite, L125) | 28 / 47 | 45 / 17 | 13 / 76 | 16 / 26 |
| Huntmaster Vreth (map-2 boss, L125) | 119 / 35 | 101 / 12 | 61 / 69 | 48 / 30 |

Logs: `output/hesper_hive/KB/runs/fights_{l60,endgame}.{before,after}.log`. Bosses now die in 0.5-1 minute instead
of 1.5-3, and hit back 2-2.5x as hard; the L60 party is outmatched on map 2 (as its levels say), the L100 party wins
one-on-one but a Crown pack of three would kill it in about 9 s unless it kites, heals or uses Hesper's tools. The
physical resistance costs the party 15-25 % of its damage (hit rate and DPS columns in the logs).

`tests/slice_route.yml` passes after the change (`KB/runs/slice_route.after.log`, the KI 20:57 binary and KC's
19:19 finished-MM6 save: the W save from 2026-11-24 lacks gear the route now asserts, and the V-W 20:36 binary lacks
`evt.CreditImplantKills`, which D01's Lua calls; neither is a KB change).

## 5. Exactly what changed

`world/source/monsters.yml` (55 lines; `output/hesper_hive/KB/tools/apply_monsters_edits.py` lists every old -> new
text): the header's numbers comment; `curves` ac, damage, resist_base and new phys_base (comment line by lane KB);
themes kreegan phys 20 -> '+10', hellbeast phys 10 removed, ancient phys 30 -> '+20'; boss hp_x: vharg 4 -> 2.5,
three_jaws 5 -> 3, ashjaw 4 -> 2.5, crucible_mother 5 -> 3, high_pyre 6 -> 3, custodian 5 -> 3, brood_mother 5 -> 3,
swollen 4 -> 2.5, gullet_maw 6 -> 3 + elite_level 75, ossuary_tyrant 6 -> 2.5, sin_harvester 8 -> 3, forgemaster 7 -> 3,
vreth 5 -> 2.5, hierarch 8 -> 3, conductor 6 -> 2.5, ssekh 5 -> 2, mraal 6 -> 2.5, xith 5 -> 2.5, gatekeeper 6 -> 2.5,
cinder_matriarch 8 -> 3, hive_queen 10 -> 4 + elite_level 125, ruin_warden 4 -> 2; tiers' hp_x: Brood Mother D 3 -> 2,
Elder Brood Mother D 3 -> 2, Queen's Egg Sac 4 -> 2, Throne Conduit 3 -> 2, Ganglion 3 -> 2; spell skills: Drudge Fire
Bolt 10 -> 19, Crucible Imp 10 -> 21, Vharg Fireball 14 -> 15 and Meteor 14 -> 18, Crucible Mother Fireball 14 -> 15, High
Pyre 20/20 -> 25/36, Custodian Light Bolt 16 -> 46, Sin-Harvester Fire Bolt 16 -> 94, Hierarch 24/24 -> 43/56, Conductor
Lightning 22 -> 51, Gatekeeper Fireball 22 -> 39, Queen Acid Burst 30 -> 54 and Meteor 30 -> 76, Crown Overseer 16/16 ->
26/38, Overseer Prime 18/18 -> 34/51, Forge Imp 14 -> 66, Slag Imp 16 -> 77, Brimstone Magog 16 -> 21, Crown Zealot 18/18
-> 25/36, Pyre Exarch 20/20 -> 31/46, Ruin Warden Light Bolt 18 -> 67. xp_x, levels, everything else unchanged.

`world/tools/build_world.py`: `level_hp`, `clean_hp`, `BOSS_HP_X`; `add_row` HP (rounded; bosses from the elite);
`resist_cells` (phys from `phys_base`, '+N' on phys adds to it); `build_monsters` sets each boss's `elite_level` (the
family's top A-C tier unless given; a placed-only family's boss must give it).

`tests/prepared_party_combat.yml`: the pod's asserted HP 1620 -> 1600 (rounding).

## H-86 (built 2026-11-25)

- MAW bosses: `bosses: {row: hp_x}` in Hesper's MAW balance file, written by build_world.py (`maw_balance_text`, a
  generated block after its marker line); `MawMapLevels::bossHealthMultiplier`, applied in
  `MawMonsterRules::resolveMonsterByRules` on the actor's first resolve (empty facts) to
  `ActorRulesetFacts::bossHealthMultiplier`. Doc: devdocs/maw/MM9_SUPPORT.md "A world's placed bosses".
- Ward shields: `shield_fraction` in shields.yml (`MonsterShieldProfile::poolFraction`, `monsterShieldPool`,
  `regenerateMonsterShield(..., pool)`); `GameplayActorShields` keeps a per-actor pool from `ActorFacts::maxHp` (outdoor
  `MapActorState::maxHp`, indoor the bolster result's maxHp) and keeps the share when it changes. monsters.yml: High
  Pyre and Ossuary Tyrant 0.33; Gullet Maw, Hierarch, Conductor, Hive Queen 0.5 (build_world writes `shield` as that
  share of the table HP). Doc: devdocs/ENERGY_SHIELDS_AND_RELATIONS.md.
- Tests: tests/MawMonsterLevelTests.cpp "a world's MAW balance names its placed bosses' health multipliers",
  tests/EnergyShieldTests.cpp "a shield_fraction pool is a share of the actor's live maximum HP ...": pass in
  build-hesper (with 384 MAW/shield cases). Binary snapshot `output/hesper_hive/KB/bin_h86/openyamm`.

## MAW fights (2026-11-25, binary KB/bin_h86, MAW difficulty, horizontal)

Seconds to kill one / for it to kill the party (`KB/runs/fights_maw_late.h86.log`, MAW's test party "late": L100,
Grandmaster, ancient gear, 17,407 HP): Hive Devil Warrior (7,630 HP) 8 / 23; Lincoln Assassin Droid (11,830) 10 / 15;
Kreegfall Kreegan Overseer (18,180) 17 / 14; Crown Harrower on D11 (32,250) 28 / 5. Map 1 is harder than the Hive and
the Lincoln and beatable one at a time by a late MAW party; map 2 needs a stronger one (as its band says).
Bosses under MAW with H-86 (`KB/runs/fights_bosses_maw.h86.log`, the KB L100 party): Sin-Harvester 40,570 HP (2.2x the
Overseer), Vreth 50,350 (1.6x the Crown Harrower, which MAW's C-tier ratio already raises), the High Pyre 32,520 with
its Ward raised; Standard unchanged (`fights_bosses_std.h86.log`: Sin-Harvester 3,550, Vreth 4,850).

## H-88 sign-off (2026-11-25)

MAW's `endgame` test party (L200, legendary) and a level-280 copy (stage `kb_l280` in the scratch root
`output/hesper_hive/KB/root_l280`, whose engine package is a hard-link copy with only test_parties.yml replaced),
MAW difficulty, horizontal; seconds to kill one / for it to kill the party. Map 2 at 135-141
(`KB/runs/maw_signoff_{endgame,kb_l280}.h88.log`):

| Target | HP | L200 | L280 |
| --- | --: | --- | --- |
| Hive Devil Warrior | 7,630 | 2.7 / 94 | ~2 / 243 |
| Lincoln Assassin Droid | 11,830 | 3.2 / 31 | ~3 / 99 |
| Kreegfall Overseer | 18,180 | 4.7 / 31 | ~5 / 108 |
| Crown Harrower (D11) | 26,110 | 7.4 / 21 | ~5 / 37 |
| Huntmaster Vreth (D11) | 45,670 | 10.3 / 38 | 7.3 / 87 |

(L280 kill times from the attacks each member needed to kill its own copy, at its recovery.) The L280 party killed a
Crown elite in about 5 s, under H-88's 20 s, so map 2 went back to 144-150 (balance version 4, root rebuilt). The
re-run at 144-150 (`KB/runs/maw_signoff_{endgame,kb_l280}.h88c.log`, binary KB/bin_latest; the `.stale135` logs
ran on a scratch root still holding the 135-141 file):

| Target | HP | L200 | L280 |
| --- | --: | --- | --- |
| Hive Devil Warrior | 7,630 | 2.6 / 41 | ~2.3 / 203 |
| Lincoln Assassin Droid | 11,830 | 2.6 / 25 | ~3 / 115 |
| Kreegfall Overseer | 18,180 | 4.6 / 24 | ~4.4 / 78 |
| Crown Harrower (D11) | 32,250 | 8.3 / 12.3 | ~7 / 33 |
| Huntmaster Vreth (D11) | 50,350 | 10.3 / 28 | 6.7 / 80 |

A Crown elite takes 12.3 s to kill the L200 party (H-88's floor met). The L280 party still kills one in about 7 s,
so the 20 s bar is not met by any band in 135-150; that is for the decider.

## Requests

- **V-W**: new boss rows need hp_x 2-4 (build error otherwise) and, in a placed-only family, `elite_level`.
- **V-D1**: `maps/d08/playtest.yml` asserts the Forgemaster at 14560 HP (lines 66, 71); now 5400.
- **Orchestrator / decider**: (a) the MAW bands above (apply or not); (b) MAW bosses at 1x an elite (engine work);
  (c) boss energy shields (Ward 3000-6000) were sized for the old HP and now are 0.5-1.4x the boss's HP.
