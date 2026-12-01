# Xeen Hell Hornet (N7: Hornets A-C), Claude project, 2026-12-01

Agent `xn-hornet` of the model remake ([MODEL_REMAKE_PLAN.md](../../../devdocs/xeen/MODEL_REMAKE_PLAN.md) §2 N7,
[brief](../xeen_model_audit_20261130/REMAKE_BRIEF.md)). Identity `xeen:hornet`, Meshy limit 45 credits, **15 spent**.
Family `hornets` (block 11350) in `assets_dev/worlds/xeen/source/monsters.yml`: Hell Hornet (11350, `Xeen Hornet A`),
Hornet Swarm (11351, B), Hornet Queen (11352, C); about 18 placed in D3 (the Aging Forest). Melee only (Phys, poison
or age bonus, no missile, no spell). Darkside image 20 (`sprites/dark/020.mon`, `.att`): a teal beetle-hornet hovering
with leaf-green wings, big gold compound eyes, beaded antennae, six black bulbous legs; its attack thrusts a red
proboscis at the party, drawn as a big red cone. Built with the [quadruped playbook](../CLAUDE_QUADRUPED_PLAYBOOK.md)
(flyers, floating heads, segmented creatures), [HD masters](../CLAUDE_HD_MASTER_REFERENCES.md),
[creature textures](../CLAUDE_CREATURE_TEXTURES.md), the [texture quality pass](../claude_shared/TEXTURE_QUALITY_PASS.md)
and the [LOD playbook](../LOD_PLAYBOOK.md).

**State: installed and bound.** `Xeen Hornet A/B/C` now use `worlds/xeen/models/xeen_hornet.glb` (skins `hornet_a`,
`hornet_b`, `hornet_c`); the MM8 wasp warrior (`xeen_m556` with its sword and shield copies) is no longer bound
anywhere. Seen in game (XD-21 tour, D3 outdoors) and in the bestiary. Not yet accepted by the user.

## Route decision: a new model, not the doom bug

D20 against `xeen_doombug.glb` (`review/` of `xeen_swarm_claude`): the doom bug is a wingless cricket with huge folded
jumping legs, a long ribbed abdomen, purple eyes and brown antennae. D20 has a round egg-shaped abdomen hanging under
the thorax, one pair of big opaque leaf wings, thick black bulbous legs, gold eyes, beaded antennae and a proboscis.
Deriving it would have meant new wings, new legs, a new abdomen and a new head paint, i.e. a new model on a borrowed
rig, and it would still read as a cricket. So: the standard 15-credit route (Smart Topology + 4K retexture), an
exoskeleton rig like the doom bug's, and procedural flyer clips like the guardian's and the flying feet's.

## Deliverables

| File | What |
|---|---|
| `assets_source/worlds/xeen/models/xeen_hornet.glb` (sha256 `703cef92...`) | installed source = `export/xeen_hornet.glb`; cooked runtime copy in `assets_dev/worlds/xeen/models/` |
| `integration/actors.yml` | the three binding blocks as merged |
| `references_hd/` | five Codex masters (1536x1024, two runs, medium effort), `CODEX_BRIEF.md`, `generation_runs.json`, `selected_views_review.png`, `masters_gate.png` (my gate sheet) |
| `native/` | the original frames `mon_0000..0007`, `att_0000..0003` with `*_frames.json`; `sheet_codex.png` (Codex input: wings up, wings down, attack) |
| `work/` | `hornet_clean.blend` (raw), `hornet_rig.blend` (rig, reduced, locked UVs), `hornet_anim.blend` (keyed master), `hornet_rig.json`, `hornet_anim_info.json`, `uv_report.json` |
| `textures/` | `hornet_basecolor_graded.png` (2K), `hornet_normal_1k`, `hornet_mr_1k` (R AO, G roughness, B 0), `hornet_region_mask.png` (R chitin, G wings, B eyes, A legs), `hornet_ramps.json`, `hornet_classes_2k.png`, `hornet_ao_2k.png` |
| `review/` | `raw_sheet.png`, `rig_sheet.png` (bones, dominant-bone colours), `clips_front.png`, `clips_side.png`, `clip_gates.txt`, `floor_audit.json`, `texture_quality.json`, `uv_quality_upload.json`, `uv_heat_*.png`, `ingame_xd21.jpg`, `ingame_xd21_row.png`, `ingame_d3.jpg`, `ingame_d3_close.png`, `before_after.jpg` |

## Mesh and rig

Meshy Smart Topology v1 (meshy-t2, 15k, from `00_three_quarter.png`): 15,515 triangles in 47 closed pieces (head,
thorax, abdomen, two eyes, two mandibles, the proboscis, two wings flat in the frontal plane, 21 antenna beads, and
**eight legs** with a separate claw each). D20 has six legs, so `scripts/rig_hornet.py` deletes the innermost hanging
pair (pieces 4 and 9 with claws 34 and 24). Scaled to 1.60 m wingspan (0.78 m long, 0.87 m to the antenna tips),
forward -Y.

Exoskeleton rig `Hornet_Rig` (`scripts/rig_hornet.py`), forward -Y, L = +X: `Body` (hover root, thorax) > `Head`
(head, eyes, mandibles) > `Proboscis`, `AntL1-3`, `AntR1-3` (beads bound in thirds along each antenna); `Body` >
`Abdomen`; `Body` > `WingL`, `WingR` (hinge at the wing root); per leg `Femur_k` > `Tibia_k` > `Tarsus_k` (k = L1 front,
raised beside the head; L2 middle; L3 hind). Each leg is one bulbous piece: femur and tibia split at the constriction
nearest the middle of the leg (an 8 % blend), the claw rigid on the tarsus. Every other piece binds 100 % to its bone;
0 unweighted vertices. Reduction after weighting, per piece class (beads 0.35, legs 0.5, core 0.55, claws and wings 0.6,
face parts 0.7): **7,069 triangles**.

## Clips (`scripts/anim_hornet.py`, 30 fps, procedural)

The wings are modelled flat in the frontal plane (as the sprite shows them); every clip leans them back 50 degrees
about their span axis (`WING_TILT`) so they read from the side and above, and strokes them about the body's forward
axis at **7.5 beats a second** (4 frames a beat, a buzz; the per-frame vertex step is dominated by the wing tips).

| Clip | Length | What | Event |
|---|---|---|---|
| Standing | 2.0 s loop | hover: 2 cm bob, slight pitch/roll sway, wings buzz, legs dangle and sway, antennae wave, abdomen pulses | |
| Walking | 1.0 s loop | 10 degree nose-down lean, legs trail back | stride 0.5 m |
| Running | 0.8 s loop | 18 degree lean, legs swept back and up, wider beat | stride 0.8 m |
| Attack | 1.0 s | rears back 8 cm with the abdomen tucked, then lunges 9 cm while the proboscis swings forward to point at the party and thrusts out to x2.6 length and x2.3 width (the att frames' red cone) | **impact 0.45 s** (full reach) |
| Hit | 0.5 s | knocked back 9 cm with a 14 degree roll and a yaw, wings flare, legs flinch | |
| Death | 1.6 s | the wings stall, it rolls onto its back while it drops, the curved body is pitched flat (-21 degrees, found by the least height spread), legs curl up, the wings settle near flat on the floor | |
| Dead | 1.0 s | Death's last pose (on its back, legs curled) | |
| Fidget | 2.0 s | the front legs rub the face twice, the head turns, an antenna twitch | |

Attack, Hit and Fidget start on Standing's frame 0 (the same hover terms at zero keys) and blend into Standing's frame 0
over their last 0.3/0.2/0.3 s, so their seams are 0.

**Flyer floor rule:** one uniform lift (-3.35 cm, i.e. the measured living clips sat that high) in every living clip
so the lowest point over all living clips (the Attack's tucked abdomen) meets the floor; the death eases it out and
lands the corpse on the floor. No `z_offset`.

Gates (`scripts/clip_gates.py export/xeen_hornet.glb 162`, `review/clip_gates.txt`):

| Clip | Step cm | Accel cm/f² | Seam cm | Lowest units |
|---|---|---|---|---|
| Standing | 38.9 | 76.6 | 0.00 (loop) | +6.09 |
| Walking | 42.0 | 81.6 | 0.00 (loop) | +1.92 |
| Running | 46.8 | 90.8 | 0.00 (loop) | +7.94 |
| Attack | 49.5 | 94.2 | 0.00 | 0.00 |
| Hit | 54.8 | 81.8 | 0.00 | +7.67 |
| Death | 39.5 | 70.1 | (ends dead) | 0.00 |
| Dead | 0.00 | 0.00 | 0.00 | 0.00 |
| Fidget | 38.9 | 76.6 | 0.00 | +6.09 |

The step and acceleration maxima are the wing tips in the buzz (0.7 m wings, ±32 degrees in 2 frames), by design; the
body moves smoothly (clip sheets). Floor audit (`floor_audit.audit('xeen', 'Xeen Hornet*', ...)` with the binding,
`review/floor_audit.json`): **all three flier, standing 7.7..12.5 (C 10.0..16.3), walking 3.5..18.9 (C 4.6..24.6),
living lowest 0.0, corpse 0.0 world units, no problems.**

## Textures

UVs (`rig_hornet.py`, `uv_atlas.unwrap` defaults, `cut_closed`, head, proboscis and first antenna thirds 1.5x denser):
PartUV charts, seam pass, sparrow packing, **no fallback**. Meshy `hornet_retexture_v1` (meshy-7, 4K, PBR, original
UVs; views 01, 03, 02, 04) returned the same layout. Quality (`texture_quality.py export/xeen_hornet.glb`, LOD0):
**atlas 76.4 %, density p10/p50/p90 1734/1944/2840 (spread 1.64: the head parts are 1.5x denser by design), 73
islands, fragments 0.0 %, stretch p90 1.12.**

`scripts/compose.py`: colour 4K -> 2K once (Lanczos), normal and ORM to 1K (roughness clipped 0.3-0.85, glossy chitin);
part classes rasterised from the UV triangles' dominant bones (`scripts/dump_classes.py`). Region mask: R chitin =
core and antenna texels in the teal paint (hue 140-230, saturation >= 0.12), G = the wing triangles, B eyes = core
texels in the gold paint (hue 30-80, saturation >= 0.35), A = the leg and claw triangles; the red proboscis stays
outside every channel (red in every tier). Gentle grade (`--fine 1.0 --local 0.3 --ao-strength 0.5 --contrast 1.06
--saturation 1.15`), `gutter_fill.py` last on every map. Specular 0, metallic 0.

## Skins (`scripts/tier_ramps.py`, `textures/hornet_ramps.json`)

| Skin | Monster | Chitin / wings / eyes / legs | Tier-A-style fit mean / p95 (8-bit) |
|---|---|---|---|
| `hornet_a` | Hell Hornet | D20: teal 36,94,104 (sprite median 28,68,76 at about 1.35x) / the paint's yellow-green leaves / the paint's gold / black 32,32,34 | 0.07/0.10, **5.1/25.8**, 1.7/5.7, 0.07/0.09 |
| `hornet_b` | Hornet Swarm | amber-bronze 124,78,26 / olive-yellow 168,160,36 / red 176,40,18 / dark brown 44,30,20 | all under 0.1 |
| `hornet_c` | Hornet Queen | royal violet 82,40,124 / deep emerald 28,140,72 / crimson 196,22,44 / black-violet 36,24,44 | all under 0.1 |

Hornet Swarm and Hornet Queen have no Xeen image (only D20 exists): their colours are my design calls, chosen to be
told apart at a glance from the teal Hell Hornet and from each other, and the queen is the biggest and richest. The
tier-A wing ramp error (5.1 mean, 25.8 p95) is the luminance ramp flattening the yellow-green leaf against its darker
green veins; in game the wings still read as the sprite's green leaves (`review/ingame_d3_close.png`).

## Scale, LODs

Scale **162** (A, B): D20's fly frames average 5,972 px of silhouette at 1.34 units/px against the model's mean front
silhouette over Standing, 0.406 m² (`scripts/front_area.py`, `front_area_px.py`): area 162.5, width 162.9 (height 141).
That gives a 259-unit wingspan and a 141-unit drawn top. **Hornet Queen 211** (x1.3). The descriptor height stays 220
(Wasp Warrior's): lowering it to the drawn top would make `build_world.py` ask for a D3 rebuild (D3 places actors at
the descriptor height); `check_actor_heights.py` accepts 220 (melee-only rows, under 1.6x the drawn top).

LODs **7,069 / 3,533 / 1,747 / 878** (LOD1 `tools/build_actor_lods.py`; LOD2/3 the `repair.py` ladder in the project
copy `lodrepair/`, first step **r25_12** accepted: LOD2 outline 5.2 %, colour 7.2; LOD3 3.7 % / 5.4); `verify_far_only`
OK; shadow LODs tucked (max 15 mm). Winding: 0 inverted closed parts. `lodrepair/work/hornet/xeen_hornet/` keeps
`r25_12.built.glb` and `bake_r25_12/` for map-only reruns (the audit renders were deleted for disk space).

## Binding

`Xeen Hornet A/B/C`: `xeen_hornet.glb`, scales 162 / 162 / 211, `yaw_offset -pi/2`, skins `hornet_a/b/c`, `cast:
Attack`, `run: Running`, `stride_length 0.5`, `run_stride_length 0.8`, `gait_rate [0.8, 1.5]`, `upper_body_root:
Body`, look on `Head` (30/20 degrees), `sockets: {}`, `events.attack_melee.impact 0.45`; clips standing Standing,
walking Walking, attack_melee and attack_ranged Attack (the same role keys as the old binding; no missile on the
rows), hit Hit, dying Death, dead Dead, fidget Fidget; no attachments. `monsters.yml` `hornets`: `model:
worlds/xeen/models/xeen_hornet.glb`, tier skins `hornet_a/b/c` (`sprites: Wasp Warrior` stays for the billboard mode). The edit was
`scripts/bind_edit.py` under `flock output/xeen_locks/bindings.lock`.

## Checks

- `build-xeen/game/openyamm --world xeen --headless-validate-actor-models`: 342 descriptors on 90 models, **0 refused**.
- `tools/xeen/check_actor_heights.py`: exit 0; the three rows `ok` (h 220, drawn top 141 / 141 / 184).
- `tools/xeen/build_world.py --check`: **0 differ**, 0 stale.
- Floor audit and clip gates above.
- In game: XD-21 tour (`scripts/tour_xd21.yml`, `scripts/tour_d3.yml`: the three tiers frozen, forced LOD 2 and 3, then live: the
  hover, the proboscis attack, the death) and D3 outdoors at the placed Hell Hornet group near (-5300, -300) with a
  Swarm and a Queen spawned (`review/ingame_d3.jpg`). They load at every LOD, the tiers read apart, the attack's red
  proboscis shows, the fall lands on the back. The engine sinks a corpse 0.1 s after its death clip and leaves the loot
  satchel, so the Dead pose is only seen briefly.
- Bestiary: `capture_monsters.py --ids 11350,11351,11352 --jobs 1`; before/after sheet `review/before_after.jpg`
  (the old captures are kept in `review/before_captures/`).

## Meshy credits: 15 of 45

| Job | Kind | Credits | Task |
|---|---|---|---|
| `hornet_smart_topology_v1` | image-to-3d, meshy-t2 smart-topology 15k, no texture | 5 | `01a2324b-0715-7027-bdea-4b7107c71a4d` |
| `hornet_retexture_v1` | retexture, meshy-7, 4K, PBR, original UVs | 10 | `01a23254-6a05-7594-9276-a3925bd758da` |

## Rebuild

```sh
TOK=<lease>; cd level_generation/creatures/xeen_hornet_claude
TOK=$TOK scripts/step.sh pieces.py hornet_smart_topology_v1 hornet 1.6
# rig_hornet.py refuses to run once texturing/hornet_upload.glb exists (the paint belongs to that layout);
# `rig_hornet.py tree` makes the rig only (work/hornet_rig_tree.blend)
TOK=$TOK scripts/step.sh dump_classes.py; TOK=$TOK scripts/step.sh bake_ao.py     # only after a layout change
TOK=$TOK scripts/step.sh anim_hornet.py
TOK=$TOK scripts/build_runtime.sh --install   # compose, grade, gutter fill, ramps, export, LODs, skins, far LODs
python3 scripts/clip_gates.py export/xeen_hornet.glb 162
TOK=$TOK scripts/step.sh clip_sheet.py 7 front && python3 scripts/sheet_join.py clips_front.png
python3 scripts/before_after.py
```

## Known limits and open points

- Not accepted by the user. The Swarm and Queen colours are invented (no Xeen image).
- The descriptor height stays 220 (no D3 rebuild): a later D3 rebuild could take `height: 141` (queen 184).
- The wings are rigid leaves (no bend); the buzz at 30 fps is a 4-frame stroke, not a blur.
- The antenna beads are separate pieces (Meshy modelled them so); they ride three bones per antenna.
- No review viewer page was made (not asked); the in-game captures and clip sheets are the review.
- `xeen_m556.glb` and its sword and shield copies are still installed but no binding uses them now; I left them
  in place (another lane may want them; removing installed files is not mine to do).
