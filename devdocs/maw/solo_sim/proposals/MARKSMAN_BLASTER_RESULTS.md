# The Marksman and the MAW blaster: simulation results

## Rerun on the fixed power unit with the Marksman's own caps (2026-12-11, second run)

The first run (below, "First run") used the old power unit and the Archer line's caps. This rerun repeats it on the
fixed unit (`realfight.py` and `sim.py` through `scripts/power_unit.py`; every harness row states
`power_unit_ticks`, 100, and `power_unit.check` passed on all eight difficulties) and with the Marksman's real MAW caps.
All eight difficulties, five seeds, stages 10, 50, 200 and "late" (level 500, else the end of the run, 468–497).

Work directory: `output/maw_solo_sim_marksman2/` (`inv/` and the solo routes linked from `output/maw_solo_sim_v2/`,
`caps.txt`, `caps2.txt` and `monsters.json` copied from it, the Marksman line's caps appended from the harness's
`solo caps`; the harness rebuilt from today's tree). Full tables: `marksman_tables.md` and `marksman_sweep.md` there.

### Answers

- **a. Blaster ÷ 1.7 against the bow: still on target.** Over the 22 (difficulty, stage) cells where the bow fires
  two arrows: median **0.99**, range 0.91–1.19, **19 of 22 within ±10 %**. Outside: Normal L50 (1.16), Normal L200
  (1.19) and the end of MAW (1.11), the two easiest difficulties, where a volley overkills small monsters. From Hard up
  every cell is 0.91–1.10. The divisor that centres the median is **1.71** (1.72 from Hard up): keep ÷ 1.7. ÷ 2 (the
  first proposal) is 1.17 median, 2 of 22 inside.
- **b. Place in the spread (23 builds: the 22 of `gen.py` and the Marksman with a bow, passives, Mana Shield to
  Master).** A fast clearer from level 50: rank 2–4 by seconds per monster at L50 from Normal to Doom (16–20 on Road to
  Insanity and Beyond Madness, where his bow is still Expert), 2–8 at L200 and **2–5 at the late stage** (on Normal
  to Nightmare only the Dragon is faster). By whole groups beaten: first (everyone at 100 %) on Normal to Hell
  late; **12, 14, 15, 11** late on Nightmare, Doom, Road to Insanity and Beyond Madness (first run: 10, 19, 19, 20).
  Weak at level 10 everywhere (14–20 by whole groups, 16–21 by clear time on Hard and up: an Expert one-arrow bow).
  Never above the Dragon; above the Seraph (Archangel) only on Normal to Hell, where every build beats every group.
- **c. Fragile? Less than in the first run, and no longer at the end.** From Hell up he is in the bottom third (rank 16
  or worse of 23) in 8 of the 20 (difficulty, stage) cells: level 10 on four difficulties, Road to Insanity L50 and
  L200, Doom L200 and Beyond Madness L50; never at the late stage (11–15). His HP ranks 13–19 of 23 (late: 79–91 % of
  the spread's median, 74–91 % of the Archer's). **Body Building at Master changes nothing in a solo run:** Lone Discipline
  already lifts his Bodybuilding to Master at the first promotion and Grandmaster at the final one
  (`MawSkillRules::masteryCap`), and before the first promotion his Bodybuilding is below Master's threshold at every
  stage (skill 4 at L10, 9 at Beyond Madness L50 against 7 / 24). The class cap only matters where Lone Discipline does
  not apply, in a party. There (measured here as solo fights with the mastery held, same skill points): Master instead
  of Expert is **+13–17 % HP at L50, +22–29 % at L200 and +36–65 % late** (Nightmare late: 36.6 k against 22.2 k) and
  **0–8 points of whole groups** (Doom L50 77 → 82, Beyond Madness L200 53 → 61, late 14 → 19); Lone Discipline's
  Grandmaster is another +33–66 % HP late and on Beyond Madness late 19 → 36 % of the groups.
- **d. The passives** (kill-time view, both against neither): **× 1.22–1.37** damage against the groups from Hard up
  at L50 and later (× 1.10–1.58 over all cells), Precision alone × 1.06–1.16 there, so Infusion adds about as much
  again (× 1.10–1.25). In the fights: clear time × 0.59–0.96 (typically × 0.72–0.82) and **+0–14 points of whole
  groups** (median about +3; Beyond Madness late 26 → 36 %). First run: +20–40 % damage, 0–6 points. Without them
  the Marksman would rank 12–19 by whole groups late from Hell up instead of 1–15.

**Recommendations.**
1. **Divisor: keep ÷ 1.7** from Master (centring value 1.71–1.72; the three cells outside ±10 % are on Normal and MAW).
   If the game's second arrow often hits a neighbour after the first kills (the model wastes it), ÷ 1.75 (median 1.02,
   17 of 22) is the alternative, as in the first run.
2. **Body Building: no raise needed for the solo run;** the solo simulation cannot motivate it (Lone Discipline sets his
   mastery from the first promotion on, and the late stage is mid-spread). Whether to raise Sharpshooter and Deadeye to
   Master is a party question: in a party his Bodybuilding stays at Expert for life while the Archer line's goes
   Expert, Master, Master, and Master is worth +36–65 % HP late. Matching the Archer line (Expert, Master, Master) is
   the natural choice if his party fragility matters; it changes nothing solo.
3. Keep both passives: they are what puts him in the top five by clear time late, and they are worth most on the
   hardest difficulties.

### Method changes from the first run

- **The class is the real one** (the advanced_classes layer, loaded by the harness): Marksman, Sharpshooter, Deadeye,
  with their HP (30 + 3/4/6 a level) and SP (5 + 1/2/3) terms. Caps (layer and `rulesets/maw/class_skills.txt`): Bow
  Master/Grandmaster/Grandmaster (the Archer line's is Grandmaster only after the final promotion, so the Sharpshooter
  fires two arrows and fire arrows from about level 50), Chain Master/Master/Grandmaster, Mana Shield
  Expert/**Master**/**Master**, Bodybuilding Expert on all three (Lone Discipline lifts it), no Blaster. Weights Bow
  1.0, Chain 0.6, Bodybuilding 0.6, Mana Shield 0.5 (and Lone Discipline's Regeneration). With no Blaster to train, his
  points went to Bodybuilding, Chain and Mana Shield (Nightmare L200: Bodybuilding 34 against 31, Mana Shield 21
  Master against 20 Expert).
- **No today's-blaster probe:** under MAW he has no Blaster skill, so the ancient Blaster and Blaster Rifle on him are
  not meaningful; the first run's figures (0.08–0.17 of the bow at the end) stand.
- **The fixed unit** changes every build that the power report feeds (the Archer's bow in realfight, the casters'
  spells): realfight's Archer bow now matches the resolver within 0.94–1.08 (first run 1.56–1.81). The Marksman's own
  shots come from the resolver probe and were never affected; his ranks moved because the field and his caps did.
- **New shots and variants** (`marksmanfight.py`): `prop17` (the proposed blaster at ÷ 1.7), `bow_p15` (Precision
  alone); `marksman_bbe` and `marksman_bbm` (Bodybuilding held at Expert or Master at every stage, same skill points;
  `marksman_builds.py` holds the case's mastery and its `cap_raise`). The sweep now finds the centring divisor by
  bisection and includes any stage where the bow is Master.

### Proposed blaster ÷ 1.7 against the bow (kill-time view, passives on both)

| Difficulty | L10 | L50 | L200 | late |
| --- | --- | --- | --- | --- |
| Normal | 1.00 | 1.16 | 1.19 | 1.10 |
| MAW | 1.00 | 1.06 | 0.93 | 1.11 |
| Hard | 1.00 | 0.98 | 0.99 | 1.10 |
| Hell | 1.00 | 1.00 | 0.95 | 0.96 |
| Nightmare | 1.00 | 1.00 | 0.99 | 1.00 |
| Doom | 1.00 | 0.99 | 1.00 | 0.95 |
| Road to Insanity | 1.00 | 1.09 (Expert bow) | 0.96 | 0.98 |
| Beyond Madness | 1.00 | 1.01 (Expert bow) | 0.96 | 0.91 |

Level 10 everywhere and L50 on Road to Insanity and Beyond Madness are below Master (one arrow; the bolt is the arrow,
1.00 apart from the lowest-resistance rule). The sweep (22 Master cells):

| Knob | Energy | Median ÷ bow | Range | Within ±10 % |
| --- | --- | --- | --- | --- |
| delay ÷ 2 | lowest resistance | 1.17 | 1.07–1.40 | 2 / 22 |
| delay ÷ 1.8 | lowest resistance | 1.05 | 0.96–1.26 | 16 / 22 |
| delay ÷ 1.75 | lowest resistance | 1.02 | 0.94–1.23 | 17 / 22 |
| **delay ÷ 1.7** | lowest resistance | **0.99** | 0.91–1.19 | **19 / 22** |
| delay ÷ 1.65 | lowest resistance | 0.96 | 0.88–1.16 | 19 / 22 |
| delay ÷ 1.6 | lowest resistance | 0.93 | 0.86–1.12 | 17 / 22 |
| damage × 0.85, delay ÷ 2 | lowest resistance | 1.02 | 0.91–1.25 | 18 / 22 |
| delay ÷ 1.7 | never resisted | 1.01 | 0.94–1.19 | 16 / 22 |

### Where the Marksman falls (rank among 23: by whole groups beaten / by seconds per monster)

Ties share the better rank. Bow with the passives; in brackets the same for Bodybuilding held at Expert (the party's
class cap) where it differs.

| Difficulty | L10 | L50 | L200 | late |
| --- | --- | --- | --- | --- |
| Normal | 14 / 21 | 1 / 4 | 1 / 4 (1 / 5) | 1 / 2 |
| MAW | 16 / 7 | 8 / 3 | 11 / 2 | 1 / 2 |
| Hard | 20 / 21 | 6 / 2 (10 / 2) | 1 / 3 | 1 / 2 |
| Hell | 19 / 16 | 9 / 2 (16 / 2) | 1 / 4 | 1 / 2 (13 / 2) |
| Nightmare | 18 / 18 | 7 / 2 (11 / 2) | 15 / 8 (18 / 9) | 12 / 2 |
| Doom | 18 / 19 | 6 / 3 (9 / 4) | 19 / 5 (21 / 5) | 14 / 4 (20 / 2) |
| Road to Insanity | 14 / 18 | 16 / 20 | 21 / 2 | 15 / 3 (19 / 2) |
| Beyond Madness | 19 / 21 | 17 / 16 | 6 / 2 (8 / 2) | 11 / 5 (20 / 3) |

With the proposed blaster (÷ 1.7) in place of the bow the ranks move by at most a few places (late: 1–16 by whole
groups, 2–6 by clear time).

Selected measures (whole groups %, seconds per monster, HP; median over seeds):

| | Today: median (range) | Marksman, bow | no passives | proposed ÷ 1.7 | Bodybuilding Expert | Bodybuilding Master | Archer (resolver) | Dragon | Seraph |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Nightmare L10 whole | 50 (13–98) | 32 | 27 | 32 | 32 | 32 | 20 | 98 | 91 |
| Nightmare L200 whole | 91 (61–100) | 89 | 87 | 89 | 86 | 87 | 85 | 100 | 94 |
| Nightmare L500 whole | 98 (86–100) | 96 | 96 | 96 | 96 | 96 | 96 | 100 | 100 |
| Nightmare L500 s/monster | 1.9 (0.2–18.0) | 0.9 | 1.2 | 1.0 | 0.8 | 0.9 | 1.2 | 0.2 | 1.7 |
| Nightmare L500 HP | 61 352 (12 447–178 234) | 48 750 | 48 750 | 48 750 | 22 223 | 36 579 | 64 585 | 178 234 | 42 813 |
| Doom end whole | 90 (34–100) | 84 | 81 | 84 | 78 | 81 | 84 | 100 | 98 |
| Road to Insanity end whole | 88 (28–100) | 82 | 79 | 81 | 77 | 79 | 81 | 100 | 99 |
| Beyond Madness L500 whole | 33 (0–93) | 36 | 26 | 32 | 14 | 19 | 29 | 93 | 37 |
| Beyond Madness L500 s/monster | 4.4 (0.6–158.0) | 3.0 | 4.0 | 3.4 | 2.8 | 2.9 | 4.9 | 0.6 | 5.4 |
| Beyond Madness L500 incoming %HP/s | 49 (22–637) | 60 | 60 | 60 | 127 | 95 | 50 | 22 | 63 |

### The passives' worth

Kill-time damage with both passives ÷ without (Precision alone in brackets); whole groups points gained in the fights.

| Difficulty | L10 | L50 | L200 | late |
| --- | --- | --- | --- | --- |
| Normal | 1.24 (1.12), +3 | 1.10 (1.04), +0 | 1.12 (1.11), +0 | 1.21 (1.07), +0 |
| MAW | 1.58 (1.25), +14 | 1.26 (1.11), +0 | 1.30 (1.16), +0 | 1.18 (1.05), +0 |
| Hard | 1.13 (1.07), +9 | 1.31 (1.10), +2 | 1.27 (1.11), +0 | 1.22 (1.06), +0 |
| Hell | 1.17 (1.08), +6 | 1.33 (1.13), +3 | 1.31 (1.15), +0 | 1.30 (1.09), +3 |
| Nightmare | 1.30 (1.16), +5 | 1.31 (1.16), +1 | 1.26 (1.10), +2 | 1.26 (1.12), +0 |
| Doom | 1.35 (1.14), +6 | 1.34 (1.12), +8 | 1.25 (1.13), +1 | 1.37 (1.10), +2 |
| Road to Insanity | 1.40 (1.12), +5 | 1.37 (1.14), +3 | 1.35 (1.07), +1 | 1.33 (1.13), +3 |
| Beyond Madness | 1.42 (1.15), +3 | 1.33 (1.14), +3 | 1.32 (1.11), +6 | 1.37 (1.14), +10 |

Precision's 15 % lands below 1.15 where the add-ons (enchantment, aura) are a large part of a hit, and above it at
level 10 where the extra damage crosses a shots-to-kill step. Infusion's element is resisted as the mean of fire, air,
water and earth.

### Caveats

- The kill-time ratios (question a) come from the resolver probe and are unchanged by the power unit; they moved
  only with the real caps (Grandmaster Bow from the Sharpshooter). The class spread moved with both.
- Bodybuilding variants hold the mastery with the same skill points; a party Marksman would also spend differently,
  and party fights (shared damage, a healer) are not simulated here, so the party effect of Master is an upper bound
  on what HP alone buys.
- realfight's Archer bow is physical only (no fire arrows), so the "Archer (realfight)" build clears a little slower
  than "Archer (resolver)" late; the spread's Archer is realfight's.
- Range, kiting and crowd control are still not modelled (ranged builds undersold); the second arrow's waste on a kill
  is the model's, so ÷ 1.7 may be slightly generous to the blaster in the game.
- The other builds' caps are the curve run's (`output/maw_solo_sim_v2` caps files); today's caps differ only in
  skills no build trains (Implants, Arcane, a Minotaur shield).

### Scripts and how to rerun

`scripts/marksman_builds.py` (the real class line and the Bodybuilding variants), `marksmanfight.py` (power-unit check,
`prop17`, `bow_p15`, the variants), `marksman_tables.py`, `marksman_sweep.py` (centring divisor), `run_marksman.sh`
(now also writes the sweep).

```sh
# work dir: inv/ and route/ (solo route_<dk>.json, out_<dk>.jsonl) from output/maw_solo_sim_v2; caps.txt, caps2.txt,
# monsters.json copied; the Marksman line's CAPS/HPSP lines (solo caps on Marksman, Sharpshooter, Deadeye) appended
# to caps2.txt
export SOLO_SIM_DIR=$PWD/output/maw_solo_sim_marksman2
flock -x level_generation/projects/mm9r_common/locks/cmake_build.lock tools/heavy.sh 8 devdocs/maw/solo_sim/harness/build.sh
JOBS=8 tools/heavy.sh 6 devdocs/maw/solo_sim/scripts/run_marksman.sh    # about 8 min; a harness process < 0.1 GB
```

## First run (2026-12-11, on the old power unit and the Archer line's caps)

Superseded by the rerun above: `realfight.py` still scaled the power report by ticks / 60 (the other builds' bows
and spells 1.67 × too strong), and the Marksman rode on the Archer line with a Blaster skill and Mana Shield at
Expert. Its blaster ratios (resolver-based) remain valid for the Archer line's caps.

The design: [CLASSES.md, "The Marksman"](../../../hotn/CLASSES.md) and its "Blasters under MAW". The questions: how
far today's MAW blaster falls behind the bow, whether the proposed Marksman blaster lands within ±10 % of the bow a
second against the same groups, and where the Marksman sits among today's solo classes. The simulation is the MAW
solo simulation ([README.md](../README.md)), curve-run pipeline; nothing in `game/` or `engine/` was changed.

Work directory: `output/maw_solo_sim_marksman/` (inputs copied from `output/maw_solo_sim_v2/`: `inv/`, `caps*.txt`,
`monsters.json`, the eight solo routes and their outputs; the routes were not rerun). Full tables:
`output/maw_solo_sim_marksman/marksman_tables.md` and `marksman_sweep.md`.

### Summary

- **Today's MAW blaster is nigh unusable from level 50.** Against the bow of the same Marksman (passives on both),
  the better ancient blaster deals 0.45–1.01 at level 50 (the high end where the bow is still Expert), 0.19–0.34 at
  level 200 and **0.08–0.17 at level 500 / the
  end** against the real groups. Only at level 10, where the bow is a Novice/Expert one-arrow bow, does it deal
  1.35–1.91 of the bow (blasters do not exist then). The cause is the fixed delay 40 × 0.4: no speed, Haste or skill
  speed, while the bow's delay falls to about a sixth of its base by level 500.
- **The proposed blaster is 1.07–1.45 × the bow, median 1.18, outside the ±10 % target** in 21 of the 22
  (difficulty, stage) cells where the bow fires two arrows (Master, from level 50 or 200); equal below Master. By construction its raw damage a second equals the bow's;
  the excess is almost all the single stream (a bolt half the size of a volley wastes half as much on the last shot
  at each monster: 1.04–1.40), and the lowest-resistance rule adds only 0–6 % (the bow's fire arrows already take the
  lower of fire and physical, and under 5 % of the monsters' HP resists them).
- **The knob: the delay divisor.** A bolt deals an arrow at the bow's delay ÷ **1.7** (not ÷ 2) from Master: median
  1.00 × the bow, 19 of the 22 (difficulty, stage) cells within ±10 % (0.91–1.23). ÷ 1.75–1.8 if the game's second
  arrow often finds another target (the model wastes it). Keep the lowest-resistance rule; "never resisted" would add
  0–18 %.
- **The Marksman sits inside the spread:** a fast clearer at the late stage (rank 2–7 of 23 by seconds per monster;
  only the Dragon is always faster), but fragile (rank 10–20 of 23 by whole groups beaten from Hell up at the late stage; 14–21 at
  level 10). It is never above the Dragon, and never above the Seraph on Hell and harder; on Normal to Hard every build
  beats 100 % of the groups and the Marksman only clears faster than the Seraph.
- **A simulation bug found on the way:** `realfight.py` counts the Archer's bow 1.56–1.66 × too strong (1.81 at
  Beyond Madness's end). See "The Archer's bow in realfight".

### Method

**Real game code (the harness, `SoloHarness.cpp`, case field `marksman_probe`):**
- Character, skills, stats, potions, gear from the run's own loot with the Workbench crafting: unchanged harness.
- The bow's arrow: MAW's `resolveCharacterAttack` in Bow mode with the profile's ranged rows
  (`buildCharacterAttackProfile`), 4000 rolls against the B-tier target of the stage: crit, the item-level damage
  multiplier, the bow's enchantment, aura and artifact add-ons, recovery (`mawCharacterAttackDelay`: item level, Bow
  speed, Speed, Haste, armour). Arrows from the profile (two from Master), hit chance `mawPartyHitChance` with the
  ranged attack at the monster level (as MAW rolls a missile's hit where it lands).
- The add-on part of a hit: the same resolver with a zero roll (so the passives can multiply the roll alone).
- Today's blaster: the ancient Blaster (866) and Blaster Rifle (867) put in the main hand, the bow kept in its slot,
  through the resolver in Blaster mode: the melee rows × 0.4, delay 40, the bow slot's enchantment and aura riding on
  the shot (today's rules). They are MAW artifacts: top-rung weapons at the party's (bank) level. 1666/1667 are the
  same rows. Hesper's MAW-based guns (11201 Shotgun, 11202 Cannon) cannot be loaded in the harness's mm8 world and are
  the scatter and burst variants, so they are not measured.

**Emulated (Python, `marksman_builds.py`, `marksmanfight.py`):**
- The class. It does not exist in the data, so it rides on the Archer line (Archer, Warrior Mage, Master Archer:
  their HP and SP terms and caps, so Bow is Master until the final promotion and Grandmaster after, Blaster
  Grandmaster throughout). Weights Bow 1.0, Blaster 1.0, Chain 0.6, Bodybuilding 0.6, Mana Shield 0.5, Lone
  Discipline's Regeneration and Bodybuilding as every solo; Mana Shield held at Expert (`mastery_caps`); no school, no
  melee weapon, no shield. Bow and Blaster are trained alike (the second weapon costs half for a non-hybrid), so
  every blaster here has the bow's skill; that costs the Marksman a few points the Archer spends elsewhere.
- No melee: in the fights the Marksman only shoots (it shoots at melee range). Mana Shield as realfight models it
  (Expert: half of every hit from SP; SP full at each fight, no Meditation).
- The passives, on the roll before MAW's crit (so the resolver's crit carries them; add-ons are not multiplied):
  Precision roll × 1.15; Infusion 25 % of that roll as a random element, its expected landed share the mean of
  2^-(res/100) over fire, air, water and earth.
- The proposed blaster, from the bow probe: a bolt deals the bow's arrow (same rows, item power, skill and
  enchantment, the user's "assume equal"), delay = the bow's delay ÷ the arrows a volley fires (1 below Master, 2
  from Master), hit chance the bow's; energy at the monster's lowest resistance ("proposed"), never resisted
  ("unresisted"), or as the arrows ("as bow", to isolate the single stream).
- Resistances as realfight: a hit lands ÷ 2^(res/100), capped at 200; the bow's arrows physical, a Grandmaster bow's
  fire arrows the lower of fire and physical; today's blaster energy, never resisted.

**Approximated:**
- Damage a second "against the groups" (kill-time view): every monster of the ten maps around the stage takes
  ceil(HP / landed) shots of the shot's recovery, the character never hit; effective DPS = total HP ÷ total time.
  Expected values: the waste on the last shot is that of an average shot. A volley's second arrow is wasted when the
  first kills (realfight's rule); in the game a fanned arrow may hit a neighbour, so the single-stream gain measured
  here is an upper bound.
- The class comparison uses realfight's fights unchanged for the 22 builds (expected values, stand and trade, no
  range or kiting: ranged builds are undersold, README "Known limits").
- Stages 10, 50, 200 and "late": level 500 where the run reaches it (Nightmare, Beyond Madness), else the end of the
  run (levels 468–497). Five seeds, medians.
- Gear parity for the proposal (blasters as MAW base items with the bow's chase) is assumed, not simulated.

### Bow and blasters, damage a second (the Marksman)

Passives on unless said. Raw = per second before resistances and overkill; "vs groups" = the kill-time view.
Nightmare as an example of the full table (every difficulty: `marksman_tables.md`):

| Stage | Level | Class | Bow skill, mastery | Bow raw, no passives | Bow vs groups, no passives | Bow vs groups | Today vs groups | Today ÷ bow, raw | Today ÷ bow | Proposed vs groups | Proposed ÷ bow |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | 12 | Archer | 6 Expert | 15 | 12 | 16 | 27 | 1.53 | 1.59 | 16 | 1.00 |
| 50 | 50 | Warrior Mage | 14 Master | 111 | 82 | 111 | 61 | 0.35 | 0.45 | 134 | 1.21 |
| 200 | 200 | Master Archer | 39 Grandmaster | 1 554 | 1 110 | 1 479 | 442 | 0.23 | 0.32 | 1 693 | 1.18 |
| 500 | 502 | Master Archer | 91 Grandmaster | 21 361 | 16 850 | 20 807 | 2 261 | 0.07 | 0.10 | 24 398 | 1.17 |

**Blaster ÷ bow against the groups, every difficulty** (today's better ancient blaster / the proposal / the proposal
resisted as the arrows / the proposal unresisted; medians of the per-seed ratios):

| Difficulty | L10 | L50 | L200 | late |
| --- | --- | --- | --- | --- |
| Normal | 1.76 / 1.00 / 1.00 / 1.02 | 0.67 / 1.45 / 1.40 / 1.51 | 0.34 / 1.25 / 1.19 / 1.25 | 0.12 / 1.31 / 1.29 / 1.31 |
| MAW | 1.35 / 1.00 / 1.00 / 1.00 | 0.47 / 1.28 / 1.24 / 1.29 | 0.19 / 1.11 / 1.11 / 1.16 | 0.14 / 1.32 / 1.29 / 1.32 |
| Hard | 1.91 / 1.00 / 1.00 / 1.00 | 0.50 / 1.20 / 1.16 / 1.21 | 0.23 / 1.18 / 1.14 / 1.18 | 0.13 / 1.13 / 1.12 / 1.15 |
| Hell | 1.77 / 1.00 / 1.00 / 1.02 | 0.55 / 1.21 / 1.16 / 1.23 | 0.19 / 1.14 / 1.11 / 1.14 | 0.12 / 1.12 / 1.10 / 1.13 |
| Nightmare | 1.59 / 1.00 / 1.00 / 1.00 | 0.45 / 1.21 / 1.17 / 1.23 | 0.32 / 1.18 / 1.15 / 1.23 | 0.10 / 1.17 / 1.15 / 1.17 |
| Doom | 1.76 / 1.00 / 1.00 / 1.00 | 0.58 / 1.18 / 1.13 / 1.18 | 0.21 / 1.18 / 1.14 / 1.18 | 0.17 / 1.18 / 1.12 / 1.36 |
| Road to Insanity | 1.52 / 1.00 / 1.00 / 1.01 | 0.89 / 1.09 / 1.00 / 1.09 | 0.21 / 1.17 / 1.14 / 1.18 | 0.14 / 1.15 / 1.12 / 1.34 |
| Beyond Madness | 1.51 / 1.00 / 1.00 / 1.01 | 1.01 / 1.02 / 1.00 / 1.02 | 0.21 / 1.17 / 1.11 / 1.17 | 0.08 / 1.07 / 1.04 / 1.11 |

- Today, raw: 1.45–1.71 at level 10, 0.34–0.91 at 50, 0.14–0.23 at 200, **0.07–0.11** late. Per tick the blaster
  equals one arrow before skill speed (CLASSES.md is right), but the bow then gains a second arrow and its delay falls
  with Bow skill (2 % a point at Grandmaster), Speed and Haste, none of which reach the blaster's fixed 40; at level 500
  a Grandmaster bow's volley recovers in 0.5–0.63 s against an item-level base of about 3 s.
- Where the proposal is 1.00 (level 10, Beyond Madness and Road to Insanity at level 50) the bow fires one arrow
  (below Master), so the bolt is the same shot at the same delay.
- The lowest-resistance rule: only 0–4 % of the groups' HP is on monsters resisting the bow's arrows at 100 or more;
  on those the proposal lands 2.2–2.8 × the bow (level 50), so it matters against such groups but barely in
  aggregate. Never resisted adds up to 18 % more at the end of Doom and Road to Insanity (monsters that resist every
  element).

### Which knob (`marksman_sweep.py`)

The proposed blaster against the bow where the bow fires two arrows (22 difficulty × stage cells from level 50 on):

| Knob | Energy | Median ÷ bow | Range of cells | Within ±10 % |
| --- | --- | --- | --- | --- |
| delay ÷ 2 (the proposal) | lowest resistance | 1.18 | 1.07–1.45 | 1 / 22 |
| delay ÷ 1.9 | lowest resistance | 1.12 | 1.01–1.37 | 6 / 22 |
| delay ÷ 1.8 | lowest resistance | 1.06 | 0.96–1.30 | 17 / 22 |
| delay ÷ 1.75 | lowest resistance | 1.03 | 0.93–1.27 | 18 / 22 |
| **delay ÷ 1.7** | lowest resistance | **1.00** | 0.91–1.23 | **19 / 22** |
| delay ÷ 1.6 | lowest resistance | 0.94 | 0.85–1.16 | 18 / 22 |
| damage × 0.9, delay ÷ 2 | lowest resistance | 1.08 | 0.96–1.36 | 15 / 22 |
| damage × 0.85, delay ÷ 2 | lowest resistance | 1.03 | 0.91–1.28 | 18 / 22 |
| damage × 0.8, delay ÷ 2 | lowest resistance | 0.98 | 0.86–1.26 | 19 / 22 |
| delay ÷ 2 | never resisted | 1.20 | 1.11–1.51 | 0 / 22 |
| delay ÷ 1.7 | never resisted | 1.02 | 0.94–1.28 | 17 / 22 |

**Recommendation.**
1. Turn the delay divisor: from Master a bolt deals one arrow at the bow's delay ÷ **1.7** (× 0.59).
   Below Master keep ÷ 1. It is the smallest change that keeps "a bolt deals an arrow" and lands the median on the bow
   (19 of 22 cells within ±10 %). If the game's second arrow often hits a neighbour when the first kills (the model
   wastes it), the stream's real gain is smaller: ÷ 1.75–1.8 then (median 1.03–1.06 here).
2. A damage share (× 0.85 at ÷ 2) does the same but makes the bolt smaller, so it gains more from the single stream
   and spreads wider (0.91–1.28); prefer the divisor.
3. Keep the lowest-resistance rule; it is worth 0–6 % in aggregate and a lot against the few resistant groups, which
   is the design's intent. "Never resisted" costs 2–18 % more parity for no design gain.
4. The three cells left outside ±10 % at ÷ 1.7 are on the two easiest difficulties: Normal level 50 (1.23), the end
   of Normal (1.11) and of MAW (1.12), where a volley overkills small monsters by most of an arrow. From Hard up every
   cell is 0.91–1.03 at ÷ 1.7 (0.93–1.06 at ÷ 1.75, 0.96–1.09 at ÷ 1.8).

### The Marksman against today's classes

Real-group fights (realfight), 22 builds of `gen.py` plus the Marksman with a bow (passives, Mana Shield Expert).
Rank among 23: by whole groups beaten without potions / by seconds per monster. Ties share the better rank (on easy
difficulties every build beats 100 %); "above X" means at least as many whole groups as X and faster.

| Difficulty | L10 | L50 | L200 | late |
| --- | --- | --- | --- | --- |
| Normal | 14 / 21 | 1 / 5 (above Seraph) | 1 / 9 | 1 / 2 (above Seraph) |
| MAW | 19 / 13 | 8 / 5 | 11 / 6 | 1 / 2 (above Seraph) |
| Hard | 21 / 21 | 13 / 5 | 1 / 4 (above Seraph) | 1 / 3 (above Seraph) |
| Hell | 20 / 21 | 18 / 6 | 1 / 5 (above Seraph) | 14 / 3 |
| Nightmare | 21 / 21 | 16 / 6 | 18 / 11 | 10 / 3 |
| Doom | 18 / 20 | 12 / 7 | 21 / 11 | 19 / 6 |
| Road to Insanity | 14 / 21 | 19 / 20 | 22 / 7 | 19 / 7 |
| Beyond Madness | 19 / 21 | 21 / 20 | 14 / 5 | 20 / 7 |

Selected measures (whole groups %, seconds per monster, incoming damage at a fight's start in % of HP a second):

| | Today: median (range) | Marksman, bow | no passives | proposed blaster | today's Blaster Rifle | Archer (resolver) | Dragon | Seraph |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Nightmare L10 whole | 52 (13–98) | 25 | 21 | 25 | 44 | 20 | 98 | 91 |
| Nightmare L200 whole | 91 (66–100) | 87 | 86 | 89 | 73 | 85 | 100 | 94 |
| Nightmare L500 whole | 96 (90–100) | 96 | 96 | 96 | 92 | 96 | 100 | 100 |
| Nightmare L500 s/monster | 1.6 (0.2–10.0) | 1.0 | 1.2 | 0.9 | 9.7 | 1.2 | 0.2 | 1.7 |
| Doom end whole | 90 (43–100) | 81 | 78 | 81 | 51 | 84 | 100 | 98 |
| Road to Insanity end whole | 88 (29–100) | 78 | 74 | 77 | 46 | 82 | 100 | 99 |
| Beyond Madness L500 whole | 34 (0–91) | 21 | 15 | 18 | 1 | 29 | 91 | 37 |
| Beyond Madness L500 s/monster | 4.3 (0.8–82.3) | 3.1 | 4.4 | 3.2 | 29.5 | 4.7 | 0.8 | 5.4 |
| Beyond Madness L500 incoming | 49 (20–590) | 72 | 72 | 72 | 72 | 50 | 20 | 63 |

- A glass cannon: at the late stage the 2nd–3rd fastest clearer up to Nightmare and 6th–7th from Doom (the Dragon
  always first), and in the bottom third for groups survived from Hell up. Its HP is 70–80 % of the Archer
  reference's (fewer points for Bodybuilding and armour, as Blaster takes its share), and Mana Shield at Expert does
  not close the gap. It is weakest at level 10 (Novice/Expert bow, one arrow).
- Inside the spread, never above the Dragon, and above the Seraph only on Normal to Hard, where everyone beats every
  group and the Marksman merely clears faster. The target holds.
- The passives are worth +20–40 % damage against the groups and 0–6 points of groups survived.
- The proposed blaster changes the Marksman's standing by at most a point or two (it is the bow's damage); today's
  Blaster Rifle would drop it to the bottom (Beyond Madness L500: 1 % of groups, 29.5 s a monster).

### The Archer's bow in realfight

`realfight.py` builds the Archer's bow attack as `ranged_dps × bow_delay_s`. `ranged_dps` is MAW's power report,
damage per **100 ticks** (`mawPowerReport`, `blowPower` divides by delay / 100); a shot recovers in delay / **60** s
(`MawRealtimeRecoveryScale`). So every bow volley is counted 100 / 60 too strong. Against the resolver (the Archer,
no passives, raw a second):

| Difficulty | L10 | L50 | L200 | late |
| --- | --- | --- | --- | --- |
| Normal | 1.64 | 1.65 | 1.64 | 1.59 |
| MAW | 1.64 | 1.65 | 1.64 | 1.57 |
| Hard | 1.63 | 1.65 | 1.63 | 1.56 |
| Hell | 1.63 | 1.65 | 1.63 | 1.57 |
| Nightmare | 1.64 | 1.65 | 1.63 | 1.57 |
| Doom | 1.65 | 1.65 | 1.56 | 1.58 |
| Road to Insanity | 1.63 | 1.65 | 1.59 | 1.57 |
| Beyond Madness | 1.66 | 1.63 | 1.64 | 1.81 |

The Master Archer in RESULTS.md and CURVE_RESULTS.md is therefore overrated: with the resolver's bow it beats fewer
groups (Nightmare L10 20 % against 28 %, Beyond Madness L500 29 % against 44 %) and clears up to 1.7 × slower
(Nightmare L200 2.0 s a monster against 1.2). This
calibration uses the resolver for every Marksman shot, and shows the Archer both ways ("Archer (resolver)" above).
`realfight.py` itself is not changed (the other proposals' numbers rest on it); the fix is `dmg=ranged_dps ×
bow_delay_s × 0.6`, or the resolver probe this calibration adds.

### Not modelled

- Hesper's MAW-based Blaster Shotgun and Blaster Cannon (not loadable in the harness's world; scatter and burst
  variants), and blasters as MAW base items with their own loot chase: the proposal is measured with the bow's item.
- The Marksman's own class caps (the Archer line's are used: Bow Master before the final promotion) and its wield rule
  in the game.
- Range, kiting, line of sight and crowd control (ranged builds undersold, as for the Archer and Dragon).
- The Infusion element's own resistance roll is an expected value; leech on blaster shots is taken as the bow's.
- Party play.

### Scripts and how to rerun

| File | What |
| --- | --- |
| `harness/SoloHarness.cpp` | case field `marksman_probe` (list of blaster item ids): `mk_bow`, `mk_<id>` in the harness row |
| `scripts/gen_pool.py` | `EXTRA_BUILDS` hook (with `EXTRA_LADDER`, `EXTRA_MERIT`, a build's `mastery_caps` and `case_extra`); unchanged without it |
| `scripts/marksman_builds.py` | the Marksman build; gives the Archer the bow probe |
| `scripts/marksmanfight.py` | realfight with the Marksman's shots, the passives, the proposed blaster, the Archer by the resolver; the kill-time view |
| `scripts/marksman_tables.py` | the tables (`marksman_tables.md`) |
| `scripts/marksman_sweep.py` | the knob sweep (`marksman_sweep.md`) |
| `scripts/run_marksman.sh` | cases, harness, fights, tables |

```sh
# inputs: inv/, caps.txt, caps2.txt, monsters.json, route/route_<dk>.json, route/out_<dk>.jsonl from output/maw_solo_sim_v2
export SOLO_SIM_DIR=$PWD/output/maw_solo_sim_marksman
flock -x level_generation/projects/mm9r_common/locks/cmake_build.lock tools/heavy.sh 24 \
    cmake --build build --target openyamm_unit_tests -j16
tools/heavy.sh 8 devdocs/maw/solo_sim/harness/build.sh
JOBS=8 tools/heavy.sh 8 devdocs/maw/solo_sim/scripts/run_marksman.sh    # about 45 min on a busy machine
python3 devdocs/maw/solo_sim/scripts/marksman_sweep.py $SOLO_SIM_DIR > $SOLO_SIM_DIR/marksman_sweep.md
```

`STAGES` and `DIFFS` in the environment restrict `run_marksman.sh` (defaults: 10,50,200,500,9999 and all eight).
