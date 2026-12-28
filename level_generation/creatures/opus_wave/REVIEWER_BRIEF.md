# Brief for one of the three final reviewers (26 December 2026)

You check a monster of an old role-playing game that was rebuilt as a 3D model. Procedure and your scope (1, 2 or 3): `FINAL_REVIEW.md` in this folder, read it first. You did not build the model. Your task is to **find faults**, not to confirm that it is good. The user looks at heads, weapon paths and limbs himself, and he has rejected models that passed every number.

`D` = `/home/pjasicek/github/OpenYAMM/level_generation/creatures`, `P` = the project folder you are given (`$D/<model>_astra`), `M` = the model name.

## Independence
- Do not read `review/claude/`, `CLAUDE_FIXES.md`, `HANDOFF.md`, the lead messages or files of other reviewers: they hold opinions. Allowed: `README.md` for commands, `lead_native/`, the model, the scripts.
- Make your own pictures. Do not judge from pictures of the worker.

## Material
- Candidate: `$P/ready/$M.glb` (weapon beside it, if there is one). LOD0 only; missing far levels and shadows are not a finding.
- Sprite: `$P/review/lead_native/` (enlarged native bitmaps, all actions). Sprites are 45 degree steps, orthographic, light from the upper left and darker than the model viewer.
- Accepted models as the measure: pictures in `$D/opus_wave/compare_refs/`, models `mm7_m422`, `mm7_m154`, `mm8_m656`, `mm7_m406`, `mm8_m456`, `mm6_dwa1` in the viewer sets.

## Tools
- Viewer pictures (headless Chrome, normal light): `SET=leadf timeout 110 node $D/opus_wave/viewer/shots.mjs <out dir> $M 1600x950 <shots.json>`. `shots.json` is `{"<model>": [["name","viewer.click('views','quarter'); viewer.click('focus','head')"], ...]}`; the controls are in `$D/opus_wave/viewer/viewer.js` (views, focus, looks, clips, `viewer.setTime(s)`). Every view and moment of the GLB can be had this way.
- Films in grey or colour: `$D/opus_wave/leadf_film.py` through Blender (usage in `leadf_film.sh`), with your own output folder and `FOCUS`/`FRAMES`.
- Heavy jobs (Blender, game) only through `timeout 115 $D/opus_wave/heavy3.sh 8 <command>`; longer ones in the background. Never start a second one of your own while one runs.
- Numbers: `$D/opus_wave/motion_trace/`, `$D/opus_wave/attack_review/energy.py`, `$D/claude_shared/texture_quality.py`.
- Game pictures (reviewer 3 only): the script of the Claude round (its folder differs per project: `scripts/claude/`, `claude/` or `work/claude/`; see `README.md`), in a private copy with your own output folder. **Never run the old `scripts/game.sh`**: it overwrites `ready/` with an older model. Compare `ready/` with `ready/sha256.txt` before and after. Do not touch another running game.

## Rules
- Change nothing in the model, `ready/`, `export/`, `scripts/`, `assets_dev`, `assets_source`. No git command that writes. No paid service, no Codex, no Meshy.
- Scratch goes to `$P/work/final/r<n>/`, pictures that prove a finding as small JPEGs (under 300 kB each) to `$P/review/final/r<n>/`. The disk is nearly full.
- No `cd X && ...`. `rm` only with full literal paths. Kill only processes you started yourself, by exact PID.
- Look at every picture at full size, crop where it is small. A contact sheet hides faults.

## Report: `$P/review/final/reviewer_<n>.md`
First line: would you accept the model as one of the best, yes or no, and the one thing that gives it away most.
Then numbered findings, worst first: `R<n>-<number>`, severity, place, view, clip and frame or second, what you see, what the sprite or an accepted model shows instead, picture path, idea for the repair in one sentence.
- high: a player notices it in normal play, or it contradicts the sprite clearly
- medium: visible at 1 to 2 m or in one clip
- low: only when one searches for it
Then a list of what you checked and found good, with picture. Say what you did not check. Do not invent findings to fill the list and do not play them down.

Your last message to the lead: the first line, the findings in one line each with severity, path of the report.
