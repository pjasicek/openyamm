# D-221: DD-24's crack, a refuge the People cannot enter (decider, 2026-11-30)

Question ([DECIDER_BRIEF_20261130b.md](DECIDER_BRIEF_20261130b.md)): the little ones' crack in DD-24 Giants' Hall
(128 x 256, built on purpose too low for the People, D-47 Q26) lets a party kill the hall from inside it without being
touched (F87, DD-24 p1 "they cannot attack me"). What happens to the crack and to the People who cannot follow?

## What was measured

Read-only. Game `build-xeen/game/openyamm` (13:45), `assets_dev`, headless through `tools/heavy.sh 6`; scenarios and
logs in `output/xeen_fb/p10_decider/d221/`. Every probe is at war (113321) with the hall's own 30 People, four
unequipped level-46 members.

| Probe | Where the party stands | Rows | What happened |
| --- | --- | --- | --- |
| `s1_pose`, `s3_hp` | the player's pose: the crack's upper corner (2440, 4452, 830), looking west down the 768 leg to the trophy gallery's mouth | today's | Only the two Cyclopes that came to the upper mouth attacked: 25 Rock throws in 60 s (`attack_ranged`, attack2). The Giants pursued and crowd-held at the mouth and never attacked. Party 23/270, 0/124, 0/171, 0/114 |
| `s4_rocks` | the same | 11084/11085 given the Cyclops's rock in a scratch copy of the table (25 %, 3D8+14 / 3D8+17) | Six Giants threw 97 rocks in 60 s, the Cyclopes 26; party 0/0/0/0 |
| `s5_deep` | the middle of the long north leg (2432, 3300, 500), out of sight of both mouths | the same scratch copy | No monster decided any attack in 60 s (the chip damage came in the threshold before the pose) |
| `s2_mouth` | 110 inside the lower mouth (2030, 2112) | today's | A Giant at the mouth clubbed the party 32 times in 40 s |

So the cause is narrow. The crack is safe from clubs everywhere except within a step of its mouths. Wherever its two
straight end legs (512 and 768 long) look out of a mouth, a party is beyond a club's reach (307 edge to edge) but in
plain sight. The Cyclops's rock already makes those legs deadly. The Giants and Elder Giants, the hall's top two
floors, have no rock, so the whole upper half of the hall is a free kill. That is the player's pin: Giants and Elder
Giants in the combat log, no Cyclops.

Other facts the answer rests on:

- **MM6–MM8's giants** (merged `engine/data_tables/monster_data.txt`): the MM6 and MM7 Titans (rows 409–411 and
  640–642) hit at range: attack 1 is an Air missile, plus Psychic Shock or Sparks. MM8's Cyclopes (91–93) are melee
  only, but MM8 puts them outdoors and in caves sized for them, never behind a party-sized hole. Xeen's own Cyclops rows
  (11080 wild, 11083 the People) already throw `[Phys, curve, Rock, 25]`.
- **The look is already there.** All six `Xeen Giant A–F` bindings (`worlds/xeen/models/actors.yml`) carry
  `mm8_m520_boulder.glb` in the hand and bind `attack_ranged: Attack`. The boulder store's purpose in the approved graph
  is "the throwing rocks piled by the walls". No model, clip or sound work is needed.
- **Every other deliberate refuge in Xeen is guarded by monsters that hit at range:** XD-07's pit stair (the Fire
  Dragon, D-32, leash 768 since D-154), XD-18's office passage (the bone hall's dragons, D-32), FD-02's two alcoves 256
  high (Dragon Mummies; the undead dragons' family is `ranged_flyer`) and DD-03's kennel and Scraps' stair (Scraps'
  Dragon Breath, the Bone Dragons; leashed since D-185). None of them shows a `fit.stuck` today. D-154 and D-186 accept
  a big monster stopped at an opening as long as it keeps fighting from there. DD-24 is the only refuge whose guards
  are melee only.
- **MAW:** the MAW rule that gives melee monsters a ranged attack from Hell difficulty up applies outdoors only
  (`gainsHellRangedAttack`, `MawMonsterRules.cpp`), so DD-24's Giants are melee on every MAW difficulty. That is why a
  MAW solo player gets the whole hall free. MAW sizes a row's own attack2 by its own rule, and kill XP comes from the
  level, so `xeen_balance.py` and `balance.py` do not read attacks.

## DECISION

**(a), as the agent recommends: the People's Giant and Elder Giant throw the Cyclops's rock. The crack stays as
built, a refuge from clubs but not from rocks, and the fit check accepts its two mouths through a new "refuge" rule:
the monsters held at a refuge's mouth must hit at range, or the check fails.**

1. **Rows (A2).** In `assets_dev/worlds/xeen/source/monsters.yml`, family `giants`, tiers:
   - E `{id: 11084, name: Giant, ...}`: add `attack2: [Phys, curve, Rock, 25]`;
   - F `{id: 11085, name: Elder Giant, ...}`: add `attack2: [Phys, curve, Rock, 25]`.

   Exactly the Cyclops's field, with the dice from the curve, as `gen_monsters` writes them. Add a comment above D–F:
   "D-221: the People all throw (the boulder store's rocks); the crack is a refuge from clubs, not from rocks." The
   wild tiers A–C (11080–11082) stay as they are (see WHY). Run `python3 tools/xeen/build_world.py --check` first, then
   `--only gen_monsters`. The diff must touch only rows 11084 and 11085's attack 2 columns (Att%, Type, Damage, Miss)
   in `data_tables/monster_data.txt`. End with `--check` at 0. Then run `python3 tools/xeen/balance.py` (no change
   expected) and `python3 tools/maw/xeen_balance.py --check` (0).
2. **The fit check (A7, `tools/xeen/check_monster_fit.py`).** Add `REFUGES`, keyed by (map stem, rounded opening centre
   x, y) with a reason:
   - `('xeen_dd24', 1920, 2112)`: "the little ones' crack, its lower mouth in the boulder store (128 x 256, D-47 Q26;
     D-221: the People throw)";
   - `('xeen_dd24', 1664, 4480)`: "the little ones' crack, its upper mouth in the trophy gallery (128 x 256, D-47 Q26;
     D-221: the People throw)".

   The rule: a `fit.stuck` at a refuge opening is reported as kept (`[refuge: <reason>]`) only when the body hits at
   range. That means its row's attack 1 has a missile, or its attack 2 has a missile and an Att% above 0 (what
   `MonsterTable` already parses). A melee-only body there is a new error, **`fit.refuge_melee`**: "a monster held at
   a refuge's mouth that cannot hit back is a free kill (D-221)". Spells do not count. If a caster ever guards a
   refuge, that refuge goes to a decider. Add a `--self-test` case: a melee body at a refuge fails, the same body with
   a missile attack 2 is kept. In the docstring, under the fit rule, add one line: a deliberate refuge is listed in
   `REFUGES`, and the rule above applies to any refuge added later. Expected result: DD-24 has 0 stuck and 60 kept (30
   bodies at two mouths), and the world has 0 errors. The orchestrator then puts `check_monster_fit.py` into
   `regressions.sh`, as D-185 said to once the world reaches 0. No other map needs a `REFUGES` entry today. The four
   refuges above produce no `fit.stuck` (their guards are leashed clear or out of reach, and all of them breathe). If a
   later change makes one of them stuck, it gets a `REFUGES` line under the same rule.
3. **DD-24 (A7).** No geometry change, no rebuild and no bake: the map's files do not change. Add one step group to
   `devdocs/xeen/briefs/dd24/L4/playtest_crack.yml` after the existing asserts, which stay. At war, put the party at
   the crack's upper corner (`set_pose` x 2440, y 4452, z 830, yaw 177). Spawn a Giant (`spawn_actor` 11084 at 1400,
   4480, 1024, in the trophy gallery), run `console: {line: "arena trace on"}`, advance 30 s, then
   `assert: {ai_trace: {actor_index: last, decision: attack_ranged, min_count: 1}}`. Comment: "the crack is a refuge
   from clubs, not from rocks (D-221)". Run every DD-24 playtest (walk, friends, crack, hostility, exit) from
   `assets_dev` after the tables are rebuilt. In `NOTES.md`, extend the "Giant scale (D-47 Q26)" line: "... the People
   all throw rocks (D-221), so the crack is a refuge from clubs, not from rocks; its two mouths are `REFUGES` lines of
   `check_monster_fit.py`".
4. **D5 (A6).** D5's People (the same rows at Gurodel's hold) throw too once at war. Rerun D5's two playtests and its
   hostility playtest. Nothing to rebuild.
5. **Story (A3).** Rerun the main-story segments that enter DD-24 or D5's hold at war (the Q-D16 war route). If a
   segment now loses a member, change the segment's tactics, not the rows.

## WHY

- **The pin is about the fight, not the hole.** "They cannot attack me" means the hall's 20.80k kill XP per member
  (D-47 Q23) and two Energy Disks come free. The probes show what fixes that: the rock. The same mouths and the same
  legs are already deadly when a Cyclops stands there, and stop being free the moment a Giant can throw. The crack
  keeps the job D-47 Q26 gave it: a refuge and the loop. Deep in the long leg, out of sight of both mouths, the party is
  safe, which is what a refuge is. A party that stands in a mouth's line of sight to shoot is fought back.
- **MM6–MM8 and the look agree.** The giants MM6 and MM7 put against a party (Titans) hit at range. Xeen's own Cyclops
  already throws. Every Xeen giant model already holds a boulder, and the boulder store is described as a store of
  throwing rocks. "Simple but fun": one field on two rows, no new art, no map work, and the hall's war gets a ranged
  threat on the stair and in the throne hall too. That also suits "monsters guarding something".
- **It makes DD-24 like every other refuge in the world.** XD-07, XD-18, FD-02 and DD-03's low openings hold back
  monsters that breathe. D-154 and D-186 accepted a dragon stopped at an opening because it keeps fighting from there.
  The new `fit.refuge_melee` writes that precedent down as a rule a check can hold. So the fix follows the user's rule
  of fixing at the source and then every site of its kind, with a check.
- **D-185 is respected.** Its fault is a monster that can neither reach nor be reached, or that stands helpless in a
  frame. A thrower at a mouth fights. Kept lines are D-185's last remedy, and here they carry a condition the check
  enforces, not a bare exception. Leashes, the first remedy, would leave the giants standing in their halls (185–600
  around their posts) and turn the whole war into turrets for the sake of one crack.
- **Rejected:**
  - **(b), rebuild the crack for the People.** It gives up D-47 Q26's refuge and the loop's character. The 160 x 384
    trial still stopped a Giant 100 into the first leg for a cause nobody has found, so the engine cost is unknown.
    An engine investigation of why a 300-tall body stalls on a 16-degree corridor may be worth filing on its own,
    but it is not needed here.
  - **(c), decline the pin.** It leaves the free hall that the player reported. It also keeps melee-only bodies at a
    refuge, which is exactly the fault the new rule names.
  - **Reshape the crack** (shorter end legs or a dog-leg at each mouth, so the party sees out only from within a
    club's reach). This was my own alternative, and it works by geometry alone. But it costs a rebuild and a bake, it
    leaves the hall's top floors melee-only everywhere else, and it does nothing the rock does not already do.
  - **Rocks for the wild giants (11081, 11082).** They meet the party outdoors (X5's corner, D5's Quivering Forest),
    where no refuge exists. X5's corner is an act III trap (party 24–28 against monsters 36–50), and rocks there would
    make running from it deadlier, a change nobody asked for. The People have their own reason to throw: their own
    boulder store.
- **MAW and balance.** Kill XP is unchanged (it comes from the level), so `balance.py` and `xeen_balance.py` stay as they
  are. MAW sizes the new attack 2 from the row's own dice. Outdoors on D5 from Hell up, the row's own rock replaces
  MAW's generated Arrow, because `gainsHellRangedAttack` skips a row that already has an attack 2. That is about the
  same threat. MAW solo players lose a free hall, not a fair one.
- **What stays imperfect:** between throws, a Giant that rolls its club still presses into a mouth with its body in the
  frame (the D-185 look). That is the price of a refuge for "little ones" in a giants' hall, and the `REFUGES` reason
  records it.

## WHO ACTS

- **A2:** two fields in `monsters.yml`, then `build_world.py --only gen_monsters`, `balance.py` and
  `xeen_balance.py --check`. Under an hour.
- **A7:** `check_monster_fit.py` (`REFUGES`, `fit.refuge_melee`, self-test, docstring), DD-24's playtest step and
  NOTES line, and the DD-24 playtests. About half a session.
- **A6:** D5's playtests. Minutes.
- **A3:** the Q-D16 war segments. Minutes to an hour.
- **Orchestrator:** `check_monster_fit.py` into `regressions.sh` once the world is at 0, and the DECISIONS row.

## REVERSIBLE

Yes: two table fields, a check entry and a playtest step. Confidence 80 %. The least certain part is how hard the
hall's war becomes for a Standard party (45–47) with six to eight throwers on the stair and in the throne hall. The
probes used a naked party, which tells nothing about tuning. If the war segments show it too hard, lower the People's
Att% to 15. Do not take the rock away.

## SUMMARY ROW

| D-221 | 2026-11-30 | DD-24 p1: the little ones' crack, a refuge the People cannot enter ("they cannot attack me") (decider) | (a): Giant 11084 and Elder Giant 11085 get the Cyclops's `attack2: [Phys, curve, Rock, 25]` (models already hold the boulder, `attack_ranged` bound); wild 11081/11082 unchanged; crack unchanged (refuge from clubs, not rocks; probes: today only the Cyclopes throw from the upper mouth, with the rock six Giants threw 97 in 60 s, deep in the long leg nothing attacks). check_monster_fit.py `REFUGES` (DD-24's mouths 1920,2112 and 1664,4480): stuck there is kept only for a body with a missile attack, else `fit.refuge_melee`; DD-24 0 stuck / 60 kept → into regressions.sh. playtest_crack step (Giant throws at the upper corner), D5 playtests, Q-D16 war segments. No rebuild. 80 % | A2 (rows), A7 (check, playtest, NOTES), A6 (D5 playtests), A3 (segments), orchestrator (regressions) |
