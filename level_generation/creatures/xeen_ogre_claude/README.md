# Xeen Ogre (Ogre, Ogre Brute, Ogre Chief, Ogre Chieftain), N10 of the model remake, 2026-12-01

Clouds of Xeen image 32 (`native/xeen_mon_*.png`, `xeen_att_*.png`, extracted by `xn-giant` from
`reference/mm4_5_world_of_xeen/unpacked/sprites/xeen/032.*`): a squat brute with a huge, bald, warty, onion-shaped head
sitting straight on its shoulders, grey-blue eyes, a cheek-to-cheek grin with red lips, teeth and lower fangs, a shaggy
black fur tunic over a round body, long thin brown arms with yellow claws, thin bowed legs and long flat frog feet with
three yellow-clawed toes. Its attack flexes, roars with a huge fanged mouth and lunges with spread claws (`att` 1-3).
Built by agent `xn-ogre` for D-243 / [MODEL_REMAKE_PLAN.md](../../../devdocs/xeen/MODEL_REMAKE_PLAN.md) (the Clouds ogres
get a new model; the Darkside rows stay on `xeen_ogr` with D42 skins, `xeen_tiers_claude/remake_d/`). Humanoid playbook
default route on the giant's scripts (`../xeen_giant_claude/`), the orc's skin/tunic rules (`../xeen_orc_claude/`).
Technical completion only: the user has not reviewed it.

## Deliverables

| Item | Value |
|---|---|
| Body | `assets_source/worlds/xeen/models/xeen_ogre.glb` (= `export/xeen_ogre.glb`, far LODs from `lodrepair/`), installed with `tools/install_model.py --world xeen`. No attachments: the X32 ogre fights with its claws, so the MM6 ogre's sword is gone |
| Rows | Xeen Ogre A (11060 Ogre), B (11061 Ogre Brute), C (11062 Ogre Chief), Xeen Ogre Chieftain (11063, XD-27's boss): about 78 encounters on X2, X4, X5 and XD-27. **Not touched:** Ogre D-G and Graalg (Darkside 42, still `xeen_ogr`) |
| Binding | `integration/actors.yml` (`scripts/make_bindings.py`), merged by `scripts/bind_locked.sh` (`../xeen_tiers_claude/bind.py`) under `output/xeen_locks/bindings.lock`; `--headless-validate-actor-models`: **342 descriptors on 95 models, 0 refused** |
| monsters.yml | tiers A/B/C and the `ogre_chieftain` boss carry `model: worlds/xeen/models/xeen_ogre.glb` and skins `ogre_a/b/c` and `ogre_chieftain` (the family `model:` stays `xeen_ogr` for the Darkside tiers, as trolls C and the giants do per tier); `build_world.py`: 0 changed, `--check` 0 differ |
| Triangles | LOD0 / 1 / 2 / 3: **11,494 / 5,745 / 2,864 / 1,434** (skin 9.1k with head, hands and legs below the fur kept, fur tunic 1.4k, eyes and teeth 1.0k); Smart Topology 15.6k |
| Skeleton | 52 `B_*` bones from the humanoid set + forearm / upper-arm twist bones; no props, no sockets |
| Height / scale | 1.80 m to the scalp in the bind pose; the hunched Standing clip tops at 1.69 m. Scale **105**: standing 177 units = the rows' collision height (177, radius 63), bind pose 189 (the MM6 ogre drew 196). No map needs a rebuild |
| Textures | body 1K + head 1K sets from one 4K paint (colour, normal, ORM: R baked AO, G roughness 0.45-0.95, B 0), merged at runtime into 2080x1024 atlases; RGBA region masks on both sets |
| Meshy credits | **20** (budget 20-25, stop at 45): Smart Topology 5, auto-rig 5, retexture 10 (4K, body and head in one paint) |

## HD masters (step 0)

`references_hd/`: Codex run 1 (`00_three_quarter`, one correction for the side margin) and run 2 (`01`-`04`), brief
`CODEX_BRIEF.md`, ledger `generation_runs.json`, sheet `selected_views_review.png`, sha256 in
`creature_3d_progress.json`. Gate: identity, palette, three toes per foot, the same pose in all five, sides correct.
Remaining faults: a faint semi-transparent halo around all five (low alpha, no effect on Meshy), and the masters draw
four fingers and a thumb while Smart Topology returned **three fingers and a thumb** (accepted: a monster hand; the
paint put the yellow claws on the three tips).

## Skins (`scripts/tier_ramps_ogre.py`, `textures/ogre_ramps.json`)

One shared set, four regions (`scripts/compose_ogre.py`): R fur tunic (garment 1), G skin (the skin shell minus claws
and lips), B claws (yellow nails and toe claws), A eye irises. Lips, eye whites and teeth keep their paint. Xeen draws
every Clouds tier with image 32, so only `ogre_a` is native; the rest are design calls (mid colour on the paint's own
shading, the giant's rule). Native fit: skin 2.1 / 6.0, fur 3.7 / 22.7 levels (mean / p95).

| Skin | Row | Look |
|---|---|---|
| `ogre_a` | Ogre (A) | X32 as painted: tan-brown skin, black-grey fur, yellow claws, grey-blue eyes |
| `ogre_b` | Ogre Brute (B) | ruddy chestnut skin, dark brown bear fur, horn-ivory claws, amber eyes |
| `ogre_c` | Ogre Chief (C) | dark umber skin, silver-grey wolf fur, yellow claws, yellow eyes |
| `ogre_chieftain` | Ogre Chieftain (boss) | the Chieftain's own: ochre-bronze skin, crimson-dyed fur, gold claws, red eyes |

Renders: `review/tiers_v1.png` (Blender), `review/ingame/xd21_tiers.png` (game).

## Clips (30 fps; `work/clip_timing.json`)

Names as the old bindings used (`Standing`, `Walking`, `Attack`, `Hit`, `Death`, `Dead`, `Fidget`); the run is
`Running` (as the giant and orc; the MM6 ogre's `Jog` / `Sprint` pair is gone, `run: Running`, no sprint). Melee only:
the rows have no missile or spell (`attack_ranged` and nothing else map to `Attack`, as before). G1 on Mixamo's Warrok
brute: `review/g1/` and `../xeen_giant_claude/review/g1/`.

| Role | Source | Notes |
|---|---|---|
| Standing (4.0 s) | Mixamo Mutant Breathing Idle | hunched, elbows out, hands on the thighs: X32's standing pose |
| Walking (1.43 s) | Mixamo Mutant Walking | carries root motion in the library; `scripts/inplace.py` removes the 2.03 m travel per cycle -> **stride 2.03 m** (1.42 m/s) |
| Running (0.87 s) | Mixamo Mutant Run through `run_fit.py` (`RUN_SRC`) | source ankle paths, **stride 2.54 m** (planted-foot speed x cycle, `stride.py`) |
| Attack (2.67 s) | Mixamo Mutant Swiping (planted) | the left claw thrown back, over the top and down across the front (X32's lunge with spread claws); **impact 1.363 s** = the left hand at 95 % of its 1.24 m fall (frames 37-42); the source's own swipe peaks at 24-31 m/s |
| Hit (0.5 s) | set Unarmed get-hit F1 | |
| Death (4.6 s) / Dead | Mixamo Mutant Dying | falls on its back; travel halved |
| Fidget (4.67 s) | Mixamo Mutant Flexing Muscles (planted) | X32's `att` frame 1 flex |

Fingers keep 25 % of the source curl (open claws, `fingers_relax.py`); the thumb keeps 0 % (below).

## Mesh and rig decisions (all in the chain)

- **Hands: thumb + three fingers** (`fit_fingers.py`): the hand ball is 0.42 m (long fingers), the thumb is the first
  small piece on the body side (the A-pose thumbs point inward), the pinky chain is a copy of the ring's with no
  vertices (`finger_weights.py` skips it). `scripts/diag_split.py` prints the split per depth.
- **Thumb at rest** (`fingers_relax.py THUMB_K=0`): only the outer half of the inturned thumb separates from the palm,
  so the hand -> thumb weight step sits mid-thumb; any curl stretched it 4-11x. Held at its open rest pose: 1.6x.
- **Rigid head above the collar** (`weights_fix.py`): Meshy spread spine, clavicle and neck weight over the jaw of the
  neckless head and the grin stretched in the hunched idle. The visible head skin (flood fill from the scalp that stops
  at skin under the tunic) is 100 % head, ramped over three edge rings below.
- **Trunk rule** widened to the 0.96 m belly (|x| < 0.42 m) and kept off hand and finger vertices (an inturned thumb
  tip on the pelvis drew 80 cm needles).
- **Reduction** keeps the bare legs and feet (z < 0.62 m) at full density: decimated with the rest they collapsed into
  spikes. The skin under the tunic is deleted first (the orc's rule).
- G6 counts skin + tunic as the closed body (`CLOSED = (0, 1)` in `g6_contacts.py`), since the skin under the fur is gone.

## Gates (final `work/rig_v5.blend`; `review/gates_final.txt`)

- Wrist swing <= **57 deg** in every clip (`wrist_ease.py KEEP=0.15`; the swipe's right hand was 99).
- G5 hand stretch **<= 1.63x** in every clip (both hands).
- G6 contacts (skin + tunic closed, inside test with ray parity; tunic and head pieces by proximity): **0** in every
  clip. In the hands-on-thighs idle the hands stay 16-25 cm off the legs.
- Soles (`sole_probe.py`): Standing, Attack, Fidget 0; Walking -0.5..+0.7 cm; Running 0; Hit -1.5..+1.6 (a 1.6 cm hop
  at frames 4-5).
- Jerk (`jerk_probe.py`): Attack steps up to 36 deg per 1/48 s on the arms around 1.2 s: the source swipe itself.
- Installed floor audit (`floor_audit.py --world xeen --match 'Xeen Ogre [ABC]'` and `'Xeen Ogre Chieftain'`): stand 0,
  walk -0.5..+0.7, living -1.5, dead 0, **0 problems** in all four.
- `check_actor_heights.py`: clean (h 177, drawn top 189; no ranged rows).
- Texture quality (`texture_quality.py`, pre-merge): body atlas **73.8 %**, spread 1.16, fragments 0.2 %, stretch p90
  1.19; head atlas **63.1 %** (below the 65 % minimum, see open points), spread 1.17, fragments 0 %, stretch p90 1.23.
- LODs: LOD1 `build_actor_lods.py`; LOD2/3 the ladder (`lodrepair/`), **r25_12 accepted** (LOD2 outline 1.9 % / colour
  7.6, LOD3 3.8 % / 7.5; the plain build scored 3.1 / 9.4 and 7.4 / 13.3); `verify_far_only.py` OK; winding 0 inverted.

## In game (`build-xeen`)

- XD-21 tour (`review/ingame/tour_xd21.yml`): `review/ingame/xd21_tiers.png` (A, B, C, Chieftain side by side),
  `review/ingame/xd21_sheet.png` (deaths, then an Ogre and the Chieftain closing in and swiping),
  `review/ingame/death_sheet.png` (the fall; the bodies then sink into loot satchels, the engine's corpse rule).
- X4, the placed group at (21500, -11300): `review/ingame/x4_sheet.png` (`tour_x4.yml`, party at 21550 -12500 1760):
  the A and B ogres in daylight walking in and attacking.
- Bestiary recaptured for 11060-11063 (`tools/xeen_site/capture_monsters.py --jobs 1`); old captures in
  `review/before/`. **Before/after sheet: `review/before_after.jpg`** (`scripts/before_after.py`: X32, the MM6-ogre
  capture, the new capture).

## Replay

```sh
TOK=<lease>; P=level_generation/creatures/xeen_ogre_claude
# one-off: examine_parts.py (HEIGHT=1.8, st_v1), export_clean.py -> requests/rig_v1.json, meshy_joints.py,
#          work/source_rest.json copied from xeen_giant_claude (Unarmed.glb rest)
TOK=$TOK STAGE=rig $P/scripts/rebuild.sh
TOK=$TOK STAGE=anim $P/scripts/rebuild.sh
TOK=$TOK $P/scripts/gates.sh
# textures (once, layout locked): uv_ogre.py -> texturing/ogre_upload.glb, requests/retexture_v1.json; dump_uv_sets.py,
#          bake_ao_ogre.py, compose_ogre.py; cp work/uv_v1.blend work/rig_v6.blend (first time only)
TOK=$TOK $P/scripts/build_runtime.sh
TOK=$TOK LOD_REPAIR_PYTHON=$PWD/../lod_repair_claude/venv/bin/python python3 lodrepair/scripts/repair.py \
  --source $PWD/export/xeen_ogre.glb xeen_ogre      # from the project folder -> lodrepair/export -> export/xeen_ogre.glb
python3 tools/install_model.py $P/export/xeen_ogre.glb --world xeen
python3 $P/scripts/make_bindings.py; flock output/xeen_locks/bindings.lock $P/scripts/bind_locked.sh
```

Review helpers: `clip_sheet.py` (clay frames), `render_clip_glb.py` (textured, party camera), `tier_bake.py` +
`tier_render.py`, `finger_labels_view.py` (`FL_C`, `FL_H` frame the hand), `before_after.py`.

## Open points

- **Head atlas 63.1 %**, under the 65 % minimum: one large irregular face chart; sparrow packed it into 92 % of the
  width at every start fill and run length tried (`uv_report_run1/2.json`, `HEAD_FILL`). The head set is the head's
  alone, so its density (median 579 texels per creature size) is still above the body's share. Left as is.
- Three fingers and a thumb where the masters drew four; the thumb does not move.
- No open-mouth roar: the mesh has no jaw bone or mouth cavity, so X32's huge fanged roar is body language only
  (Attack, Fidget). A jaw would need a mouth interior and a new paint.
- From the side, the fur tunic's leg holes show as dark ovals at the hips, and the tunic creases at the shoulder in
  Hit frames 2-5; from the party's view neither stands out.
- Walking: the stance-phase foot speed (1.68 m/s) is above the cycle average (1.42 m/s), so the planted foot slides a
  little mid-stance.
- Tier colours B, C and the Chieftain are design calls from one sprite. The yellow claws read very bright in daylight.
- `xeen_ogr` stays bound by Ogre D-G and Graalg (D42), so it is not retired.

LOD0 reduced post-install on 2026-12-01 by `xeen_ogre_reduce_claude`; a rebuild from this project must re-run that reduction.
