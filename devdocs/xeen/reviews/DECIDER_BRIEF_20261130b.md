# Decider brief, 2026-11-30 (b): DD-24's crack, a refuge the People cannot enter (D-221)

From [PLAYER_FEEDBACK_20261130.md](PLAYER_FEEDBACK_20261130.md), family F87: DD-24 p1 "they cannot attack me"
(picture `output/xeen_fb/p10_20261130/original/20261127-140947-xeen_dd24.png`, pose [2458.0, 4452.7, 823.3] yaw
3.095: the party stands in a narrow rock crack and burns a Giant pressed into its mouth with Fireball; the combat log
shows about 700 damage a cast on two or three monsters). One decider.

## Rules for the decider

The rules of [DECIDER_BRIEF_20261130.md](DECIDER_BRIEF_20261130.md) ("Rules for the decider") apply unchanged:
read-only except your output file, the answer shape (DECISION / WHY / WHO ACTS / REVERSIBLE / SUMMARY ROW), the
user's standing rules, scratch under `output/xeen_fb/p10_decider/`, game runs through `tools/heavy.sh 6` with
`--binary build-xeen/game/openyamm` (released from HEAD today 13:45).

## What the dungeon agent found (xeen-fb8-dungeon, 2026-11-30; verify what your answer rests on)

- The place is "the little ones' crack" in DD-24 Giants' Hall, 128 wide and 256 high, **built on purpose** too low for
  the People: D-47 Q26 and the approved graph call it "a refuge and the loop", and `playtest_crack.yml` asserts that a
  Giant stays out (`devdocs/xeen/briefs/dd24/L4/`, its NOTES.md, `level_generation/projects/xeen/dd24/gen.py`).
- DD-24's 30 People are placed friendly and turn on a blow or at war. Giant (row 11084) and Elder Giant (11085) fight
  in melee only; only the Cyclops (11083) has a second attack, a thrown Rock (`assets_dev/worlds/xeen/source/monsters.yml`).
  So a party in the crack kills the hall without being touched.
- The gate `tools/xeen/check_monster_fit.py` (D-185) skipped monsters that are friendly at load; it now counts them and
  reports DD-24's crack mouths (60 `fit.stuck`: 30 bodies at two mouths), nothing new on any other map.
- Tried and not installed: the crack rebuilt at 160 x 384 (fit.stuck 0). A Giant (300 tall, radius 100, capped 60)
  still stops in the first leg, about 100 along a 16-degree slope in 25 s; the cause is not found without engine work.
  Repro scenarios `output/xeen_fb/p10_dungeon/me/repro/dd24_crack_in.yml` and `dd24_crack_mouth.yml` against the stage
  `output/studio_cal/dd24/b_140527/stage`.
- Leashes (D-185's first remedy for penned monsters) come out at 185-600 for the groups by the mouths and would leave
  melee giants standing in their halls while the party shoots.

## The question

**D-221: what happens to the little ones' crack and the People who cannot follow into it?** Options the agent lists
(you may choose another):
- (a) Giant and Elder Giant get the Cyclops's rock throw (`attack2: [Phys, curve, Rock, 25]` in rows 11084 and 11085;
  lane A2). The boulder store's notes already speak of "the throwing rocks piled by the walls". It also changes D5's
  giants and MAW's balance for Xeen (`tools/maw/xeen_balance.py`, `tools/xeen/balance.py`). The crack stays a refuge
  from clubs, not from rocks. The agent recommends this.
- (b) The engine agent finds why the body does not walk the widened corridor, then the crack is rebuilt for the
  People (the refuge of D-47 Q26 is given up; cost of the engine work unknown).
- (c) Keep the refuge as designed and decline the pin (the two mouths become kept lines of the fit check with D-47's
  reason).

Consider: MM6-MM8 conventions (where do their melee giants stand when the party hides in a doorway, and which of them
throw), the user's "simple but fun" and "monsters guarding something", D-47 Q26's reason for the refuge, D-185 (a
monster that can neither reach nor be reached is a fault; here it can be reached), the player's wording ("they
cannot attack me": the complaint is that the fight is free), what MAW's solo players get from a free hall, and that
under (a) the fit check still needs its two kept lines. Say what the fit check does with the crack's mouths under
your answer, and whether the same rule applies to any other deliberate refuge in the Xeen world (name them if you
find any).

## Output

`devdocs/xeen/reviews/D221_DECISION.md`: the answer in the shape above with its summary row
(`| D-221 | 2026-11-30 | ... (decider) | ... | ... |`). Reply to the orchestrator with the row, your confidence and
anything the user should look at.
