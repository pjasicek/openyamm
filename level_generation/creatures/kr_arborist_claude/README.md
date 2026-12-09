# kr_arborist_claude: the Arborist (Kore lane C, line C-07)

A Gardener elite (b01, `source/concept_crop.png`): a tall thin machine biped with an egg-shell hood, one cyan eye and
hoof feet, carrying a pole saw upright in its right hand. Rows 12020 to 12022 (Arborist, Senior Arborist, Head
Arborist; 64 x 320; C x 1.08) and 12080 to 12082 (Lastleaf, skins B, C, C). Attack 1 the saw (an overhead chop),
attack 2 a thrown saw disc (`KRSawDisc`, lane W's missile) from the left palm; the Head Arborist also casts Blades
(the same throw). Not the Hesper Custodian (CHANGES C-9).

## The route (all scripts re-runnable; Blender jobs through `kr_shared/bl.sh`, a Kore heavy slot, cap 16)

| Step | Command | Output |
| --- | --- | --- |
| Clips (G1) | `CLIP_CHOICE.md`, `scripts/pole_preview.py`, `grip_from_source.py` | `work/g1/` sheets and numbers |
| HD masters | Codex (`references_hd/CODEX_BRIEF.md`) | `references_hd/00..04_*.png`, `selected_views_review.png` |
| Mesh (paid, 5) | Smart Topology from `00_three_quarter.png` | `meshy/kr_arborist_smart_topology_v1/` (14,391 triangles, 278 rigid pieces) |
| Reduction | `kr_shared/bl.sh kr_arborist_claude reduce.py <st glb> work/reduce/st_8k.glb 8000` | 7,934 triangles, every piece decimated on its own |
| Pole saw | `python3 scripts/saw.py work/saw/kr_arborist_saw.glb` | 556 triangles, flat materials `Saw_Bronze`, `Saw_Steel` |
| Rig and clips | `python3 scripts/rig.py work/reduce/st_8k.glb <out> <st glb> [--layout ... --textures textures]` | the separate-piece rig (below) |
| Floor | `python3 scripts/floor_pass.py <rig glb>` | pelvis raised per key |
| Saw in the fall | `python3 scripts/saw_pass.py <rig glb> work/saw/kr_arborist_saw.glb` | right hand turned in Death and Dead |
| Numbers | `python3 scripts/saw_probe.py <rig glb> work/saw/kr_arborist_saw.glb [sheet.png clip:time ...]` | `saw_probe.json` beside the rig |
| UV layout | `kr_shared/bl.sh kr_arborist_claude layout.py <untextured rig glb> layout_v1` (`kr_shared/rigid_layout.py`) | `work/layout_v1/` |
| Freeze and gate | `python3 kr_shared/freeze_layout.py level_generation/creatures/kr_arborist_claude layout_v1` | paint.glb, quality.json |
| Paint (paid, never re-run) | `kr_shared/meshy_job.py ... kr_arborist_retex_v1 retexture requests/retexture_v1.json 10 ...` | `meshy/kr_arborist_retex_v1/` (4K) |
| AO, compose | `bl.sh ... bake_ao.py layout_v1`, `python3 scripts/compose.py layout_v1 kr_arborist_retex_v1` (`kr_shared/compose_paint.py`) | `textures/` |
| Runtime | `scripts/runtime.sh` (textured rig, floor, saw pass, prepare, LODs, region variants, the eye's emission, winding, binding) | `export/kr_arborist.glb`, `export/kr_arborist_saw.glb`, `binding.yml` |

## The rig (scripts/rig.py)

The skeleton of the RPG humanoid set (B_* names): each bone's rest frame is the set's turned by the least swing that
lays the set's bone along ours (the set turned 180 degrees to face +z), so copying the set's world rotations puts every
limb where the set puts its own; the pelvis path scales by the hip ratio 0.4587. Every rigid piece is wholly on one
bone (labels carried from the Smart Topology pieces to the reduced ones). Clips (30 fps): Standing 2.0 (RelaxIdle with
the walk's mean right arm: the carry), Walking 1.6 (StaffWalkSlowWithStaff in place), Attack 1.667 (2HandAxeAttack1),
Throw 1.0 (StaffCastLAttack3), Hit 0.5 (StaffGetHitF1), Death 1.667 (StaffDeath1), Dead 1.0.

- **Sockets.** `Socket_Saw` (B_R_Hand): the set's right-hand grip axis read from its own curled fingers (a circle
  through each finger's three joints, the axis through the four centres toward the index finger) in the glTF hand
  frame our hand copies in every pose, the centre where our fingers close; its roll puts the saw arm forward and out to
  the right in the carry. `Socket_Grip_Left` (B_L_Hand, where the left fingers close), `Socket_Palm_Left` (the disc's
  release), `Socket_Eye` (the lens).
- **Fingers** (`scripts/fingers.py`). The hands are rigid pieces (ball, palm block, a two-piece thumb on the palm side,
  three segments per finger): the segments become three row bones per hand (`B_R_Fing1..3`, `B_L_Fing1..3`) turning
  about the grip axis through each row's joint. The closed angles and the pole's centre are solved together (no
  finger, palm or thumb vertex inside the pole, each row touching it): right 2.5 / 40 / 120 degrees (gaps 0.4, 0.1,
  0.1 units), left 2.5 / 57.5 / 0. The right hand is closed in every clip; the left closes on the haft in the chop.
- **The chop from the carry.** Attack blends from the Standing pose into the clip's own upright wind-up (0.233 s,
  pole pitch 81 degrees) and from its guard back to the carry after 1.3 s, so it starts and ends where Standing is.
- **Both hands on the haft.** While the left grip is within 0.12 model units of the pole (38 game units), a two-bone
  IK puts it on the pole's axis (between 0.36 below and 0.44 above the right grip), keeping the arm's bend plane and
  the hand's rotation; it fades out by 0.19. Result: the left hand on the haft from 0.33 to 1.4 s.
- **Floor** (`floor_pass.py`): the hoof legs sank 7.5 units at 320 tall; soles now 0 to 0.2 in Standing, Attack,
  Throw; the walk and the hit plant their lowest foot every key; the corpse on the floor.
- **The saw in the fall** (`saw_pass.py`): StaffDeath1 put the pole 23 units under the floor and through the right
  thigh. Per key the right hand turns about its wrist by the smallest rotation (two axes across the pole, a roll about
  it) that keeps the saw 1 unit over the floor and out of the body, searched key after key with a cost on change and
  low-passed. The pole now lies flat on the floor beside the corpse.

## Numbers (saw_probe.py, game units at 320 tall)

| Clip | Pole pitch | Disc height | Lowest saw point | Left grip off the pole | Body vertices in the pole |
| --- | --- | --- | --- | --- | --- |
| Standing | 85 to 89 | 406 to 411 | 78 | (free) | 0 |
| Walking | 65 to 90 | 356 to 411 | 55 | (free) | 0 |
| Attack | -52 to 87 | 37 to 413 | 13 | 0 from 0.33 to 1.4 s | 15 at 4 keys (the left forearm at the grip) |
| Throw | 11 to 32 | 143 to 228 | 58 | (throwing) | 23 at 7 keys (the right thigh grazed) |
| Hit | 12 to 42 | 178 to 283 | 59 | (free) | 11 at 2 keys |
| Death / Dead | -13 to 32 / 3 | 7 to 244 / 18 | 1.0 / 2.5 | (free) | 0 / 0 |

Events: the chop's saw passes head height 287 units ahead at 0.77 s (impact 0.77); the disc leaves the left palm at
the thrust, 0.3 s of Throw.

## Texture

`layout_v3` (paid, never re-run; v1 and v2 failed the gate on 1-2 cm chips): atlas 76.9 %, spread 1.22, 143 islands,
fragments 1.1 %, stretch p90 1.25; 5,330 triangles laid out, 2,584 sampled from the surface beneath (sample_small 24).
Paint `kr_arborist_retex_v3` (meshy-7 4K PBR, the four masters), AO, `scripts/compose.py`: shell 80 %, fittings 4 %,
moss 15 %, skins `kr_arborist_a/b/c` from the palette. Base 2K graded once, ORM, normal, mask 1K, gutter fill last.

## Winding and chips (rig.py, stint 6)

- Three inward chips of 6-8 triangles (22 faces, volume about 0) are turned outward with their layout corners
  (`kr_shared/winding.py`); the saw's tubes wound inward (`scripts/saw.py` fixed, the saw rebuilt): winding 0 on both.
- `seat_chips` (the detached-parts audit found 30 chips parting from the body): three tiny chips floating 16-47 mm
  off the left arm and clavicle (one was seen in the viewer beside the shoulder) collapse, unseen; tufts hovering under
  2 cm over their own bone ride it and stay. Two tries that gave chips the bone of the surface they touched were undone:
  every chip within 2 cm pulled the elbow plates off the arm (92 mm in Hit); only those within 6 mm still moved two
  right-shoulder plates onto the chest, and the whole right arm then measured 30-90 mm off the body.

## Checks (C.md section 7), 2026-12-05 stint 6

- Installed body and saw (`--root output/kore/root`), bindings merged by `build.py`, actor validation 174 descriptors,
  0 refused (`output/kore/C/validate_actors_s6_1.log`).
- Floor (`kr_shared/floor_audit.py`): all six bindings ok (living lowest 0.0, corpse 0.31-0.34 above: lying on its
  saw and limbs).
- Viewer `review/viewer/`: three skins, seven clips, 21 switches, no console error; shots `review/shots/sheet.png` read
  (bone-white ceramic, verdigris joints, moss, the cyan eye; the saw is an attachment, not in the viewer).
- In game (`kr_shared/lineup.py run arborist`, kr_p1 station B): `output/kore/review/C/lineup_arborist.png`, the three
  tiers with their saws standing, walking, chopping, throwing, hit and dead.
- Detached parts (stint 7, after the chips-only rebuild, `output/kore/C/audits/kr_arborist_detached.md`): 278
  components, 28 visibly detached in some pose, none at bind over 11 mm. The largest are two 44-triangle upper-arm
  plates that float 17-20 mm (5-6 game units) in a few frames (part 35 in Death 0.93 s, 34 of 290 poses; part 150 in
  Attack 0.23 s), and 12-14-triangle clavicle and head tufts that lift 5-12 mm at their base. They are Smart Topology
  pieces riding their own bone, about 1/60 of the body's height at most; a humanoid's motion gates are G1-G7 and the
  arm and hand gate (C.md section 7), which held in stint 4. Accepted as they stand; the two seat_chips tries above
  showed that rebinding them costs more than it gives.
- **C-07 done** (stint 7); lease released.
