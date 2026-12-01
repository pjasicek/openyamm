# Xeen Ninja (Ninja, Shadow Ninja, Ninja Master, Clan Survivor, Clan Master), 2026-12-01

MODEL_REMAKE_PLAN.md §2 N6, agent `xn-ninja` (brief: `../xeen_model_audit_20261130/REMAKE_BRIEF.md`). Clouds of Xeen
image 24 (`reference/mm4_5_world_of_xeen/unpacked/sprites/xeen/024.mon`, `024.att`; frames in `native/`): a masked
fighter in close-fitting royal blue, a hood with two pointed peaks over a black crown, a blue face mask, narrow yellow
eyes in a band of tanned skin, two silver throwing-star badges on the chest, a braided strap from the right shoulder to
the left hip, a black under-shirt panel, black sash and front flap, black shin wraps and split-toe boots, black
fingerless gloves, a sword hilt over the left shoulder; the attack frames throw a pair of stars with both hands, the
last one kicks. It replaces the hooded MM6 monk robe (`xeen_mnk1`) that showed no face.

Built with the [humanoid playbook](../CLAUDE_HUMANOID_NPC_PLAYBOOK.md) default route as the Xeen sorceress was
(`../xeen_sorc_claude/`, whose scripts are the base here): Codex HD masters -> Meshy Smart Topology -> source-frame rig
with gates -> library clips -> PartUV/sparrow atlas + one Meshy 4K paint giving a body set and a 1K head set -> region
tiers -> LOD ladder -> install -> bind. Sword grip from bar1's route (GripRef, `grip_solve.py`, `apply_grip.py`, the
blade built on a `Sword` bone and split into an attachment). Technical completion; no user artistic review yet.

## Deliverables

| Item | Value |
|---|---|
| Body | `assets_source/worlds/xeen/models/xeen_ninja.glb` (= `export/xeen_ninja.glb`: LOD ladder + `floor_fix.py --raise Death`), cooked into `assets_dev/worlds/xeen/models/` by `install_model.py` |
| Sword | `assets_source/worlds/xeen/models/xeen_ninja_sword.glb` (attachment on node `Sword`, 114 / 57 / 24 / 24 triangles) |
| Binding | `integration/actors.yml` (`scripts/make_integration.py`), merged with `../xeen_tiers_claude/bind.py` inside the bindings lock; `--headless-validate-actor-models`: 342 descriptors, 0 refused |
| Rows | Xeen Ninja A/B/C/D (11120/11121/11122/11124) and Xeen Clan Master (11123); `source/monsters.yml` family `ninjas`: `model` and the five `skin` fields; `build_world.py --check` 0 differ |
| Triangles | LOD0/1/2/3 **9,542 / 4,768 / 2,386 / 1,191** body (+ sword); Smart Topology 14,355 -> 9,542 after weighting (head and hands protected) |
| Skeleton | 52 `B_*` bones cloned from the humanoid set + forearm/upper-arm twist bones + `B_PanelFront` (front flap) / `B_PanelBack` (jacket tails) + `Sword` (child of `B_R_Hand`) + sockets `Socket_RightPalm`, `Socket_LeftPalm` (3 cm off each palm) |
| Height / scale | 1.78 m to the hood peaks (1.74 m to the crown); scale **100** units/m -> 178 units drawn (descriptor height 157; check_actor_heights: ok, socket) |
| Textures | body 1K + head 1K sets (colour, normal, ORM), merged at runtime into 2080x1024 atlases (`merge_head_material.py`); region masks on both sets (R blue suit, G black under-layers, B the split-toe boots, body only); sword 256x1024 own material (`sword_texture.py`) |
| Meshy credits | **20 of 45**: Smart Topology 5 (`smart_topology_v1`), auto-rig 5 (`rig_v1`), retexture 10 (`retexture_v1`, 4K on our UVs, body and head in one paint) |

## Skins (one shared set, two regions on body and head; `scripts/tier_ramps_ninja.py`)

X24 draws every ninja with one palette, so only A is native; the rest are design choices from the plan and the
prompt (`textures/ninja_ramps.json`). A's ramps are fitted to the paint (mean error 1.9 / 0.5 of 255).

| Skin | Rows | Suit (R) | Under-layers (G: under-shirt, sash, flap, shin wraps, gloves, hood crown) | Boots (B) |
|---|---|---|---|---|
| `xnin_a` | Ninja A | native royal blue | native black | native black |
| `xnin_b` | Shadow Ninja B | charcoal with a violet-slate cast (as the old `xmnk_a`) | near-black | near-black |
| `xnin_c` | Ninja Master C | black | blood red | near-black |
| `xnin_d` | Clan Survivor D (Shinobu's friendly clan, XD-22 cellar) | faded moss green | dark umber | dark umber |
| `xnin_m` | Clan Master (boss) | crimson (contrast 1.4) | black | near-black |

Polish pass (2026-12-01): the boots were in G, so the Ninja Master's read as bare red feet; region B (black cloth on
triangles centred below 14 cm, `compose_ninja.py`) keeps them near-black in every design tier. The Clan Master's
feet were already black (his G is black) and stay so.

Skin, the eyes, the silver-gold stars and the black lacquer scabbard keep their paint in every tier. The sword is one
look for all (black wrap over grey diamonds, dark iron square guard, steel blade with a brighter edge).

## Design calls

- **Weapon:** X24 has one sword (the hilt over the left shoulder) and throws stars, so one straight ninja-to (0.60 m
  blade, 0.85 m overall) in the right fist, and an empty black scabbard on the back (modelled in the masters).
- **Ranged:** the rows have `attack2 [Phys, curve, Arrow, 30]` and a missile, so `AttackRanged` is a star throw from the
  free LEFT hand (Mixamo "Throw" mirrored by a new `:mirror` option in `retarget_mixamo.py`), glow and release at
  `Socket_LeftPalm`, release 0.858 s. The engine's missile art is the row's own (not changed here).
- **Eyes:** the Smart Topology eye pieces sit behind the hood peaks, and the paint showed only the slit's skin; two
  narrow yellow eyes with dark pupils are painted into the head set's slit (`eye_slit_probe.py`, `paint_eyes.py`).
- **Clan Survivor (D)** keeps its `look: A` in monsters.yml but has its own skin (green), as the prompt asked; the Clan
  Master has its own skin (crimson) instead of the Ninja Master's.

## Clips (30 fps keys; `work/clip_timing.json`)

G1 on our body with a sword stand-in (`review/g1_front.png`, `g1_side.png`; candidates: Mixamo Sword And Shield Slash
and (2), Stable Sword Inward / Outward Slash, the set's Sword-Attack-R1, Throw, Ninja Idle (2)/(3)).

| Role | Source | Notes |
|---|---|---|
| Standing (3.0 s) | Mixamo Standard Idle | the blade turned 55 deg from forward toward down, a little out and forward, so it rests along the leg (`standing_carry.py`, polish pass; wrist swing 54 deg) |
| Walking (1.0 s) | Mixamo Walk | stride 1.72 m (`stride.py`) |
| Running (0.73 s) | Mixamo Standard Run | `run_fit.py` (92 % pelvis, bob, 13 deg lean), stride 2.06 m |
| Attack (1.5 s) | Mixamo Sword And Shield Slash (2), planted | sword raised over the right shoulder, one diagonal cut down across the body; **impact 0.596 s** (the sword hand at 95 % of its 0.70 m forward travel) |
| AttackRanged (2.2 s) | Mixamo Throw, planted, **mirrored** | left-hand star throw; **release 0.858 s** from `Socket_LeftPalm` |
| Hit (0.5 s) | set Unarmed get-hit F1 | |
| Death (3.6 s) / Dead | Mixamo Standing React Death Backward | travel halved; `floor_fix.py --raise Death` (dipped 6.4 units at 18 keys) |
| Fidget (4.0 s) | Mixamo Ninja Idle (2), planted | sword sweeps |

## Gates (final `work/rig_v5.blend`, `logs/gates_v7.log` after the polish pass)

- G3: Meshy axial joints, clavicles, shoulders, hips, knees; wrists at the glove cuff's centre (`fit_ninja_joints.py`);
  ankles at the narrowest boot ring. Fingers by connectivity (`fit_fingers.py`: the right hand is its own piece; the
  thumb is the outermost digit when the first split cuts a knuckle flap). Frame error 0; X-rays `review/g3_hand_*`.
- Wrist swing <= 56 deg in every clip (Standing's right hand 54 deg with the lowered sword). Forearm twist: Attack's right hand rolls -136..+36 deg over the cut (the Mixamo
  slash rolls 115 deg), shared by the twist bones; continuous, no flips.
- G5 hand stretch max **1.94x** (right fist, every clip), left <= 1.53x (limit ~4.5x). Grip: `R_HANDLE` 1.2 cm, skin
  clearance 1.2-1.9 cm per finger, handle 2.5 cm off the palm.
- G6 contacts on the closed skin (with a ray-parity confirmation added to `g6_contacts.py` and `elbow_clear.py`:
  the overlapping jacket/trouser shells and the flap/tail cuts left inward faces that faked 15 cm depths): **<= 0.4 cm**
  in every clip, the blade included, except Fidget's blade tip 1.6 cm into the jacket for a moment at 1.9 s (`elbow_clear.py`
  and `spear_clear.py` on Standing, Running, Attack, AttackRanged, Fidget; a last `CLEAR_POST` pass on Attack's blend
  back to Standing). Cloth: hands brush the jacket tails 1.0 cm in Walking.
- Cloth panels (`panel_poke.py`): every living clip <= 0.5 cm (Running back 0.4, Walking and Hit 0). Before the polish
  pass Running was 5.1 cm, Hit 4.3, Walking 1.9: the hip sides came through the tails' upper corners, which were
  weighted to the pelvis. Now the tails' top band copies the skin under it (`weights_fix.py`, garment 7; copied into
  the UV master by `sync_weights.py`), and `tails_clear.py` swings `B_PanelBack` back where a thigh still shows
  (Running: 14 deg at most, 2 frames). Death 19.9 cm is the ray test on a lying body (meaningless there); Death's
  panel swing is capped at 30 deg so no flap stands up from the corpse.
- Feet (`sole_probe.py`): Standing/Attack/AttackRanged/Fidget soles at 0; Walking -0.9..+1.0 cm. Installed floor
  audit: stand 0, walk -0.9..+1.0, living -1.1, corpse -0.02 units, **ok** for all five descriptors.
- Jerk: Attack's right hand steps 51 deg per 1/30 s at the cut (0.56 s); nothing else stands out.
- Texture quality (`texture_quality.py` on `export/xeen_ninja_split.glb`): body atlas **69.1 %**, spread **1.10**,
  fragments **0.1 %**, stretch p90 **1.19**; head atlas **69.3 %**, spread 1.16, fragments 0.0 %, stretch p90 1.17.
  (The first layout, PartUV threshold 1.25, packed the long limb charts to 45 %; 1.1 gave 69 %.)
- LODs: LOD1 `build_actor_lods.py`; LOD2/3 the playbook ladder (`lodrepair/`), **r25_12 accepted** (polish build: LOD2 outline 2.3 %
  / colour 7.0, LOD3 3.6 % / 7.6); `verify_far_only.py` OK.
- Winding: 0 inverted closed parts (body and sword).

## In game and bestiary

- XD-21 tours (`review/tour_xd21.yml` hostile, `review/tour_xd21b.yml` friendly + one hostile): all five skins side by
  side, idle, dying, the slash and the left-hand throw with its missile: `review/ingame_xd21/` (sheet
  `sheet_v2.png`). Corpses become loot bags in XD-21, so Dead is seen in the renders, not in game.
- Bestiary recaptured (`tools/xeen_site/capture_monsters.py --ids 11120,11121,11122,11123,11124`); before/after sheet
  with the original sprite: **`review/before_after.jpg`**.
- Polish pass: `review/tour_xd21_polish.yml`, `review/ingame_xd21_polish/` (all five skins; the Ninja Master with
  black boots and red wraps; the sword resting down in Standing); bestiary recaptured again and the sheet rebuilt.
- Renders (before the polish pass): `review/shots_sheet_v2.png` (body, attack, throw, hands), `review/head_eyes_v3.png` (eyes).

## Replay

```sh
TOK=<lease>; P=level_generation/creatures/xeen_ninja_claude
# one-off: examine_parts.py (HEIGHT=1.78, st_v1), export_clean.py -> requests/rig_v1.json, meshy_joints.py,
#          grip_from_source.py <Armed.glb> ArmedIdle:0; work/source_rest.json copied from the sorceress (same set)
TOK=$TOK STAGE=rig $P/scripts/rebuild.sh
TOK=$TOK CLEAR="Running:R:both:loop AttackRanged:L:forearm AttackRanged:R:both Fidget:R:both" \
  CLEAR_POST="Attack:L:forearm Fidget:R:both" FIDGET_END=4.0 CAST_WIN=18,36 ATK_WIN=12,34 STAGE=anim $P/scripts/rebuild.sh
#   (CLEAR needs work/measure_ref.blend = a previous rig_v5 copy)
TOK=$TOK $P/scripts/gates.sh
# textures (once, layout locked): PARTUV_T_BODY=1.1 uv_ninja.py rig_v5 -> work/uv_v2.blend + texturing/ninja_upload_v2.glb;
#   dump_uv_sets.py, bake_ao_ninja.py, compose_ninja.py, eye_slit_probe.py, paint_eyes.py, sword_texture.py
TOK=$TOK $P/scripts/build_runtime.sh     # grade, ramps, gutter fill, weights + clips synced, export (+ sword), LODs, skins, split, head merge
#   (standing_carry.py reads work/grip_pose.json: on a first replay run the anim stage twice)
LOD_REPAIR_PYTHON=<lod_repair_claude/venv/bin/python> lodrepair/scripts/repair.py --source ../export/xeen_ninja.glb xeen_ninja
# -> lodrepair/export/xeen_ninja.glb -> export/xeen_ninja.glb; floor_fix.py --raise Death; check_winding.py;
#    tools/install_model.py export/xeen_ninja.glb and export/xeen_ninja_sword.glb --world xeen; make_integration.py; bind.py
```

## Open points

- The tails are still rigid plates (no cloth bend); the front flap is unchanged.
- Fidget: the blade tip touches the jacket 1.6 cm for a moment (1.9 s).
- The eyes are painted, not emissive. The yellow is muted a little by the grade.
- `xeen_mnk1.glb` is no longer bound by any Xeen row (left installed; the orchestrator can retire it).
- No user artistic review yet.
