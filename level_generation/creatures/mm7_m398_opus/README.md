# mm7_m398: MM7 skeleton warrior, hand-made (rows 397 A, 398 B, 399 C)

**INSTALLED 28 December 2026 on the user's word** (`opus_wave/install_leadg.sh`), with the old clip names kept as second names for published mods. Way back: `work/before_install/`. Every "not installed" below is older.

What makes him recognisable from 10 m: deep menacing lunge, left leg bent in front, right leg far behind; trunk and skull pushed forward; narrow gaunt skull with a dropped jaw under a round steel bowl with a tall thin
spike; a dented barrel of a cuirass with thick rolled gold rims, huge arm holes and ribs inside; bare two-tone upper arms above wide steel gauntlets; torn breeches, right leg bare from mid-thigh; wide boot tubes with bones
loose inside; one white-feathered arrow rising behind his left shoulder, one level at the right flank; broad straight sword across the front.

Decisions
- Raw bitmaps win over the masters: jaw open, helmet with one plain rim and no rivets, boots without rings.
- One world unit in the scripts is a metre (.00955 m per bitmap pixel). He faces -Y, +X is his left.
- Joints use the `B_*` names all shared gates read. On install the rows need `upper_body_root: B_Spine1` and look node `B_Head`.
- Every bone is rigid on one joint; only boots, breeches, neck and sinews blend. Cuirass, ribs and both arrows ride on `B_Spine1`.
- Sword and arrows are new files (`*_opus.glb`); the installed ones are also bound on three Rise of Baa rows and stay as they are.
- Blade in a blow: `swing()` in `scripts/clips.py` chooses forearm roll and wrist tip inside what a hand can do, with continuity over the clip. World directions that run along the forearm flipped the blade by 160 degrees.

Commands (all from anywhere): `scripts/all.sh` everything after a shape change, `scripts/gates_all.sh` every gate, `scripts/stopa.sh` and `stopa.py` the review sheets, `scripts/py.sh <script>` sculpt, `scripts/g.sh clips.py [clip]`, `scripts/g.sh export.py x work/export/mm7_m398.glb`, `scripts/g.sh export_props.py`, `scripts/film.sh <clip> <az:el,..> <step>`,
`scripts/pose.sh <name> <specs>` (beside the bitmap), `scripts/g.sh blow.py Attack 23` (numbers of the blow), `scripts/g.sh pole_scan.py 0:46` (which elbow side lets the blade reach its direction).

Paint: `scripts/paint.sh <project|merge|compose> [sets]`, grade in `scripts/tune.json`; `ready.sh` (deliverables and viewer data), `candidate.sh` (cook), `private_game.sh` and `game_round.sh` (game pictures), `vshots.sh` (viewer pictures).

Dark holes (28 December 2026)
- `compose.py` `holes()` with `tune.json` `holes.b`: holes run from the rim into the depth in the hue of their material, never black. Recipe: `opus_wave/lead_messages/ALL_dark_paint.md`.
- New paint into the finished GLB without touching a mesh: `DARK=b compose.py Body|Head` -> `work/dark/maps_b`, `work/dark/far.sh b` (far levels, then `levels.sh` and `scripts/swap_maps.py`) -> `work/dark/b_all.glb`, then `ready.sh` with `BODY=` and `HELD=`.
- Brightness jump at the level switches: `work/dark/jump2.py` on the films of `work/reduce/tmp/film.sh`.

Far levels (LOD1 to LOD3, December 2026)
- Triangles: LOD0 11,995, LOD1 3,579, LOD2 1,350, LOD3 889; shadows 1,200 / 999 / 599 / 349; sword 254 / 124 / 64 / 48; each arrow file 42 / 23 / 21 / 21. Every number is in `scripts/reduce/levels.json` and `held.json`.
- `scripts/reduce/`: `shape.py` (collapse of the soft and plate pieces; rolled rims, long bones, neck, spike, closed rib body, cheeks, helmet lid, LOD3 hand and teeth are built by hand; backs only where one looks through), `uv.py`, `bake.py` (small textures of their own; the rib body gets its picture by rays), `shadow.py`, `held.py` (sword, arrows), `assemble.py` (puts the levels into the LOD0 file without touching anything else).
- Order: `work/reduce/tmp/sh.sh 1 2 3`, `uv.sh`, `bk.sh`, `assemble.py`, `film.sh` (HANDOFF.md has the lines). Checks: `holes.py`, `frames.py` (every frame of every clip against LOD0), `geomgate.py`, `cmp.py`, `tri.py`, `blow_sheet.py`.
- A plain collapse fills the gold rims and lets the sky through the armholes; one step lower breaks as in `review/claude/lods_stop.png`.
- `ready.sh` and `candidate.sh` take the body from `BODY=<glb>` and the held things from `HELD=<folder>`. **Without them they write the old files with LOD0 only.** Final: `BODY=work/reduce/i.glb HELD=work/reduce` (absolute paths).

State: see HANDOFF.md.
