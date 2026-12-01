# Xeen Beholder Bat (Night Bat C), Claude project, 2026-12-01

Item N8 of [MODEL_REMAKE_PLAN.md](../../../devdocs/xeen/MODEL_REMAKE_PLAN.md) §2, built under D-243
([decision](../../../devdocs/xeen/reviews/D243_DECISION.md)), agent `xn-beholderbat` of the model remake run
([brief](../xeen_model_audit_20261130/REMAKE_BRIEF.md)); identity `xeen:beholderbat`, Meshy limit 30 credits.
It replaces the red tier of the MM6 bat (`xeen_bat` skin `xbat_f`) on one row, met about 23 times (DD-02, DD-10a/b, X3):

| Row | Descriptor | Original | Skin |
|---|---|---|---|
| 11312 Beholder Bat | Xeen Night Bat C | Darkside picture 18 (`sprites/dark/018.mon` 0-7, `018.att` 0-3): a big yellow eyeball with a blue iris, red veins and a wet highlight, held from above by a red fleshy cap with a small eye on top; red-boned bat wings with black membranes. Its attack frames flare the pupil orange and shoot a yellow fire beam from it | `xbb_a` |

Not touched: Night Bat A (Bat Queen, on `xeen_hrp`) and Night Bat B (Vampire Bat, `xeen_bat` `xbat_e`).

**State: installed and bound** (`assets_dev/worlds/xeen/models/actors.yml`, `source/monsters.yml`); seen in game in
XD-21 and in the bestiary. Not yet accepted by the user. **Meshy: 0 credits.**

## Route: hand-built, 0 credits (why)

The two candidate routes were Decider 1's (keep the bat's wing rig, hand-build the eye: 0 credits) and the demon
head's rigid-flyer route (Meshy Smart Topology and a retexture: about 15 credits). I took a fully hand-built model:

- **Every part is a simple shape that Meshy would do worse.** The eye must read clearly (iris, pupil, wet highlight,
  veins): Meshy paints eyes soft and lopsided, and the demon head had to repaint its eyes and rebuild its teeth by hand
  anyway. A sphere painted procedurally from each texel's 3D position gives an exact iris, pupil, limbal ring and
  highlight at any texel density. The wings are a thin membrane between bones: Meshy returns membranes as thick lumps
  (the MM6 bat pilot) and paints them blurry. The cap is a dome with a rim, built as a parametric shell.
- **The bat's own wing mesh did not fit.** `xeen_bat`'s wings are a fur-textured three-finger sheet rooted on a bat's
  shoulders, 0.45 m long, with a brown bat paint under a red ramp. Cutting them off and recolouring them would not give
  D18's black membrane with red bone lines and four fingers. The rig layout is the bat's (UpperArm, ForeArm, finger
  bones from the wrist, forward −Y, the Fly clip's beat as the model), rebuilt at this creature's size.
- Two Codex design references (no Meshy, no cost) gave the parts the sprite never shows: the cap seen from the side and
  back, and the shoulder curls (`references_hd/00_three_quarter.png`, `02_back.png`, `CODEX_BRIEF.md`,
  `generation_runs.json`). They are reference only; nothing was sent to Meshy.

## Design calls

- **Proportions from D18 frame 6**: the eye is 0.38 m across (R 0.19), the cap adds 0.12 m on top (cap top 0.50 m),
  the shoulder curls reach 0.55 m; wingspan 1.88 m. At scale 100 the bind pose is 55 units tall (row height 52,
  `check_actor_heights.py` ok) and 188 units wide, which is exactly the row's radius of 94. No map rebuild.
- **The cap**: a hood whose rim sits 44° from the top in front (the eye's upper fifth hidden under a thick brow), runs
  down to 112° at the sides (the bands that grip the eye, as in the sprite) and 72° at the back (the back view of the
  reference shows the lower half of the eye bare). Low-frequency muscle lumps in the mesh, striations in the normal
  map.
- **The eye turns inside the cap** (bone `Eye`, a perfect sphere, so nothing clips): it is the binding's look node,
  so the big eye follows the party (35° yaw, 25° pitch), and Fidget rolls it left, right and up. The eyeball texels
  are kept out of the AO grade (`keep_procedural.py`), or a baked rim shadow would turn with the eye.
- **Ranged attack from the pupil**: the row fires `Fire` (no spell), so there is an `AttackRanged` clip and no Cast
  (`cast: AttackRanged`). `attack_ranged: {impact: 0.62, glow: [pupil], release: pupil}` on `Socket_Pupil` (child of
  `Eye`, on the pupil): the demon head's glow-and-release pattern, so the charge forms on the pupil (as the sprite's
  pupil flares) and the missile leaves it.
- **Specular only on the eyes**: `openyamm_specular 0.6` with `openyamm_specular_mask` (MR red channel = 0.85 on the
  big eye, 0.7 on the small one, 0 elsewhere), so the wet eyes catch the light and the flesh stays matte as the user
  ruled for creature skin. Metallic 0.
- **Dead pose**: the body rolls back (eye staring up, pitch −72°), each wing twisted −45° and lowered 40° so the wings
  lie spread to both sides (searched in `anim.py`: the twist with the flattest wing, the shoulder lowered until the wing
  meets the body's lowest point). A deeper lowering folded the wings forward over the eye, so the wing tips stay a few
  centimetres above the floor; the eye rests on it.
- **Flyer rule**: one uniform hover lift of 0.060 m (6 units) for every living clip, so the lowest wing tip of the
  downstroke meets the floor; the beat is biased slightly down (−3°) as the playbook asks, with the lift kept small.

## Deliverables

| File | What |
|---|---|
| `assets_source/worlds/xeen/models/xeen_beholderbat.glb` | installed source (= `export/xeen_beholderbat.glb`, sha256 `be59e9a1…`); cooked runtime copy in `assets_dev/worlds/xeen/models/` |
| `integration/actors.yml` | the binding block as merged (`scripts/bind_beholderbat.py`, run as `flock output/xeen_locks/bindings.lock scripts/locked.sh` with the world build and the actor-model check) |
| `work/rig_v1.blend` | built mesh and rig (`Bat`, `Bat_Rig`, face attribute `part`); `work/anim_base.blend` = the locked UV layout; `work/anim_v1.blend` = keyed master |
| `work/geometry.json`, `model_info.json`, `anim_info.json`, `uv_report.json`, `uv3d.npz`, `keep_2k.npy`, `gutter_uv.npz` | measured layout and paint inputs |
| `textures/` | `beholderbat_basecolor.png` (2K, painted at 4K, downsampled once), `_basecolor_graded.png`, `_height.png` (16-bit), `_normal_1k.png` (baked from the height), `_mr_1k.png` (R specular mask, G roughness, B 0), `_region_mask.png` (R red flesh: cap, curls, bones, lids and the membrane's red edge; G membrane; B sclera without the veins; A iris), `_material_classes.png`, `_ao_2k.png`, `_ramps.json` |
| `references_hd/` | two Codex design references (three-quarter, back) with brief, runs and contact sheet |
| `native/` | D18 frames (`d18_mon_*`, `d18_att_*`) and the sheets given to Codex |
| `review/` | `before_after.jpg`, `tex2_sheet.jpg` (EEVEE: front, quarter, side, back, close-up, ranged, downstroke, dead), `clips_front.png`, `clips_quarter.png`, `rest_sheet.png` (part colours), `clip_gates.txt`, `floor_audit.json`, `texture_quality.json`, `uv_heat_*.png`, `far_lod_result.json`, `old_capture_11312.png`, `new_capture_11312.png`, `ingame/` (XD-21 tours and captures) |

## Mesh and rig (`scripts/build_model.py`)

| Part (`part`) | Triangles | Built as | Weights |
|---|---|---|---|
| 1 big eyeball | 2,976 | UV sphere 48×32, R 0.19 | `Eye` |
| 2 cap | 3,248 | parametric hood shell (outer dome + inner 4 mm off the eye + rolled rim), lumps | `Body` |
| 3 small eye, 4 lids | 720, 640 | sphere r 0.036 on the cap's front top; almond torus lids | `Body` |
| 5 wing bones | 2,592 | tapered tubes per bone, knuckle balls at elbow, wrist and finger middles | rigid per bone |
| 6 membranes | 1,824 | constrained Delaunay sheet between the bones (scalloped trailing edge, billow between bones), 4 mm solidify | blended: inverse cubed distance to the three nearest bones (and `Body` near the root) |
| 7 shoulder curls | 592 | Bezier tube from the cap up and over into the upper arm | `Body` → `UpperArm` |

**12,592 triangles**, 0 unweighted vertices, every part closed (winding check: 0 inverted). Bones: `Body` (hover root,
upper body root) > `Eye` > `Socket_Pupil`; `Body` > `Socket_TopEye`; per side `UpperArm` > `ForeArm` > `Finger1..4`.

## Clips (`scripts/anim.py`, procedural, 30 fps)

| Clip | Length | What | Event |
|---|---|---|---|
| Standing | 1.6 s loop | two wing beats (downstroke faster than the upstroke, fingers fold on the upstroke), 2 cm bob | |
| Walking | 0.8 s loop | one beat, 8° nose-down lean | |
| Running | 0.6 s loop | one beat, 14° lean, larger stroke | |
| Attack | 1.0 s | wings up and back, draws back, dives with a hard downstroke and rams with the cap's brow | **impact 0.45 s** |
| AttackRanged | 1.2 s | rears and spreads the wings high (018.att 0-2), stares; recoil and a beat at the release | **impact 0.62 s**, glow + release `pupil` |
| Hit | 0.5 s | knocked back and twisted, wings jerk up and flail | |
| Death | 1.6 s | wings clutch round the eye (018.att 3), tumbles, drops, rolls back with the wings spread on the floor | |
| Dead | 1.0 s | Death's last pose | |
| Fidget | 2.4 s | three beats while the big eye rolls left, right and up | |

Gates (`scripts/clip_gates.py export/xeen_beholderbat.glb 100`): max step / max accel (cm, cm/f²), seam, lowest units:
Standing 16.6/5.1, seam 0, 0.0; Walking 17.4/5.4, 0, +1.2; Running 25.0/10.2, 0, +0.8; Attack 38.6/30.0, +5.0;
AttackRanged 25.7/12.5, +6.0; Hit 33.4/25.0, +6.0; Fidget 15.7/4.8, seam 4.8 (ends on Standing's first frame), +1.4;
Death 55.7/50.2 (the clutch and drop), 0.0; Dead 0.0. The large steps are the wing tips (about 0.9 m from the body)
during the hard strokes.

Floor audit (`scripts/floor_check.py` = `floor_audit.audit` with this binding; the row flies): **flier, standing
0.0..7.3, walking 1.2..8.0, living lowest 0.0, corpse 0.0, no problems.**

## Textures

UVs `scripts/uv.py` (`uv_atlas.unwrap` defaults, the eye group at 2× density): PartUV charts (102 → 64), seam pass,
sparrow packing, no fallbacks. Measured on the runtime GLB (`texture_quality.py`): **atlas 80.1 %, density
p10/p50/p90 1759/1841/3638 (spread 2.07: the eye is 2× by design), 75 islands, fragments 0.3 %, stretch p90 1.13**.

`scripts/compose.py` paints at 4096 from each texel's rest-pose position (rasterised `uv3d.npz`) and downsamples once:
- eye: lemon sclera with mottling and an orange limbal shadow; 60 veins grown as branching random walks from the cap's
  rim toward the iris (and a few from below), red cores with an orange halo; blue iris with radial fibres, a collarette
  and a dark limbal ring; black pupil; a white highlight up and to the viewer's left (as in D18) and a faint one opposite;
- cap and curls: dark red flesh, muscle bundles and striations (in the height map too), the inner shell near black;
- small eye: white with a blue iris and its own highlight; lids pink-red;
- bones: red with rings; membranes: near-black leather with wrinkles along the bones, faint veins, a red trailing edge.
Then `bake_normal.py` (the height through a Bump node, Cycles tangent bake, +y up), `bake_ao.py`, the grade
(`--fine 1.0 --local 0.3 --ao-strength 0.5 --contrast 1.06 --saturation 1.1`), the eyes put back ungraded, and
`gutter_fill.py` last on every map.

Skin `xbb_a` (`scripts/tier_ramps.py`): four regions, ramps fitted to the paint (fit error mean 0.4-2.4 of 255), since
the paint was designed from D18's palette; another tier needs only new ramps. Native check (018.mon, hue classes,
sRGB means; the sprite carries baked shading): flesh painted 120/14/8 against native 140/6/6, membrane 33/21/22 against
18/18/18, sclera 245/222/39 against 197/199/25 (native p90 lighter), iris printed in the ramps report.

## Scale, LODs

Scale **100**, no `scale_reference` (the old binding's 155 with the Bat Queen's sprite as reference belonged to the MM6
bat body). LODs 12,592 / 6,296 / far ladder step r25_12 (2,266 / 750; LOD2 outline 0.8 %, colour 4.4; LOD3 1.8 %,
3.6; `review/far_lod_result.json`). Winding: 0 inverted closed parts.

## Checks

- `build-xeen/game/openyamm --world xeen --headless-validate-actor-models`: 342 descriptors on 94 models, **0 refused**.
- `tools/xeen/check_actor_heights.py`: 11312 **h 52, drawn top 55, ok (socket)**.
- `tools/xeen/build_world.py --check`: **0 differ, 0 stale**.
- In game, XD-21 (`build-xeen`, `review/ingame/tour_xd21.yml` and `tour_xd21_b.yml`; `sheet.jpg`, `sheet_b.jpg`):
  the bats fly in flapping, the yellow eye, blue iris, cap, small top eye and red wing bones read at range; a fire
  missile leaves with the pupil glow; the dying bat falls and lies with its wings spread, then turns into a loot bag
  after about 2 s like every corpse here. In the second tour the hostile spawn at y 1300 landed outside the room and
  shows nothing (those `h_*` frames are empty).
- Bestiary: `tools/xeen_site/capture_monsters.py --ids 11312 --jobs 1` → `output/xeen_site_monsters/11312.png`;
  `review/before_after.jpg` (D18, the old red MM6 bat, the new model).

## Meshy credits: 0 of 30

No Meshy job. Codex image generation (two design references) costs no credits.

## Rebuild

```sh
TOK=<lease>; cd level_generation/creatures/xeen_beholderbat_claude
TOK=$TOK scripts/chain_geo.sh            # build_model -> uv (refuses over a painted layout) -> dump_uv3d -> compose -> anim
TOK=$TOK scripts/step.sh bake_ao.py; TOK=$TOK scripts/step.sh bake_normal.py    # after a layout or height change
TOK=$TOK ../../../output/xeen_model_remake/heavyslot.sh 16 scripts/build_runtime.sh [--install]
python3 scripts/clip_gates.py export/xeen_beholderbat.glb 100; python3 scripts/floor_check.py
TOK=$TOK scripts/step.sh render_textured.py <prefix>; python3 scripts/join_any.py <prefix>
TOK=$TOK scripts/step.sh views.py work/anim_v1.blend <prefix> [Action frame]; python3 scripts/join.py <prefix>
TOK=$TOK scripts/step.sh clip_sheet.py 6 front; python3 scripts/sheet_join.py clips_front.png
```

## Open points

- The corpse's wing tips rest a few centimetres above the floor (the wings are spread from shoulders above the eye);
  the eye itself rests on the floor and the floor audit passes.
- Not yet seen on its placed spots in DD-02 (around 3136-3648, 2112, 1440), DD-10a/b or X3; only XD-21 and the bestiary.
- The cap's striations are procedural; at close range the cap reads smoother than the reference's ribbed muscle.
- No review viewer (`review/viewer/`) was made; the EEVEE sheets, clip sheets and in-game captures stand for it.
- Not accepted by the user.

LOD0 reduced post-install on 2026-12-01 by `xeen_beholderbat_reduce_claude` (12,592 -> 6,512; runtime 12,594 -> 6,514); a rebuild from this project must re-run that reduction.
