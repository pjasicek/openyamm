# MM7 ghoul • mm7_m470_astra

**Claude round, 27 December 2026: STOP E, finished, not installed.** `ready/` is the whole package: `mm7_m470.glb` with LOD0 to LOD3 and four shadow meshes, `actors_rows.patch`, `sha256.txt`, `INSTALL.md`.
LOD0 is the frozen model of STOP D bit for bit (`work/stopD_frozen/`, never write there).

## STOP E: lighter levels and shadows

| | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|
| Colour mesh, triangles | 11,948 | 3,531 | 1,416 | 724 |
| Shadow mesh, triangles | 1,166 | 974 | 588 | 349 |
| Own texture | 2048 + 1024 | 1024 | 512 | 512 |

- How they are built (`scripts/far_mesh.py`, `far_qem.c`): every part is collapsed by itself onto old corners, so each corner keeps its weights; the error is measured over the rest pose and 30 poses of all clips. Then the visible levels are fitted
  to the surface of LOD0. The arm inside a bracer is sliced 22 mm behind each mouth and closed. Rings are low plates (LOD3: paint), the teeth one arch with painted teeth, lace, studs and trim paint. No corner goes under the floor in Death and Dead.
- Paint (`scripts/far_bake.py`, `far_ray.c`): every texel looks along its normal at LOD0 and takes colour, roughness, hair region, glow and relief. The head has no hair region (`Head_mask.png` is not used by LOD0 either).
- Lower candidate tried: 3,079 / 1,284 / 587. LOD3 had broken ears and a speckled foot, LOD2 a pointed mane. LOD1 looked nearly right at 3,079 and stays above it because of the ordered range.
- Pictures: `review/claude/stopE/switch_LOD*.png`. Gates: `far_gate.txt`, `far_gate.tsv`, `same_but_lods.txt`, `check_glb.txt`, numbers per picture `switch_numbers.txt`.

```sh
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra
$P/work/claude/all.sh                     # meshes, paint, pack -> work/reduce/mm7_m470.glb, proof against work/stopD_frozen (about a minute)
python3 $P/scripts/far_gate.py <glb> <out.tsv>        # every level, every frame
$P/work/claude/films.sh                   # both sides of every switch in the private game copy, boards
```

## Known

Near model:
- The eyes have straight edges from below. In the dungeon they are about a quarter brighter than wanted; by day the skin is brighter than the sprite.
- The resting hook of the hand is a little narrower than in the sprite; from the side the fingers look short.
- The right arm gets thinner in the mouth of the bracer when it is bent hard (Sprint, Death). A crease in the armpit shows for 0.1 s in Attack.
- One clear bend in the mane in Fidget. On the corpse the end of the mane is a flat flap, and there are flat tiles in the hair behind the left ear.
- The head turns 35 / 15 degrees at most instead of 45 / 25.

Lighter levels:
- The shadow meshes stand out of their colour level by up to 9 / 9 / 12 / 18 mm (99 % of the points), at single places 27 / 23 / 44 / 55 mm.
- On the corpse the back of LOD1 to LOD3 lies 12 to 16 mm over the floor (LOD0: only the studs touch, the suit itself lies at 15.7 mm; on the lighter levels the studs are paint).

## STOP D

- 11,948 triangles, 60 joints, same topology and UVs as C2 and C3. Mesh changed at the shoulder strap, trim, front lace and wrist ends; weights at the elbows and in the mane; clips Death, Dead, Fidget, Attack (hair, resting fingers), Standing and Walking (fingers).
- Pictures, before and now: `review/claude/stopD/d_*.png`, `game_day_dungeon.png`. New gates: `floor.tsv` (lowest point per body part), `elbow.tsv` (skin through itself), `sleeve.tsv` (skin against the bracer), `mane.tsv` (inner side of the hair visible).

```sh
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra; H=$P/../opus_wave/leadf_heavy.sh; export LOCAL=1 STOP=stopD PYTHONDONTWRITEBYTECODE=1
bash $P/scripts/claude.sh shape clips export; python3 $P/scripts/dead_hair.py; bash $P/scripts/claude.sh clips export      # grey model; dead_hair.py only after a change of mane or Death
$H mm7_m470 16 bash $P/work/claude/d2.sh                           # faces still those of the paint?, bake mesh, frozen mesh, bakes
$H mm7_m470 12 bash $P/work/claude/d4.sh                           # paint, then every gate on near.glb
$H mm7_m470 6 bash $P/work/claude/round.sh                         # cook, game by day and in the dungeon
KEEP=1 python3 $P/scripts/d_boards.py                              # boards; names after it for single ones
$H mm7_m470 10 bash $P/scripts/near.sh ready viewer
```

## STOP C3

- 11,948 triangles, 60 joints, body 2048 and head 1024 textures, three hair ramps. Same topology and UVs as C2, so its paint was carried over; no new paint pictures.
- Pictures, before and now: `review/claude/stopC3/c3_*.png`, `game_day_dungeon.png`, `hair_eyes.png`. Numbers: `skin.txt`, `hair_eyes.txt`, `contacts.tsv`, `gait.txt`, `check.txt`.

```sh
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra; H=$P/../opus_wave/leadf_heavy.sh; export LOCAL=1 STOP=stopC3 PYTHONDONTWRITEBYTECODE=1
$H mm7_m470 16 bash $P/work/claude/c3c.sh                          # shape, clips, clock of the hands after the hit (after_hit.py), clips again
$H mm7_m470 16 bash $P/work/claude/c3d.sh                          # faces still those of the paint?, bake mesh, frozen mesh, bakes
$H mm7_m470 8 bash $P/scripts/stopc1.sh                            # all motion and mesh gates, from clay.glb
$H mm7_m470 10 bash $P/scripts/near.sh compose pack quality        # grade: scripts/paint_compose.py, scripts/paint_tune.json
$H mm7_m470 6 bash $P/scripts/game.sh cook day back dungeon dungeon_back      # the same with sprite_ in front: the original sprite
python3 $P/scripts/skin_measure.py; python3 $P/scripts/hair_eyes.py; python3 $P/scripts/c3_boards.py
$H mm7_m470 10 bash $P/scripts/near.sh ready viewer
```

## STOP C2

- 11,948 triangles, 60 joints, body 2048 and head 1024 textures, three hair ramps. Pictures and gate results: `review/claude/stopC2/`. Fixes F57 to F70. Only textures changed after the first C2 version.
- The toes were pulled in by the chin setting since C1b; repaired (F57).

```sh
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra; H=$P/../opus_wave/leadf_heavy.sh; export LOCAL=1 STOP=stopC2 PYTHONDONTWRITEBYTECODE=1
$H mm7_m470 16 bash $P/work/claude/c2c.sh                          # shape, clips, bake mesh, frozen mesh, UVs, bakes (about 25 minutes on a busy machine)
$H mm7_m470 10 python3 $P/scripts/paint_views.py                  # renders for the painter, pattern included; then scripts/codex_repaint.sh <sets>
$H mm7_m470 10 bash $P/scripts/near.sh project compose pack quality ready viewer
$H mm7_m470 6 bash $P/scripts/game.sh cook day dungeon look fight sprite_day sprite_dungeon      # sprite_*: the original sprite at the same place
$H mm7_m470 6 /snap/bin/blender -b --python $P/scripts/openings.py -- $P/work/claude/near.glb $P/work/claude/open
$H mm7_m470 8 bash $P/scripts/stopc1.sh                            # all motion and mesh gates, from clay.glb
```

## STOP C1

```text
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/work/claude/clay.glb             the grey model: new shape, new clips
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/review/claude/stopC1/            pictures, film and gate results
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/CLAUDE_FIXES.md                  F29 to F49 are this round
```

- 11,995 triangles (ceiling 12,000), 60 joints. Clip lengths, hit moments (0.633 s, second claw 0.833 s), strides and look limits are unchanged.
- The helper joint HairPress now hangs on B_Head (was on the chest).
- Shape is made in `scripts/shape.py` (`reshape()`, `head_warp()`, `ears()`, `split()`, `hems()`, `mane()`), clips in `scripts/motion.py` and `scripts/claws.py`.

```sh
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra; H=$P/../opus_wave/leadf_heavy.sh; export LOCAL=1 STOP=stopC1 PYTHONDONTWRITEBYTECODE=1
$H mm7_m470 10 bash $P/scripts/claude.sh shape clips export check      # the grey model, about a minute
$H mm7_m470 12 bash $P/scripts/stopc1.sh                               # all gates and pictures of STOP C1
```

New checks: `overlay.py` (outline of the sprite on the model), `limb_table.py`, `attack_native.py`, `claw_trace.py`, `mane_trace.py`, `mane_depth.py`,
`hem_gap.py`, `film.py`, `film_pair.py` (before and now), `bump_test.py` (direction of the normal map).

## Claude round, STOP B (the painted version in `ready/`)

```text
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/CLAUDE_FIXES.md        F1 to F28: every fix with cause, rule and proof
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/review/claude/stopB/   boards, game pictures and gate results
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/review/claude/fixes/   before and after of each fault
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/review/claude/compare_body.png   beside accepted models (also back, head, hand, side)
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/work/claude/near.glb   the candidate, same file as ready/mm7_m470.glb
```

- 11,988 triangles, 60 joints, at most 4 weights, 2 materials. Only LOD0 exists; no far levels and no shadow meshes yet.
- Maps: body 2048 (colour, normal), 1024 (roughness, hair mask); head 1024. The mane is in the body atlas. R of the ORM map is specular, G roughness, B 0.
- `review/claude/stopB/game/look` and `fight` were filmed with the grade before the last one (suit a little darker); mesh and clips are the same.
- Three tiers by hair ramp only: `m470_a` palette 511, `m470_b` 517, `m470_c` 525.
- Attack: trunk and arms from the LoMM Lich rig. Length 1.43333 s, hit 0.63333 s, second claw 0.83333 s. Strides 1.55 / 2.21 / 3.919 m, look 35 / 15 degrees. `ready/actors_rows.patch` is unchanged.
- 52 paint pictures, one part and one view each: `references_repaint_claude/<set>_<view>.png`, brief in `CODEX_BRIEF.md`. No Meshy credits.
- Donor clip names are in `work/claude/claws.json` and `work/claude/keys.json` only.

```sh
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra; H=$P/../opus_wave/leadf_heavy.sh; export LOCAL=1 STOP=stopB
$H mm7_m470 14 bash $P/scripts/claude.sh shape fine clips export check measure collar freeze   # shape, bake mesh, clips
python3 $P/scripts/regeo.py                                                                    # after small moves of points; new faces need uv.py and bake.py (Body, Head)
$H mm7_m470 14 bash $P/scripts/near.sh project compose pack quality ready viewer                # paint; colours in scripts/paint_tune.json
python3 $P/scripts/painted_boards.py
$H mm7_m470 6 bash $P/scripts/game.sh copy cook day dungeon look fight                          # private copy of the game
G=$P/work/claude/near.glb bash $P/work/claude/gates.sh
```

A grade change needs only `near.sh compose pack quality ready viewer` (about a minute); `project` takes about four minutes.
The projection uses the shape at the time of painting (`work/claude/paint_verts.npy`, `geo_paint_*.npz`), the game mesh `geo_*.npz`; both have the same UVs.
Everything below this section describes Astra's B3 candidate. Do not use `run.sh`, `candidate.sh` or `verify.sh` unchanged: the shared
scripts (`shape.py`, `motion.py`, `check.py`, `measure.py`) now read and write `work/claude`. The originals are in `work/scripts_astra/`.

## Astra's rounds

**STOP B3 • 26 December 2026.** S5 is complete, but was replaced as candidate by the Claude round; not installed.
The leather and straps are brown, the seam is a third less saturated and the
cuffs are darker and redder at all four levels. Only four base-colour images
and their gutters changed. No new painting, installation, live row changes
or git writes. Meshy spend remains 0 credits.

Session id `01a2b070-8343-7aa3-8169-f447da15af73` is also in work/session_id.
Worker Astra, lead F. See lead_briefs/S5.md, ../opus_wave/BATCH6_NOTES.md and
../opus_wave/lead_messages/mm7_m470.md. Keep the donor keys in work/ only.

```text
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/review/stopB3/REPORT.md
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/ready/mm7_m470.glb
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/ready/actors_rows.patch
/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra/ready/sha256.txt
```

| File | SHA-256 |
|---|---|
| mm7_m470.glb | 18a5489420762e08a9bab272890fca909e7274540f00f5fb22d69584f1e4dba4 |
| actors_rows.patch | 9efee3197fc65bbdf29cf38a44952dccfc767a7bf5652f867be3bb184c3b7e4e |

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---:|---:|---:|---:|
| Body with gear and claws | 11,970 | 3,450 | 1,480 | 898 |
| Shadow | 1,200 | 1,000 | 600 | 350 |
| Separate held objects | 0 | 0 | 0 | 0 |

## B3 measurements

All 12 trunk, thigh and shin samples pass. R/G spans 1.3706–1.4479 and G/B
1.2511–1.3226. The mean cuff across levels is 45.9 / 28.6 / 21.4. The cuffs
look very dark in the dungeon. See review/stopB3/colours.tsv for both sets of
samples, regions.tsv for the masks and contract.txt for the binary comparison.
The B2 source in work/before_b3 has SHA-256
`81e9bbabe56700a7d6fa0572c59448a6c976cb0607aef66de6a40b60a5d13813`.
The original B source remains in work/before_b2. Earlier reports and motion
tests are under review/stopA, review/stopA2, review/stopB and review/stopB2.

## B2 measurements

Both tips move with the accepted head and EarRest. Spread is 331.058 mm at
all eight meshes. All seven reductions keep the same triangle counts as B.
Pin the two ear tips and lower rim points in reduce.py and retain the pressure
weights on the reduced mane. The final body has no depth or background flags
at any level. The smallest two shadows have 97 / 146 depth flags and no
background leaks. All gait checks passed. The wider 45° / 25° turn range
still clips. Preserve 35° / 15°.

Use the 4-view leather and thumb sources body_b2 and thumbs for another
projection. The ankle and recessed thigh need the body-space shading in
compose.py. The far atlases use their own sockets, painted tooth gaps,
hardware, crest grade and claw tips. Only the hair changes across tiers.

## S1 silhouette at ten metres

1. A narrow, wiry body with high, round white shoulder caps.
2. The white skull projects ahead of the neck, ending in a long jutting chin.
3. Ears flare upward to nearly twice the width of the skull.
4. Sharp yellow slits above a black nasal opening and a wide two-row grin.
5. A narrow crest leaves the temples bare and thickens down the back.
6. Narrow shoulder straps and a deep, crossed opening front and back.
7. Elbows held away from the ribs, leather bracers pointing down.
8. Black hooked tips curve inwards on huge white hands, with daylight between fingers.
9. Steel circles catch the light down the limbs of a close-fitting dark suit.
10. Long pale toes below narrow ankles, bent legs and a low stalking stride in motion.

S1 input review complete. Follow the original silhouette over the invented nose, hairline,
irises and leather grid in the HD views. The installed model has rigid hands. The earlier
user review calls out ankle roll, head bob and triangle cost. The live rows give 45/25 look,
0.954 s impact and 1.741 / 1.8 / 3.9194 m strides. Keep the nine role names.

## Motion selection

Proxy strips `review/stopA/proxy_*.png` show each candidate from front and side on the new limb lengths.
Gold is his right. The private key list is `work/keys.json`, sampled by `scripts/audition.py`.

| Role | Rig | Comparison and choice |
|---|---|---|
| Standing | LoMM Wight | Narrow upright base with breath, widen elbows and straighten legs. The MM9 pose has a large stagger. |
| Walking | MM9 Ghoul | Bigger arm opposition and rear kick than the Wight, less stiff than the installed walk. |
| Running | MM9 Ghoul | Forward carriage and cheek-clear arms. Wight holds hands high. |
| Sprint | Installed RPG set | Retain long reach for MAW. Ghoul run is short for that speed. |
| Attack | LoMM Wight + Lich | Wight's double downward cut, stagger hands further. Lich has a stronger crouch but simultaneous contact. The old grab stops short of the second rake. |
| Hit | LoMM Lich | Arm thrown high and back instead of shielding the face as the Wight does. |
| Fidget | LoMM Lich | The small hand inspection now leads into alternating finger curls. MM9 scans with the whole body. |
| Death | MM9 Ghoul | Trunk leads the backward kick, more leg lift than the installed fall. Wight lands face down. |
| Dead | MM9 Ghoul | Hold the settled endpoint without a second transition. |

The three descriptors have physical melee only. No spell sockets or external weapon.

## For the lead: regression case

MM7 454 Ghast, 455 Ghoul, 456 Revenant (Ghoul A, B and C). Mesh Ghoul under Rig,
root B_Pelvis, upper body B_Spine, aim B_Neck then B_Head split equally.
Full turn proposal 35° horizontally, 15° vertically. Keep scale 114.5 for the gait test.
Standing height 1.74705 m including the broken crest, about 200.0 game units against 198 native.
There is no attachment. Test the distal claws B_R_Finger22 and B_L_Finger22.
Ranged and cast aliases would use Attack. No spell is fired.

| Role | Frames including last | Seconds | Planned stride or event |
|---|---:|---:|---|
| Standing | 91 | 3.00000 | loop |
| Walking | 31 | 1.00000 | 1.550 m |
| Running | 23 | 0.73333 | 2.210 m |
| Sprint | 73 | 0.60000 | 3.919 m |
| Attack | 44 | 1.43333 | right f19, 0.63333 s. Left follows f24 at 0.80000 s. One event only. |
| Hit | 16 | 0.50000 | return to Standing |
| Fidget | 78 | 2.56667 | return to Standing |
| Death | 43 | 1.40000 | match Dead |
| Dead | 31 | 1.00000 | hold |

The authored sprite timing file under assets_dev/engine/rendering gives frame 5 for the three
attacks. With 0.125 s per picture, the first contact is at
0.625 s in game. Use 0.63333 s in both impact fields. The preparation speed ratio is
1.01333. The patch retains hair-only variants. No live row changed.


## Sources and rebuild

The MPFB skin, refitted to the silhouette, connects the skull, hands, legs, heel
and feet. The fitted leather shares the neckline and ankle edges. Hardware, teeth,
nails, straps and locks are separate. See work/surfaces.blend for the low mesh
and hidden Detailed object, work/rig.blend for the posed import and work/uv_*.blend
for the two frozen UVs. There are 60 joints and at most four weights per vertex.
Sprint has 120 keys per second, the others 30. The ears inherit the head, with a
landing adjustment through EarRest. The two hair chains wrap into the hollow
between the shoulders and release on a stride. HairPress takes the landing.
All three tiers share eyes, suit, skin and geometry. Only hair uses the ramp.

To reproduce B3, keep the frozen meshes, UVs and poses, work/maps, work/lod,
work/before_b3 and the B2 boards and captures. grade.py reads the embedded B2
images so the grade never accumulates. The final command updates ready/ and
compares the GLB with B2 and the private game input. The reviewed B3 snapshot
is in review/stopB3/ready. Rebuild only during an authorized revision.

```sh
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m470_astra
lane=/home/pjasicek/github/OpenYAMM/level_generation/creatures/opus_wave/leadf_heavy.sh
export LOCAL=1 TMPDIR="$P/work/tmp" OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=3 PYTHONDONTWRITEBYTECODE=1
mkdir -p "$TMPDIR" "$P/review/stopB3"
"$lane" mm7_m470 6 bash "$P/scripts/candidate.sh" grade pack colours wax
"$lane" mm7_m470 6 bash "$P/scripts/game.sh" copy cook day dungeon
"$lane" mm7_m470 6 bash "$P/scripts/candidate.sh" grade_review
```

### Earlier geometry and paint work

For geometry revisions use run.sh base shape clips with the local Blender MPFB
extension and work/keys.json. Repeat clay review before touching the UVs.
Do not rerun UV packing on an accepted atlas. For another bake from the same
charts use relief.sh Head Body with a 10 GB cap. The eight ImageGen paintings and
prompts are in references_repaint. views.py produces the matching source panels,
project.py registers them and transfers only visible samples. compose.py adds
material grading, seams, dirt, baked relief and the hair mask.

For a new projection from the paintings run transfer.sh through that same wrapper.
It also executes the reduction. reduce.py collapses each part with its own face budget
and projects weights into four slots. Keep the two reduced dental arches, the
separate bib and the pressure weights of the hair. far.py uses the local xatlas
environment, packs one material per far mesh and transfers the maps from LOD0.
The final pack embeds the maps and three region ramps. Never rerun build.py's
preliminary counts as release counts. contract.py writes levels.tsv from the final
GLBs. verify.sh refreshes motion, the single attack film, strips, material
probes and level boards. finish.sh runs all seven reduced gait checks along
with the private screenshot tours and verifies the files. If a level is
changed, repeat the contact, gait and 430-key see-through checks.
The candidate rows are a patch against the current MM7 file. The runtime copy
uses that same file via a private extra mount.

The diagnostics borrow the shared FK reader and m422 CPU rasterizer. The local
claw trace uses the distal middle finger vertex and reports the wrist axis
separately from tip speed. The full-frame hole test and Blender ray test have
different sampling rules. Review both in the report.
