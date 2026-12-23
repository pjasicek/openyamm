# MM8 ragged human `mm8_m620` (Opus wave)

A poor but healthy peasant: open torn vest, bare chest, torn trousers, cord belt, short boots, tousled dark hair, bare fists.
Ids 166, 167, 168 (`bedraggled_a/b/c`); 16 placed by hand, one spawn map. Replaces the installed `Bedraggled` GLB (9,000 tris).

**State (2026-12-23): INSTALLED after the lead's word, all worlds validated, waiting for the user's look and for the lead's regression case.**

## Decisions

- Body: MakeHuman body shaped to the master's proportions (`face_targets.json`), sculpted anatomy on top. Vest and trousers: cloth simulation
  over the body, then cut to a ragged outline (`isocut`), so every torn end is a clean geometry edge; folds are placed by hand in `tear.py`.
- Cloth simulation: keep the self-collision distance well below the edge length. At 4 mm it pulled 30 cm of cloth together by 40 %
  and every hem flared (`simtest.py`). `shrink` and a rest shape key had no effect in this Blender, so folds are sculpted.
- Limbs: `high.py` adds girth to upper arms, forearms and calves (up to 11 mm); the base body was thinner than the master.
- Skin under cloth is removed 30 to 90 mm behind every edge (`hidden()` in `low.py`) and its borders are capped inside the body. Both garments are
  fully lined, each trouser leg has a cloth disc above the knee (a view down a tear must not leave through the hem), boots are closed. `see.py prune`
  drops only the inner faces no view reaches.
- 74 joints: 3ds Biped layout, twist joints, finger joints, `B_x_Elbow` (turns half as far as the forearm, else a bent elbow folds), two-link chains
  for the vest's skirt and the cord ends.
- Tier colour belongs to the vest only: A green, B blue, C greyish pink, from the native palettes. The native ramps are black in the lower half and flat in the
  upper, so the weave vanished in them; `compose.py` builds each ramp from the native cloth colour and the vest's own brightness (`tune.json`, `dye`).
- UVs are frozen (`uv.py`; body 109 charts, 72 % used; head 113 charts, 68 %). The slit between the lips was closed afterwards with a dark cap on a free spot of
  the head atlas (`mouth.py`), nothing else moved.
- Paint: nine sets of pictures by Codex over renders of the detailed model (`references_repaint/`, 34 pictures). The shoulder has its own oblique set,
  because the chest and arm pictures both end there. `project_paint.py` prints the weak share per material, `weak.sh` shows it on the model.
- Vest armholes: `armpit.py` gives the lower teeth to the trunk. They hung on the arm and were pulled out into spikes (5.9 times their length in Death; now 2.2 at most, `stretch.py`).
- Cloth no picture saw well (tops of the shoulders, inner thighs, linings) gets the weave of a well seen place at its true size (`weave()` in `compose.py`).
- LODs (`lods.py`, `far_maps.py`): LOD1 is the plain collapse and shares LOD0's maps. LOD2 and LOD3 have a triangle budget per part, their own UVs and their own maps (1024 + 512 px head,
  512 + 256 px head). Reason: after the collapse the triangles of LOD2-3 still pointed into LOD0's atlas, but at places painted for something else (LOD3: 22 % of the hair, 6 % of the face more
  than 30 mm off), which gave the light triangles, the second hairline and the black specks. `far_maps.py` reads every texel from the nearest LOD0 point of the same part that faces the
  same way and can be seen; the front of the face is read straight from the front.
- Also at LOD2-3: the head and the body keep the same points round the neck (25 and 12), hands are a mitten and a thumb (hulls), tears become skin coloured patches (small ones and all of LOD3's
  are drawn shut), waistband and cord step back under the vest (they showed through it as dark dashes), all lining twins are kept. Four influences at every LOD: `see_through.py` reads only four.
- Strap gap at LOD2-3 (installed 2026-12-23): without its lining the vest stood off the shoulder and sky showed between. `hem()` in `lods.py` folds the rim of the shoulder, neck and front opening down onto the body
  (110 and 77 triangles, weights of the rim); the armpit is left out, there the rim would follow the arm and stick out as a flap. `SHOULDER`: how far the skin steps back under the strap; too little and it shows through in Attack.
  Tried and dropped: a coarse lining sheet turned inwards. It does not follow the cloth closely enough: 1,400 to 14,000 see-through rays per million. Single turned copies (`cover.py`) stay the way.
- Face tone: `clean_face()` in `compose.py` lifts the sooty places by the brows and in the cheeks and paints the slit between the lips dark (`tune.json`, `lift`).
- Stand: weight on the right leg, pelvis lower on the free side. Walk and run steps shortened (`step`) to the speeds the game moves him at.

## Clips and donors

Exact library clips: `work/donor_clips.json` (git-ignored). P = the MM9 male peasant rig, G = the LoMM stone golem rig, B = the LoMM base human rig.

| Clip | Donor | Why |
| --- | --- | --- |
| Standing 3.0 s | P, first stand | relaxed split stance; knees opened, breathing added |
| Walking 1.2 s | P, third walk, steps at 80 % | plain peasant walk |
| Running 1.03 s | P, run, steps at 85 % | a real run |
| Attack 1.53 s, contact 0.90 s | P, first unarmed attack | straight right: guard, coil, one straight line to the target; the rear heel lifts and the pelvis follows |
| Hit 0.8 s | P, first recoil | reels back with the arms up, like the sprite |
| Fidget 3.37 s | P, first fidget + own arm solve | the sprite coughs into his fist |
| Death 1.47 s, Dead | P, first death | doubles over, thrown back, lies on his back, like the sprite |

Tried and not taken (films in `review/audition/`; `clips.py AttackB` and so on): G first attack (body hook at hip height, the head drops 0.4 m
in one frame), G second attack (left hook with little reach), P second attack (two punches, the second would land without damage), G recoil,
G alert pose, B fourth death (3 s, too long for a peasant).

Hands are never copied from the donor: they are solved from the forearm, finger joints curl from the relaxed hand to a fist.

## Commands (from `scripts/`)

- `b.sh <GB> <script.py> [args]`: one Blender script through the shared queue, log in `work/logs/`.
- `b.sh 4 body.py`, `suit.py`, `sculpt.py`, `hair.py`: body, garment base, detailed skin, hair.
- `all.sh cloth` (simulate and tear), `all.sh tear` (tear only), `all.sh` (from the parts on): high mesh, game mesh, rig, clips, see-through test.
- `check.sh`: motion gate (`gate.py`), films (`film.py`), trajectory plot (`traj.py`).
- `sheet.py` (gltf_venv python): STOP A sheets beside the masters. `cull.py`: views as the game draws them, holes in magenta.
- `r.sh <GB> <script.py> [args]`: the same on the second machine when its slot is free.
- `see.py`: looks for openings the game would show the world through. `donor.py`: donor clips to `work/` (git-ignored; donor files never leave the library).

- `project_paint.py` (4 minutes) after new pictures; `final.sh [nomaps]`: maps, GLB, three tiers, LODs -> `export/mm8_m620.glb`; `views.sh <glb> <tag> [a|b|c]`: review renders;
  `wax.py`: skin check; `../../opus_wave/check_glb.py` and `see_through.py` on the export.
- `armpit.py` rewrites the weights of `rig.npz` and `rig_split.npz` from the `*_before_armpit.npz` copies; `stretch.py`: edge stretch per clip; `mask_check.py`: dye mask coverage;
  `view.py ... lod=1|2|3` renders a reduced mesh; `KEEP=1 final.sh`: only textures changed, no new search for openings (`cover.py` refuses if the mesh did change).
- `far.sh`: new UVs and maps of LOD2-3 -> `work/lod/baked.glb` (part of `final.sh`). `uv_gate.py <glb>`: share of a reduced mesh that reads paint meant for another place.
- `far_round.sh`: new LOD2-3 only, from `work/lod0.glb` to the export (`lods.py`, `far.sh`, `cover.py`, `far_cover.py`). `gap_faces.py`: sky seen where LOD0 has none, all clips, 32 views. `shoulder_look.py`: close-ups, sky magenta.
  `strap_sheet.py`: game shots of `froz.py`, installed beside candidate. `install_model_only.sh <backup>`: installs the export without `actors.yml`, after the lead's word.
- `backup.py`, `verify_backup.py`, `install.sh`, `restore.py` (puts back only our five rows). `CAND= shoot.sh <name> near attack dead`, `CAND= WORLD=xeen shoot.sh <name> placed`: the installed files.
- `candidate.sh` cooks the export with the new bindings (`bind.py`) into `work/cand/cooked`; `shoot.sh <name> [day fight look lod2 lod3 near near0 near2 near3]` shoots it in the game (`near*`: HUD off, heads and hands;
  a number forces that LOD). Installs nothing.

- `holes.sh`: shared see-through test on all LODs -> `review/see_through.txt`. `final.sh` also runs `cover.py`, which turns copies of the few back faces that rays still reach.

LODs in bent poses (needs the game, HUD off):

- `froz.py <glb> <tag> [lods] [frames]` films frozen frames with forced LODs, `bend_sheet.py <tag> <out.png> [frames] [views] [LODs]` makes the sheet (`review/`).
  `ingame.py --mount <dir>` adds a mount, `--around up|low` films one monster from four sides.
- `bend_gaps.py <glb> [LODs] [--pic clip:sec:azimuth:elevation out.png]` compares each LOD with LOD0 over all clips (needs `work/dash/ras.so`, built from `ras.c` with
  `gcc -O3 -march=native -shared -fPIC`). Gaps per mille: LOD1 0.04-0.05, LOD2 0.8-1.1, LOD3 5.6-6.5, on LOD3 also slimmer outlines. "layer" is not reliable on LOD3: large triangles get the wrong part name.

Head movement in the gaits: `QUIET` in `clips.py` sets how much of the turn, nod and side lean of chest, neck and head stays. After `clips.py Walking Running`:
`swap_clips.py <glb in> <glb out> Walking Running` writes the two clips into a finished GLB (nothing else changes), `verify_glb.py` compares, `bob_here.py` measures with the lead's `bob.py`,
`r.sh 5 bob_strip.py <folder> tag=glb=clip ...` and `bob_sheet.py <folder> <out.png> walking|running` draw the strips.

## For the lead: regression case

`mm8_bedraggled_human_actor_models_keep_civilian_roles`, `game/outdoor/HeadlessOutdoorDiagnostics.cpp:13721-13738` (it refuses an `Attack` clip and expects node `Bedraggled`,
`B_R_Finger42`, `Walk2` and seven clips). New values:

- mesh node `Peasant`, three LOD meshes beside LOD0; `B_R_Finger42` exists as before; 74 joints; variants `bedraggled_a/b/c`; no attachments.
- eight clips, no `Walk2`, no `Cast`: Standing 3.0 s, Walking 1.2, Running 31/30 (1.033), Attack 46/30 (1.533), Hit 0.8, Fidget 101/30 (3.367), Death 44/30 (1.467), Dead 1/30.
- roles: standing Standing, walking Walking, run Running, attack_melee = attack_ranged Attack, hit Hit, dying Death, dead Dead, fidget Fidget, cast Standing.
- strides 1.41 (walk) and 2.5 (run); blow at 0.90 s in both attack roles (native action 14 ticks = 0.875 s, ratio 1.03); scale 121.6 (standing 1.786 m = 217.2 units as before).

## Installed

`assets_source/worlds/mm8/models/mm8_m620.glb` (cooked into `assets_dev`) and five rows: `Bedraggled Human (peasant) A/B/C` in MM8's `actors.yml`, `Xeen Nathan` and `Xeen Sky` in Xeen's
(both stand in the cells of `xeen_dd09`). Backup `work/before_install/` (git-ignored; `verify_backup.py`). Undo: `HANDOFF.md`.

## Reduction installed 2026-12-23 (`scripts/reduce/`)

- **The installed file is `work/reduce/final/mm8_m620.glb`** (sha256 06a517fe...), no longer the export: a rebuild or `install.sh` brings the heavier mesh back. Afterwards run `scripts/reduce/final_m620.sh <out.glb>` and install that.
  Backup of the state before: `work/reduce/before/{source,cooked}`. `actors.yml` was not touched; Xeen's rows Nathan (skin A) and Sky (skin B) use the same file.
- Triangles, old -> new. Colour: LOD0 11,844 kept byte for byte; LOD1 6,203 -> 6,029; LOD2 3,300 -> 2,600; LOD3 2,000 -> 1,800. Shadows: 11,687 -> 5,979, 5,840 -> 2,115, 2,771 -> 1,668, 1,540 -> 1,322, UV and normal doubles joined.
- LOD0 limit test (2 mm, 15 degrees): only 1.6 % would go. LOD1 lost only triangles that no picture of any clip shows (`unseen.py`); a real collapse to 5,717 looked fine but opened slits at the cloth rims (2,995 open rays against 692).
- LOD2 (`a1.json`) and LOD3 (`a5.json`) are the project's own far builders with smaller budgets, strap repair and own maps, fitted back onto LOD0 (`fit.py`). The `cap` leaves room for the turned back faces that close
  waist and trousers: LOD3 with cap 1,600 had 1,326 open rays, with 1,800 it has 149 (before the reduction 360). LOD2 405 (808). Strap gap at the shoulder, LOD3: 10,447 pixels (19,718).
- Against the level above (old values in brackets): LOD2 IoU .952 (.958), mean 16.0 (14.8); LOD3 .956 (.955), 12.5 (12.9). Sheets: `review/reduce/`; both installed models in one game run: `review/reduce/installed_both.png`.
- Unused budgets of rejected attempts in `scripts/reduce/`: a2, a3, a4, k3, k4, s1.
