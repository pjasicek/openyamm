# Hand-off, mm6_ske (lead G)

**INSTALLED 28 December 2026 on the user's word** (`opus_wave/install_leadg.sh`), with the old clip names kept as second names for published mods. Way back: `work/before_install/`. Every "not installed" below is older.

## 2026-12-28 14:10: DONE, accepted, `ready/` is new (this block replaces everything below)

- `ready/`: `mm6_ske.glb` 81de708e1788b1c7020a... (12,000 / 3,712 / 1,406 / 767), `mm6_ske_sword_opus.glb` 2f8ea5989c52842080a2..., `actors_rows.patch` (dry run clean), `sha256.txt`, `INSTALL.md`. The lead installs.
- Last correction: the mouth's dark body takes one light direction from the normal map, in the true frame of each face (`head_paint.py`, "light from"). A first version tilted the forward faces down and made the mouth black again.
- Checks on the final file, all clean (level 3, joints and see-through run by the coordinator): `work/reduce/cmp_1.txt` to `cmp_3.txt`, `joints_final.txt`, `see_final.txt`. Brightness against LOD0 .97-1.06 / .95-1.07 / .95-1.19, cover .99-1.01 / .95-1.02 / .93-1.04, least overlap .93 / .86 / .82, no new opening, 3 see-through rays as before.
- Known leftovers: LOD0 to LOD1 with the jaw at rest, the holes of A and B read 19 and 23 % lighter (`far_holes.py`; the gap behind the cheek is a pixel narrower, sockets and nose fit); LOD2 to LOD3 16 to 26 % darker (13 px head); on tier C the brown of sockets and mouth looks slightly olive beside the red bone.
- For a new game picture: `private_game.sh`, `candidate.sh`, `far_pose.py attack=Attack:14 running=Running:5 corpse=Dead:0`, `dark_game.sh`; delete `work/private_game` (10 GB) afterwards.
- Removed: `work/private_game`, `work/cand_*`, the raster cache, game pictures of the old head.

## 2026-12-28 12:30: DARK PAINT order, in work (lead: in one go to the final report)

Order: holes dark warm brown on all tiers (deepest 30 to 36, gradient to the rim), soft floor for the body's creases, LOD1 upper row like LOD0, final bakes, tests, full game round (day 1/3/5/10 m, Lord against the sky, tomb, attack, corpse, switches, shadows, all tiers), new ready/ (patch, checksums, INSTALL.md: old cutlass stays for Xeen, unit tests with old values), README, this file, folder under 2.5 GB, private copy deleted. Final report at most 10 lines, faults first, with `review/dark/before_after.png` (installed / before / after) and `review/reduce/levels_real_size.png`. One heavy job at a time.
- State before: `work/before_dark/` (maps, GLBs, geo_1..3, scripts). Paint LOD0 DONE: `head_paint.py` (settings `head.json` "hole"), `dark_floor.py` (body, cutlass and tier ramps), `tiermap.py`.
- LOD1 upper row now reaches into the bone (`far_head.json` "upper"): only 21 corners of Teeth.up moved, charts kept.
- Far pictures: `far_paint.sh` (through wave_heavy with LOCAL=1, 12 GB). Then `export_paint.py`, `export_far.py`, `check_glb.py`, `head_proof.py`, `far_cmp.py 1..3 all`.
- Viewer pictures: `LOCAL=1 wave_heavy.sh g 6 scripts/dark_shots.sh`, `dark_sheet.py`. Never set TMPDIR for Chrome (path too long).

## 2026-12-28 11:50: shapes finished, WAITS for the warrior's dark-paint values (`opus_wave/lead_messages/ALL_dark_paint.md`)

No final bake, no compose before the lead sends them. `ready/` is STILL the old head: do not install. This block replaces everything below that says 138 rays, "charts do not match" or "folder 2,680 MB".
- LOD0 `export/mm6_ske.glb` 88226348d9756101..., 12,000 triangles, no far levels in it. The dark sheet now has a front and a back (two triangles each, the same four outer corners, its middle pair of corners unused) and its foot is 3 mm wider on each side. Rays 138 -> 3. Pictures: `scripts/sheet_back.py` -> `work/head/back.png`, `mouth_gap.py` -> `work/head/gap.png`.
  Put into frozen with the old texture places (`head_mouth.py`), so the paint in the export still fits; the backs of the sheet share the texture places of the front.
- Far shapes: `far_head.json`; charts `far_uv.py 1 2 3` match the shapes. Teeth of every level are own bows; `far_bake.py` TEETH = .75 pulls their paint to one light tooth colour. **That line has never run: check it at the first bake.**
- Plain-colour tests, no paint: `far_face.py` (teeth, eyes, dark at switch size) and `far_cmp.py <level> all flat` -> `work/reduce/cmp_<level>_flat.txt`; `far_strip.py flat` -> `review/reduce/attack_shapes_<level>.png`.
- Results, every frame of every clip, four sides (12:00): cover against LOD0 .99-1.01 / .95-1.02 / .93-1.04, least overlap with the level above .93 / .86 / .82 (old head .93 / .86 / .83), skull to neck at least 1.8 mm on every level, shadows stand out at most 10 / 13 / 25 / 25 mm.
  Tooth rows at the switch, area against LOD0: LOD1 1.08-1.22, LOD2 .90-1.04, LOD3 .86-1.15; same light and dark as LOD0 on LOD1 and LOD2. Weakest: LOD3 with the jaw open (dark .76-.79 of LOD0, 13 px head).
- Not tested: anything with paint on the far levels, brightness at the switch, all game pictures with the new head.
- **Next:** paint with the warrior's values (LOD0 first, `head_col.sh`; it makes `work/raster_Head_2048.npz`, 121 MB, again), then `far_all.sh`, then steps 1 to 4 of "Next command" below.
- Removed: `work/v2`, `work/v3`, `review/ingame/before_fight`, the raster cache.

## Order in force (lead, after the stop at 12:00)
No final bake and no compose until the lead sends the warrior's dark-paint values. Now: (1) dark sheet seen from behind, below, three-quarter back in Standing, Attack, Hit, Death; back side or shallow pocket if one sees through; no more than 4 see-through rays, at most 12,000 triangles.
(2) far shapes and charts in grey, every clip, attack first; tooth rows light at the LOD1 switch (own light geometry, flat light paint). (3) folder under 2.5 GB, only own files. Then stop and report in at most 8 lines. One heavy job at a time.

## 2026-12-28 12:00: STOPPED by the lead's order in the middle of the far levels; head accepted, both small spots done on LOD0

**On resuming read `opus_wave/lead_messages/ALL_dark_paint.md` first.** Nothing is running, no private game copy exists, nothing was installed. `ready/` is STILL the old head (part 2): do not install it.

The order: two small spots on the head, then far levels LOD1 to 3 and shadows with the new head straight through to one final report (at most 15 lines, faults first, `review/reduce/attack_every_level.png` and a real-size switch picture).

**Done: LOD0, `export/mm6_ske.glb` 6fd65c1d... (12,000 triangles, no far levels in it yet)**
- Gap behind the molars: a dark sheet across the back of the mouth from jaw branch to jaw branch (4 triangles, the last six corners of Dark.mouth, on the Jaw bone; `head.json` mouth "sheet"; `rig.py` weights). `mouth_gap.py` -> `work/head/gap.png`: no background from 0 to 60 degrees, not seen from the side, also with the jaw wide open.
- Jagged outline: cause was too few triangles at the nose bone and the temple. `head_fine.py` keeps the accepted skull, takes 90 triangles from the dome and gives them there; six corners set by hand on the crest of the nose (`head.json` "fine"). `head_edge.py [nose]` -> `work/head/edge.png`; outline in side view off by at most 1.0 mm (99 %), before 1.8.
- Checks: skeleton, bind matrices, 9 clips, body primitive, body pictures identical (`head_proof.py`), check_glb without FAIL, clearances as before or better (`work/head_clear.txt`), skull x jaw 1.1 mm in Hit f5-7 as before.
- `holes.txt` counts 138 rays, before 4: nearly all at the back of the new sheet, which has one side only (seen from behind or below, as open as it was before). Not looked at in a picture yet.
- Not done on LOD0: game pictures at 1 m and 3 m (Lord against the sky), 10 m eyes.

**Half done: far levels**
- `far_body.py` (ran once, do not repeat): the accepted bodies without the old head, `work/reduce/body_<level>.npz`. `far_head.py` + `far_head.json` put the new head on: `geo_1..3`, `geo_s0..s3` are current: 3,712 / 1,406 / 767, shadows 1,240 / 1,050 / 552 / 338.
- Shapes looked at in grey only (`work/tmp/far_grey.png`, `work/tmp/fg.py`; with textures `work/tmp/fv.py` -> `far_heads.png`). Skull by plain quadrics (weights were worse), from level 2 on as one closed skin; jaw of level 2 and 3 a loft; teeth two bows.
- **Charts (`uv_*.npz`) and pictures (`work/reduce/maps/`) do NOT match the shapes: the chain was ended in its chart step.** `far_gain.json` still holds the values of the old head (copy in `work/before_spots/`).

**Next command:** `scripts/far_all.sh` in the background with a log (charts, bake, brightness, second bake, every frame of every clip; `QUICK=1` leaves out the comparison). Then:
1. `work/tmp/fv.py`, look at the heads; brow, sockets, eyes, jaw and light tooth rows readable on every level; brightness in `work/tmp/parts_2.txt`; `far_joints.py 1 2 3`, `far_shadow.py`.
2. `export_paint.py` (needs `work/fields.npz`, which is there), `export_far.py`, `check_glb.py`, `head_proof.py`.
3. `private_game.sh`, `candidate.sh`, `far_pose.py`, one short round (day, tomb, switches, 10 m eyes, 1 m and 3 m), then delete `work/private_game` by its full path.
4. `review/reduce/attack_every_level.png` (after the pattern of `far_strip.py`) and the switch picture; `ready.sh`, new INSTALL.md (old cutlass stays, Xeen uses it; name unit tests with old values), README "Far levels", this file.
5. Folder is about 2,680 MB without panel folders, limit 2,500: `work/raster_Head_2048.npz` (121 MB) and `work/fields.npz` (97 MB, needed for every export) can be made again; `work/before_spots/` can go at the end.

## 2026-12-28 10:45: new head after the installed skull, done up to LOD0; waits for the lead's and the user's word

`export/` holds the body with the new head, LOD0 only (12,000 triangles). `ready/` is still part 2 with the old head. State before: `work/before_head/`. Pictures: `review/head/1..4`. Nothing is running.
- Next, only after the lead's word: far levels (far_parts, far_uv, far_bake and far_joints know the old head's parts: Cheek.L/R are gone, Teeth.low is new, the head's vertices now stand behind the body's), then `ready.sh`.
- Way: `head_src.py` -> `head.sh` (`head_geo.py`, `head_thin.py`, settings `head.json`) -> `head_bake.sh` (UVs about 12 minutes) -> `head_col.sh new` (`flat.py`, `head_look.py`, `head_paint.py`, `tiermap.py`) -> `export_paint.py` -> `candidate.sh`,
  `private_game.sh`, `head_game.sh`, `head_sheet.py`. Only the mouth body changed: `head_mouth.py`. Only the paint: `head_col.sh`. Checks: `head_same.py`, `head_proof.py`, `head_clear.py`, `panel2.sh`, `gates.sh`, `holes.sh`.
- Removed to save space, made again by themselves or in a minute: `work/raster_Head_2048.npz`, `work/head/look.npz` (both by `head_col.sh new`), `work/fields.npz` (`fields.py` before `panel2.sh`).
- Never run compose.py for Head again: it would write the old head's paint.

**28 Dec, 06:25: part 2, the far levels, is built, tested in the game and in `ready/` (glb 69d48546..., INSTALL.md, sha256.txt). Installation is the lead's.**
- Body 11,976 / 3,712 / 1,407 / 767, shadows 1,241 / 1,049 / 551 / 337, cutlass 1,189 / 589 / 290 / 140. How they are made, what limits them and which script tests what: README, "Far levels". Pictures: `review/far/`.
- LOD0, clips, skeleton, LOD0 textures identical to part 1 (`work/far_files.txt`; reference `work/before_reduce/`). Every frame of every clip: `work/reduce/cmp_1.txt` to `cmp_3.txt` (raw numbers beside them as npz), `work/far_joints.txt`, `work/far_flicker.txt`.
- Next change to form or paint of LOD0: `export_paint.py` alone writes a file WITHOUT far levels; run `far_all.sh`, then `export_paint.py`, `export_far.py`.
- Known: LOD3 up to 18 % lighter than LOD0 in Death f21-24 from one side, LOD2 14 % fewer light pixels on the Lord in the tomb, the outer shin bone dotted at 1 px on LOD2. `work/private_game` is deleted, no job is running.
- The next game round needs `private_game.sh` and `far_pose.py` again (deleted). Part 1 (four small repairs after panel 3): settings in `rig.py` FIST, `work/gaits.json` "raise" (`floor_fit.py write`), `death.py` ROLLL and HL, second `glide` pass for Death; state before it: deleted.

**28 Dec: the repair after panel round 2 (the last round) is built, exported and measured.**
Findings: `review/panel2/panel.md` (never change panel1 or panel2). State before this repair: deleted. Order of the tools: `shape2.py` -> `fields.py` (partuv_venv) -> `exact.py` -> `g.sh compose.py -- tiermap.py` (paint only) -> `export_paint.py` -> `gates.sh`, `panel2.sh`, `panel.py`, `bodycheck.py <clip>` (one clip per process), `holes.sh`, `path.py`, `widths.py`, `blow.py`, `rest.py`, `opus_wave/check_glb.py` -> `candidate.sh`, `private_game.sh`, `game_set.sh ""` -> `films.sh`, `views.sh`, `stopb.sh` -> `ready.sh`.

Before -> now, on the final export:
- 17 feet: turn per frame 180 -> 13 / 17 / 21 degrees (walk / run / sprint); heel in the shin -> at least 2.1 mm apart, keys and half keys. 18 worst toe gap 14 to 18 -> 3.3 mm (inner toe 4.8, at rest 4.0).
- 16 hand on the way back f24-28: 41/0/49 -> 26/34/41/49/56 mm per frame. 15 free hand f10-12: 160/248/40 -> 82/67/35 mm.
- 4 closed without change: three earlier clocks gave the victim no wider blade at f16 and cost 14 to 30 % of the point's speed at the hit.
- 19 corpse: fingertips 46 -> 0 mm, palm 100 -> 58 mm over the floor, elbow 3.6 mm from the ribs. The right foot rolls earlier in the fall (2.2 mm heel in the shin gone).
- 10 Lord in the tomb at 5 m, brightest 3 % (wall 12): forearm 22 -> 39, upper arm 39 -> 44, guard 27 -> 37; knuckles and teeth only a few pixels. Forehead 30, ribs 17, blade 50 as before.
- 14 neck from the front, true cuts: median 6.2 -> 7.4 px, narrowest 5.4 -> 6.7 (sprite 8.0). 5 fingers .60 mm inside -> .11 mm outside the hilt. 7 blade .6 mm in a rib -> .1 mm clear (f29), else 1 mm and more.
- Kept: heel steps 32 / 70 / 79 mm (30 / 69 / 77), edge 5 to 20 degrees off at f16-20, reach 1.26 m, corpse contacts, fall, wrist. Holes: 1 ray of 2.96 million.
- `ready/` is the export of 28 Dec 02:29 (sha256.txt). `work/private_game`, `work/v1`, the raster caches and `work/maps/keep_*.npz` are deleted: the next game round needs `private_game.sh` again, the next `compose.py` must run for Body, Head and Sword together (it writes both anew). Folder 2.4 GB. Nothing is running.

| What | Where |
| --- | --- |
| Painted candidate | `export/mm6_ske.glb`, `export/mm6_ske_sword_opus.glb`; the same files with the row patch and checksums in `ready/` |
| Pictures | `review/stopB/` (1 day beside installed and sprite, 2 heads, 3 attack, 4 back, 5 tomb, 6 cutlass, 7 eyes at 3/5/10 m, 8 head at sprite size, 9 to 13 `views.sh`, far preview), all of the last game round in `review/ingame/<name>`, viewer comparison in `review/claude/` |
| Checks on the last export | `work/gates.txt`, `work/holes.txt`, `work/panel2.txt`, `work/panel.txt`, `work/bodycheck.txt` + `work/tmp/bc_<clip>.txt` |
| How the paint is made and in which order | README, "Paint (STOP B)" |

## Next step
Nothing is open here. The lead installs with `ready/INSTALL.md`. Changes to the paint: `scripts/tune.json`, then the order in the README, then the far levels again.
