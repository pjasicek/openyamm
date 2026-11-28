# V-C2b-forge: finish the Forgemaster's arm-and-hand gate (sub-agent of V-C2b)

Repository `/home/pjasicek/github/OpenYAMM`. The lead (V-C2b) keeps `lanes/V-C2.md`; you keep
`level_generation/creatures/hh_lancer_claude/README.md` current (the resume point).

## Read first

- `level_generation/projects/hesper_hive/lanes/V-C2b_demon_brief.md` (the rules and goal you inherit, unchanged),
  `level_generation/creatures/CLAUDE_HUMANOID_NPC_PLAYBOOK.md` (quick start, Arm and hand gate).
- `hh_lancer_claude/README.md` sections "Gates (V-C2b demonfix3)" (resume point "Forgemaster, NOT finished"),
  "Gates (V-C2 demonfix2)", "Gates (V-C2 demonfix)", "Forgemaster silhouette". Gate runner:
  `output/hesper_hive/V-C2/demonfix3/tools/gate_all.sh <run> forge`.

## State

Round-1 Forgemaster still installed. Latest work run f4: Standing/Walking/Hit fail only on one L finger 3.07 mm off
the haft; L fist no longer through the haft (station moved to z 0.365); Fidget/Running L fist, Cast/Death release arm
clearance, slam arms 20.5/19.4 mm into the body, head 11.2 mm, forearm-twist flip at 3.06 s remain.

## Lead ruling on the slam grip (lanes/V-C2.md Open question 4)

The library slam slides both hands 50-60 cm along the haft. In Forge_Attack the grip gap and penetration must pass
against the whole haft surface (a grip region spanning the haft); the palm-direction check against one fixed grip
point is waived only for the frames where the hands slide (list them). Do not use the multi-station config that made
the gate call the held maul "inside the body". If a gate option is needed, add it as an opt-in key in your project's
config handling, not a change to the shared defaults, and document it.

## Goal and install

Every bound clip of the Forgemaster (Forge_Standing, Fidget, Walking, Running, Attack, Hit, Cast, Death, Dead)
passes on LOD0 or fails only on a listed, justified exception of the allowed kinds (stance, gait, library attack
motion, the deliberately sunk smoke stacks); no fault visible at fighting distance (hands or maul through the body,
head into the shoulders). Keep the slam's world path and its 1.75 s impact. Trace every clip at 48 fps yourself
(contact sheets in `review/`). Install: `scripts/assemble.py hh_forgemaster.glb` -> `tools/kc_apply.py build
hh_forgemaster.glb` -> `install`; then a windowed, minimized `--isolated` load of `hh_d08.blv` with
`--set debug.actor_models=true` and `grep 'load failed'` in its game.log (headless runs skip models); make_binding of
the stand-ins and build.py. Keep the KS death_rate.

## Rules

As the demon brief: heavy jobs only through `tools/vc2_heavy.sh`, one at a time; never kill a PID you have not just
checked with `ps -o pid,ppid,cmd -p <pid>`, never a parent or grandparent; no git, no Meshy, no C++ builds, nothing
into `assets_dev`; never leave region ramps on a material without a region mask. Work until done or about 300k
tokens. Final message under 300 words: DONE / pass counts before -> after / exceptions / INSTALLED (time) / trace
sheets / OPEN QUESTIONS / NEXT.

## Update for V-C2b-forge2 (lead, 2026-11-27 03:00)

V-C2b-forge reached 5/9 (merged run m1: Standing, Fidget, Hit, Death, Dead pass) and stopped at its context limit;
resume from "Next (resume here)" in `hh_lancer_claude/README.md` (tools `scripts/support_arm2.py` with the exact
`CandSigned` probe, `scripts/motion_fix2.py`; do not trust polish numbers from the old `gatesdf.ExactSigned`). Its three
calls are accepted: the grip-surface bounds fix (haft core to z 0.89), Forge_Death's R release at t 0, the Cast apron
ease (up to 16 deg) with the L hand held from 0.85 s. Remaining: Walking/Running forearms on the apron plates, the
Attack windup (L hand further along the haft away from the head, or the head leaning away; the twist flip at 3.06 s),
the two Cast leftovers; then fold everything into `motion_fix_forge.json`, switch assemble to `motion_fix2.py`, full
gate, trace sheets, install, windowed hh_d08.blv load, make_binding, build.py.

## Update for V-C2b-forge3 (lead, 2026-11-27 05:10)

V-C2b-forge2 installed 8/9 (05:03; Standing, Fidget, Walking, Running, Hit, Cast, Death, Dead pass with only allowed
exceptions). Only Forge_Attack remains (round-1 channels). Rulings on its questions:

- Q5 accepted: the forearm gauntlets count as part of their own arm in the gate (a config fix: fingers against their
  own gauntlet are self-contact, not the arm in the body); document it with the picture.
- Q1: a **regrip** is allowed: where the library slam would need more than 180 deg of L-hand roll, the L hand lets go
  and re-takes the haft turned over, blended over 2-4 frames inside the fast part of the swing (fingers open, slide,
  close), so no 172 deg one-frame pop remains. Start from run a9.
- Q2-Q4 accepted as taken.

Keep the slam's world path and 1.75 s impact; install only if nothing is worse than round 1; same install checks.
