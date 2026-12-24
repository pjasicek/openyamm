# Attack review, 2026-12-24: brief for six advisers (read only)

You advise; you do not change anything. No edits outside your one report file, no installs, no git writes, no builds, no game runs. Do not start other agents.

## What the user said
- Elven warrior (mm7_m218): "check this attack animation if it makes sense - it should be more of a lunge or stab or something with the spear, pointed to the victim."
- Mercenary (mm8_m656): "also check the motion of the mercenary, like the slash isnt looking good, the motion overall, like idk".
- The user's pictures: elf near .73 s (spear across the body, both arms crossed over it); mercenary in the attack with the arm straight ahead and the blade lying across his body, pointing to his own left.
- The user's wish ranks above the original sprite where the two differ.

## Material (all in this folder unless a path is given)
- Film sheets of the installed models, each frame labelled with number and time: `elf_attack_front_quarter.png`, `elf_attack_side.png`, `elf_attack_blow.png`; `mercenary_attack_front_quarter.png`, `mercenary_attack_side.png`, `mercenary_attack_blow.png`, `mercenary_walk.png`, `mercenary_run.png`, `mercenary_hit.png`, `mercenary_fidget.png`.
- Numbers per frame (30 fps, metres, x = his left, y = towards the victim, z = up): `*_numbers.txt`, made by `trace.py` (any clip: see its first line). `film.py` makes more sheets (set `BOX=440,160,1068,730`); the review server on 8912 is running; write new sheets to your scratch folder.
- Original sprites: elf `../../mm7_m218_opus/review/inputs/native_attack{0,1,2,4}.png`; mercenary `../../mm8_m656_opus/review/native_*.png`.
- Projects: `../../mm7_m218_opus/README.md`, `scripts/solve.py` (attack), `scripts/attack_keys.json`; `../../mm8_m656_opus/README.md`, `scripts/clips.py` (attack, walk, run), `work/donors.txt`.
- Animation library: `/home/pjasicek/github/OpenYAMM/anim_library/` (sets such as `humanoid_set/2Hand Spear`, `1Hand`, `Armed`, `Armed-Shield`, plus Mixamo and Meshy clips), index: `../../claude_shared/gltf_venv/bin/python ../../claude_shared/anim_library/build_anim_index.py find --weapon spear --text attack` (also `--help`). MM9 and Legends of Might and Magic donors: `../../claude_shared/anim_library/donors/DONORS.md` and the `.yml` beside it. Rule of choice: `../../ANIM_LIBRARY.md`.
- Never search the whole disk; stay in these folders. A light Python script is fine (no Blender unless you cannot do without it, then through `../heavy3.sh 8`).

## Fixed conditions
- The game applies the hit at about .88 s for the elf and .50 to .63 s for the mercenary; `impact` in `actors.yml` can move a little with the clip. The victim stands straight ahead at close range (about 1.2 to 2 m).
- The body stays on its spot in the game; a step forward must be taken back within the clip. The clip starts and ends in the standing pose.
- Elf: he carries the spear in the left hand at his side, point down and behind him; he is lightly built, bare foot, with a loincloth. Mercenary: sword in the right hand, upright before the shoulder; wide shoulder plates, horned helmet, stiff studded skirt with tabs, scabbard at the left hip.

## Report (at most 60 lines, to `report_<your name>.md` here, and the same as your answer)
1. Verdict: does it make sense, and what exactly is wrong, with frame numbers and measurements. Say what is good and should stay.
2. What it should be: the motion in phases with times, and for each phase weapon direction and height, hands, trunk, hips, feet, head.
3. How to get there: best donor clips by name, that you have looked at or measured yourself, or our own keys; what to change in which script; risks (hands, wrists, plates, cloth).
4. Three to five measurable limits that a new version has to meet.
5. What you did not check.
