# Xeen jester (Mad Fool, Polter-Fool), 2026-12-01

D-243 (`devdocs/xeen/reviews/D243_DECISION.md`), item N11 of the model remake, agent `xn-jester` (brief:
`../xeen_model_audit_20261130/REMAKE_BRIEF.md`). Clouds of Xeen image 10 (`reference/mm4_5_world_of_xeen/unpacked/
sprites/xeen/010.mon`, `010.att`; frames and 4x sheets in `native/`), drawn by Xeen's Mad Fool (index 10) and
Polter-Fool (index 78): a slim, dark-skinned jester in a grey, white and charcoal diamond-check body suit and a
three-pointed belled cap, brown slouched boots, juggling red, green and blue balls; the attack frames gather the balls
into a burst, the last one has them dropped round his feet.

Built on the [humanoid playbook](../CLAUDE_HUMANOID_NPC_PLAYBOOK.md) default route with the ninja's scripts
(`../xeen_ninja_claude/`, which came from the sorceress's): Codex HD masters -> Meshy Smart Topology -> source-frame
rig with gates -> library clips + authored juggling arms -> ball bones -> PartUV/sparrow atlas + one Meshy 4K paint
(body set + 1K head set) -> region tiers, one of them blended -> LOD ladder -> install -> bind. Technical completion;
no user artistic review yet.

## Deliverables

| Item | Value |
|---|---|
| Model | `assets_source/worlds/xeen/models/xeen_jester.glb` (= `export/xeen_jester.glb`), cooked into `assets_dev/worlds/xeen/models/` by `install_model.py --world xeen` |
| Rows | **Xeen Madman B** (Mad Fool, 11231) skin `xjst_a`; **Xeen Spirit A** (Polter-Fool, 11260) skin `xjst_p`. `integration/actors.yml` (`scripts/make_integration.py`), merged by `../xeen_tiers_claude/bind.py` and `scripts/bind_rows.py` (monsters.yml) inside the bindings lock; validation 342 descriptors, 0 refused; `build_world.py --check` 0 differ |
| Triangles | LOD0/1/2/3 **10,046 / 5,022 / 2,511 / 1,252** (body 9,542 + 3 balls x 168); Smart Topology 15,868 -> 9,542 after weighting (head and hands protected) |
| Skeleton | 52 `B_*` bones from the humanoid set + twist bones + `Ball_R`, `Ball_G`, `Ball_B` (root bones, keyed per clip) + sockets `Socket_RightPalm` / `Socket_LeftPalm` |
| Height / scale | 1.60 m to the crown, 1.72 m to the back cap point; scale **100** (172 units drawn; descriptor heights 161 / 180) |
| Textures | body 1K + head 1K sets (colour, normal, ORM), merged at runtime into one 2080 x 1024 atlas set (`merge_head_material.py`); the balls are three 14-texel swatches in free texels of the body set |
| Meshy credits | **20 of 45**: Smart Topology 5 (`smart_topology_v1`), auto-rig 5 (`rig_v1`), retexture 10 (`retexture_v1`, 4K on our UVs, body and head in one paint) |

## Skins (`scripts/compose_jester.py`, `scripts/tier_ramps_jester.py`)

Regions on body and head: R the diamond check (suit and cap), G bare skin, B the boots, A the small parts (bells and
clappers, eyes, teeth, tongue, lips, the balls' swatches).

| Skin | Row | Look |
|---|---|---|
| `xjst_a` | Mad Fool | native (image 10): R/G/B ramps fitted to the paint (mean error 1.1 / 2.4 / 2.4 of 255); three ramps only, so the A parts (gold bells, red lips, red/green/blue balls) keep their paint |
| `xjst_p` | Polter-Fool | the spectral tier: every region pale blue-white (check `#c8d8ee` at contrast 0.45, skin `#b2c4e2`, boots `#a0b2d4`, small parts and balls `#dee8f8`), material **alphaMode BLEND, base alpha 0.5**, single-sided |

**How the see-through works** (as `mm9_ghost`: the engine resolves the material per variant, so only `xjst_p` draws
blended; `region_variants.py --extra Jester_P material.alphaMode="BLEND"`, `pbr.baseColorFactor`):
- A blended creature primitive writes no depth and draws in its authored triangle order; primitives sort back to
  front by their main joint each frame. `scripts/finish_blend.py` (last step, every colour LOD) therefore splits the
  merged primitive into six: each forearm with hand and fingers (they juggle in front of the chest), each ball, and
  the body, whose triangles go legs -> trunk -> head from its joint outward (eyes, teeth, tongue first, cap points
  and bells last).
- The primitives' default material is the blended one: the loader reorders a primitive for the vertex cache unless
  its default material is blended (the cook checks every variant). Bindings always name a skin.
- Dedicated shadow LODs are dropped (the loader refuses them when any variant is blended): the Mad Fool casts its
  shadow from the colour LODs, the Polter-Fool casts none.
- First in-game look at alpha 0.62 with full-contrast diamonds read nearly opaque (`review/ingame/crop_xd21a_frozen_alpha062.png`);
  0.5 with the flattened check reads as a ghost (the door and the skeletons' swords show through:
  `review/ingame/crop_xd21b_frozen.png`, `crop_x5_live2.png`).

## Design calls

- **Rows.** The Mad Fool row exists (madmen B, 11231; the family keeps its `PeasantM2` stand-in, MM6's madman, for
  A, C and D). It has no placed actor (`tiercounts.json`); it is checked by spawning. The Polter-Fool is placed 16
  times on X5 (Winterkill's ghost waves).
- **On foot, no hover.** The Polter-Fool row flew only because it borrowed the sheet ghost's descriptor; Xeen's own
  data has monster 78 on foot (`flying 0`, as for the Annihilator). `fly: N` on the tier; no z_offset (it would float
  the corpse too). The floor audit judges both rows as ground actors: ok.
- **Attack.** Both rows are melee only, so no thrown ball: a front kick (Mixamo "Standing Melee Attack Kick Ver. 2",
  arms flung out, toward the party), impact 0.631 s (the right foot at 95 % of its 1.68 m forward travel). During the
  kick the three balls are tossed high and fanned out and land back in his hands as the clip returns to Standing.
- **Juggling** (`scripts/author_juggle.py`, `scripts/juggle_balls.py`): a three-ball cascade authored over the clip's
  own body. Hands alternate throws every beat, scoop inward with the ball (dwell), throw at their inner point, catch
  at their outer point; balls fly F = 3 beats - dwell under gravity from palm to palm and ride the palm in between,
  all from the final posed palms, so they never leave a hand by a gap. No library clip juggles (`anim_library` has
  none; Scary Clown clips are discards).
  - Standing (Standard Idle body, doubled to 6.0 s) and Walking (Mixamo Walk doubled to 2.0 s): beat 0.333 s,
    dwell 0.36 s, balls rise 0.50 m (about head height).
  - Fidget (Standard Idle body, 3.0 s): a high cascade, beat 0.5 s, dwell 0.6 s, balls rise 1.0 m (over the cap).
  - Running: red and blue in the right palm, green in the left. Hit: knocked up 0.3 m and caught back.
  - Death: they fly out in front, fall, bounce once and roll clear of the falling body (feet reach 0.82 m forward);
    Dead keeps them on the floor beside the corpse, as image 10's last attack frame shows them.
- **Hands.** Smart Topology gave a thumb and three fingers on both hands (as the MM6 ogre): fingers fitted as index,
  middle, pinky (`fit_fingers.py` NPIECES 4); the ring chain is unweighted. The open palms are the sprite's.
- **Head set** holds the face and the cap round it plus eyes, teeth and tongue; the cap's points and bells are in
  the body set so the face keeps its density. Its first layouts packed 52-53 % (one large chart); PartUV 1.05 with no
  seam merging on the head (`HEAD_SEAM_ROUNDS=0`) gave 78 %.

## Clips (30 fps; `work/clip_timing.json`, `work/juggle.json`)

| Role | Source | Notes |
|---|---|---|
| Standing (6.0 s) | Mixamo Standard Idle x2 + cascade arms | loops (two 3 s idles, three cascades) |
| Walking (2.0 s) | Mixamo Walk x2 + cascade arms | stride 3.04 m per loop (1.52 m/s) |
| Running (0.73 s) | Mixamo Standard Run (`run_fit.py`) | stride 2.08 m; balls held |
| Attack (1.4 s) | Mixamo Standing Melee Attack Kick Ver. 2 (not planted: the kick needs the legs) | eased from/to Standing; impact 0.631 s; `elbow_clear.py` lifts the left hand off the raised knee (3.1 cm -> 0) |
| Hit (0.5 s) | set Unarmed get-hit F1 | |
| Death (3.63 s) / Dead | Mixamo Standing React Death Backward, travel halved | floor pass clamps every key (smoothing had left -2.6 cm) |
| Fidget (3.0 s) | Mixamo Standard Idle + high cascade | |

G1 candidates on our body: `review/g1_front.png`, `g1_left.png` (set Unarmed Kick R1/R2, Mixamo kick Ver. 1/2,
Standing Melee Kick, Kicking (2)/(4)).

## Gates (final `work/rig_v5.blend`, `logs/gates_v5b.log`)

- G3: Meshy axial joints, clavicles, shoulders, hips, knees, elbows; wrists at the narrowest ring near Meshy's wrist
  (perimeter 13 cm), ankles at the narrowest boot ring (`fit_jester_joints.py`). Frame error 0; hand X-rays
  `review/g3_hands.png` (chains inside thumb and the three fingers).
- Wrist swing <= 58 deg in every clip (juggling palms up). Forearm twist continuous; the Mixamo clips roll the hand
  up to -110..127 deg (Death L, Attack L -27..100), shared by the twist bones; juggling clips -27..29 deg.
- G5 hand stretch max **2.65x** (Hit L; limit ~4.5x).
- G6 contacts on the closed skin: **0** in every clip (after the Attack left-hand clearance).
- Balls (`ball_gate.py`): clearance to the body >= -0.7 cm in every clip (a ball rests on the palm); Death's lowest
  ball centre 4.5 cm (= the radius: on the floor).
- Feet (`sole_probe.py`): Standing/Fidget soles at 0, Walking -0.9..+0.8 cm, Attack -0.3..+0.2, Hit -1.1..+1.4.
  Installed floor audit: stand 0, walk -0.9..+0.8, living -1.1, corpse 0.0 units, **ok** for both descriptors.
- Jerk: Hit's spine steps 26 deg per frame at 0.06 s (the set's own hit); Running's right hand 23 deg at the loop.
- Texture quality (`export/xeen_jester_variants.glb`): body **74.8 %**, spread 1.14, fragments 0.0 %, stretch p90
  1.25; head **78.3 %**, spread 1.04, fragments 0.8 %, stretch p90 1.04.
- LODs: LOD1 `build_actor_lods.py`; LOD2/3 the playbook ladder (`lodrepair/`), **r25_12 accepted** (LOD2 outline
  1.6 % / colour 5.9, LOD3 2.3 % / 6.0).
- Winding: 0 inverted closed parts. `check_actor_heights.py`: both rows melee, nothing to check (no launch point).

## In game and bestiary

- XD-21 tour (`review/tour_xd21.yml`): two Mad Fools and a Polter-Fool juggling, walking in, kicking, dying
  (corpses become loot bags there): `review/ingame/cap_xd21_sheet.jpg`, `crop_xd21b_frozen.png`.
- X5 (Winterkill) tour (`review/tour_x5.yml`, party at -13800 9650): spawned beside the Spirit Bones there; the
  Polter-Fools read see-through outdoors: `review/ingame/cap_x5_sheet.jpg`, `crop_x5_live2.png`. The placed
  Polter-Fools were not in view (they belong to the quest's ghost waves).
- Bestiary recaptured (`capture_monsters.py --ids 11231,11260`); before/after sheet with the original sprite:
  **`review/before_after.jpg`** (`scripts/before_after.py review/before_capture <out>`; 11231 had no capture before,
  so its old body is shown by 11233, the same `mm6_pmn2` model).

## Replay

```sh
TOK=<lease>; P=level_generation/creatures/xeen_jester_claude
# one-off: examine_parts.py (HEIGHT=1.72, st_v1), export_clean.py -> requests/rig_v1.json, meshy_joints.py;
#          work/source_rest.json copied from the ninja (same set)
TOK=$TOK STAGE=rig $P/scripts/rebuild.sh
TOK=$TOK CLEAR_POST="Attack:L:forearm" STAGE=anim $P/scripts/rebuild.sh   # CLEAR_POST needs work/measure_ref.blend
TOK=$TOK $P/scripts/gates.sh
# textures (layout locked): PARTUV_T_BODY=1.1 PARTUV_T_HEAD=1.05 HEAD_SEAM_ROUNDS=0 uv_jester.py rig_v5 -> uv_v3
#   (copied to work/uv_v2.blend), dump_uv_sets.py, bake_ao_jester.py, compose_jester.py
TOK=$TOK $P/scripts/build_runtime.sh    # grade, ramps, gutter fill, sync, export (+ balls), LODs, skins, head merge
(cd $P/lodrepair && LOD_REPAIR_PYTHON=<lod_repair_claude/venv/bin/python> TOK=$TOK scripts/repair.py \
  --source ../export/xeen_jester_merged.glb xeen_jester_merged)
$P/scripts/finish.sh --install          # finish_blend.py, winding, install_model.py --world xeen
# scripts/redo_tail.sh replays clip_timing -> install in one go
```

## Open points

- No user artistic review yet. The check paints as stark black and white; image 10's is silver-grey and charcoal
  (the sprite's shading); `xjst_a`'s R ramp could be lifted toward grey if wanted.
- Blended layering is fixed per primitive: when a forearm crosses behind the body from the front (none of the
  juggling clips do), its layer is wrong, as with `mm9_ghost`'s limbs. The Polter-Fool casts no shadow.
- Three fingers and a thumb per hand (Smart Topology); not checked up close against the paint.
- The attack is a kick, not image 10's burst of light; a glow/flash at the impact would need an effect binding.
- The madmen family is still a `stand_in` family (PeasantM2) for A, C and D; only B has a record of its own model.
- The placed X5 Polter-Fools were not seen at their own spots (quest waves); seen by spawning on X5 and in XD-21.
