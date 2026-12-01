# Xeen Giant (Giant, Elder Giant, the People's Giant and Elder Giant), N5 of the model remake, 2026-12-01

Darkside of Xeen image 22 (`reference/mm4_5_world_of_xeen/unpacked/sprites/dark/022.mon`, `022.att`; copies in
`native/`): a huge, fat, bald brute with orange skin, black upswept eyebrows and ear tufts, red eyes, a grin of square
teeth, a big black beard over the upper chest, a pot belly, grey iron bands on the upper arms, brown leather hand wraps,
baggy magenta trousers torn below the knees, bare feet, and a bloody iron hook in each fist. Its attack drives the hooks
down at the party (`att` frames 1-2). Built by agent `xn-giant` for
[MODEL_REMAKE_PLAN.md](../../../devdocs/xeen/MODEL_REMAKE_PLAN.md) N5 with the
[humanoid playbook](../CLAUDE_HUMANOID_NPC_PLAYBOOK.md) default route, the sorceress's way (`../xeen_sorc_claude/`, whose
scripts were copied and adapted). It replaces MM8's cyclops for Giant B/C/E/F. Cyclops A/D stay on MM8's cyclops.
This is technical completion only: the user has not reviewed it yet. A polish pass the same day tightened the fists
(index curled round the hook, knuckle stretch 4.5x) and settled the left-forearm contact readings by ray parity (Gates).

## Deliverables

| Item | Value |
|---|---|
| Body | `assets_source/worlds/xeen/models/xeen_giant.glb` (= `export/xeen_giant.glb`), installed with `tools/install_model.py --world xeen` |
| Hooks | `xeen_giant_hook_r.glb`, `xeen_giant_hook_l.glb` (attachments on bones `HookR` / `HookL`, children of the hands), installed the same way |
| Binding | `integration/actors.yml`, merged into `assets_dev/worlds/xeen/models/actors.yml` with `../xeen_tiers_claude/bind.py` under `output/xeen_locks/bindings.lock`; `--headless-validate-actor-models`: 342 descriptors on 91 models, 0 refused. `source/monsters.yml` giants `model:` line updated; `build_world.py`: 0 changed, `--check` 0 differ |
| Triangles | LOD0 / 1 / 2 / 3: **11,121 / 5,412 / LOD playbook ladder r25_12** (body 10,423 + two hooks 384 each at LOD0); Smart Topology 15.0k, reduced to 10.4k after weighting (head and hands protected) |
| Skeleton | 52 `B_*` bones cloned from the humanoid set + forearm / upper-arm twist bones + `HookR` / `HookL` + sockets `Socket_RightPalm` / `Socket_LeftPalm` (3 cm off each palm) |
| Height / scale | 2.00 m to the scalp (working size); scale **152** -> **304 units** (the cyclops it replaces drew 306; the family's collision height is 300, D-47 Q26) |
| Textures | body 1K + head 1K sets from one 4K paint (colour, normal, ORM: R baked AO, G roughness, B 0), merged at runtime into 2080x1024 atlases (one draw); RGBA region masks on both sets; hooks 512x128 procedural |
| Meshy credits | **20** (budget 15-35): Smart Topology 5, auto-rig 5, retexture 10 (4K, body and head in one paint) |

## Tiers (`scripts/tier_ramps_giant.py`, `textures/giant_ramps.json`)

One shared set, four regions (`scripts/compose_giant.py`): R trousers (the magenta cloth, waist flaps, hems), G skin, B hair
(beard, eyebrows, ear tufts), A arm bands. Hand wraps, rope belt, eyes, teeth and nails keep their paint. Xeen has one
sprite for the family, so only B is native; the rest are design calls (mid colour, the paint's own shading).

| Skin | Row | Look |
|---|---|---|
| `giant_b` | Giant B (wild, 11081) | D22 as painted: orange skin, black hair, magenta trousers, iron bands; **two bloody hooks** |
| `giant_c` | Elder Giant C (wild, 11082) | older and darker: burnt-sienna skin, iron-grey beard, deep plum trousers, rusty bands; hooks |
| `giant_e` | the People's Giant E (11084) | friendly ally: the native skin and black beard, forest-green trousers, bright bronze bands; **no hooks** |
| `giant_f` | the People's Elder Giant F (11085) | older like C but a silver-white beard, teal trousers, gold bands; no hooks |

Decisions:
- **The People carry no hooks.** The bloody meat hooks are the wild giants' mark, and E/F throw rocks (D-221, `attack2 Rock`), which
  a hook in the throwing fist would contradict. Their melee is the same downward blow with the fist.
- **No necklace.** A necklace was not in D22 and would have needed geometry in every tier; the People are told apart by their
  green/teal trousers and bronze/gold bands, the elders by darker skin and a grey or white beard.
- **Clip names** are those the old bindings used (`Standing`, `Walking`, `Attack`, `Hit`, `Death`, `Dead`, `Fidget`), plus
  `Running` and `AttackRanged`. B/C map `attack_ranged` to `Attack` as before (they have no ranged attack); E/F map it to
  `AttackRanged` with `release: palm_right`. The MM8 `Jog` / `Sprint` gaits are gone: `run: Running` (the engine plays a run only
  above 2.4 x scale = 365 units/s; the rows move at 280, so in practice the giants walk).

## Clips (30 fps; `work/clip_timing.json`; G1 on Mixamo's brute character, `review/g1/`)

| Role | Source | Notes |
|---|---|---|
| Standing (5.3 s) | Mixamo Orc Idle | both arms carried (`author_carry.py`, `scripts/carry.json`): fists beside the belly, forearms forward, hooks standing up out of the fists as in D22; 30 % of the idle's own wrist motion kept |
| Walking (1.2 s) | Mixamo Orc Walk (heavy stomp) | carried arms; stride **1.84 m** per cycle (planted foot 0.92 m in 0.6 s; `stride.py` read this clip with the wrong sign, `scripts/travel_probe.py`) |
| Running (0.73 s) | Mixamo Standard Run | `run_fit.py`; stride **1.8 m** |
| Attack (2.27 s) | Mixamo Standing Melee Attack Downward (planted) | the right hook raised overhead and driven down across the body (D22's attack); the left arm carried; **impact 0.89 s** (right hand at 95 % of its 1.29 m downward travel) |
| AttackRanged (2.2 s) | Mixamo Throw (planted) | the People's overhand rock throw; **release 0.865 s** (right hand at 95 % of its forward travel) from `Socket_RightPalm` |
| Hit (0.5 s) | set Unarmed get-hit F1 | carried arms |
| Death (3.6 s) / Dead | Mixamo Standing React Death Backward | travel halved; `floor_fix.py --raise Death` on the export |
| Fidget (5.4 s) | Mixamo Mutant Roaring (planted) | a bowed roar; arms carried with 35 % of their own motion |

## Mesh and rig repairs (in the chain, replayable)

- **Left hand = the mirrored right hand** (`step1_clean.py`). The Smart Topology hands were not mirror images (median 1.65 cm,
  p90 3.4 cm apart; `diag_hand_sym.py`) and the left fingers were webbed deeper: the left finger split failed, and both repairs
  (mirrored chains, `mirror_fingers.py`, kept for the record) left torn left fingers. The head is turned about 15 degrees in the
  mesh, so the body could not simply be symmetrized: both forearms are cut across the leather wrap 7 cm above Meshy's wrist (a
  cylinder of the same size on both arms), the left hand is replaced by a copy of the right one, aligned on the cut ring and the
  forearm axis, and the rings are bridged (38 edges each).
- **Thumb found by position** (`fit_fingers.py`): in the A-pose the pinky leaves the palm before the thumb along the forearm, so
  the thumb is the small piece standing 3 cm in front of the others.
- **Wrist on the wrap** (`fit_giant_joints.py`): the wrap's perimeter is flat over 11 cm, so the wrist is the ring centre at
  Meshy's own wrist on both sides (the narrowest ring put the two wrists 9 cm apart).
- **Grips**: the right fist from the armed idle's sword grip, the left from the shield idle's (its exact mirror); finger pieces grow
  6.5 cm past the fitted tips (`FGROW`; the fingertips were outside the pieces and stretched 16.7x).
- **Hooks** (`make_hooks.py`, `hook_tex.py`): a round iron bar, radius 1.7 cm, 11 cm stub with a knob below the fist, 44 cm above
  it, then a J hook of 7.5 cm radius over 205 degrees curling outward, with blood on the hook running down the bar.
  `add_hooks.py` writes their frames in hand space (`work/hooks.json`), used by the export, G6 and the renders.

## Gates (final `work/rig_v5.blend` after the polish pass, `review/gates_polish.txt`; first build `review/gates_final.txt`)

- Wrist swing <= 56 degrees in every clip (`gate_wrist.py`).
- G5 hand stretch **4.47x / 4.55x** (R / L, every clip; was 5.0 / 5.1x): the grip solve now keeps every knuckle at 35-60 degrees
  (`KNUCKLE=35,60`; the ring knuckle web, hand 0.59 / ring 0.34 against a vertex fully on the ring's first phalanx, set the
  maximum) and the index takes a fixed fist curl of 70/90/60 degrees round the bar (`FIXED_CURL=1:70,90,60`: the solve had kept
  it straight 3 cm off the bar; now 0.06 cm R / 0.44 cm L from the bar's surface, not inside it). Close-ups:
  `review/hands_closeup.png` (first build), `review/grip_polish_axis.png` (cross-section along the bar, before and after).
- G6 contacts (`g6_contacts.py`, closed skin, hooks sampled along their centreline). Polish pass: every "behind the nearest face"
  sample is confirmed by **ray parity** (odd crossings of the closed skin in at least two of three directions, the ninja agent's
  test), also in `elbow_clear.py`; samples that fail it are reported as `*_normal_only`.

  | Reading (first build) | Ray parity | Result |
  |---|---|---|
  | Running L forearm 14.9 cm, frame 3.5 | not inside (0 confirmed samples in the clip) | **false reading**, nothing to fix |
  | Fidget L forearm 14.7 cm, frame 27 | not inside; but 2.7 cm confirmed at frame 9 (the roar's start) | cleared (`Fidget:L:forearm`, 4.2 cm wrist offset) -> 0.0 cm |
  | Death L forearm 14.9 cm, frames 54-58 | **inside** (14.9 cm confirmed at frame 54) | cleared (`Death:L:both`, wrist up to 46 cm out during the fall) -> **3.8 cm** at frame 56.5 (the arm under the falling torso, 2 frames) |

  The 14.9-15.0 cm normal-only readings that remain (Running 3.5, Fidget 26, Death 62-64) sit at the cap of the 15 cm search: the
  elbow beside the fat flank, where the nearest closed face points away. Other clips: Standing, Walking, Hit 0; Attack left forearm
  1.8 cm; AttackRanged right hand 2.5 cm (the throw's follow-through against the hip); Fidget right forearm 3.1 cm at frame 92;
  Death right forearm 0.2 cm. Hooks: 0 in every clip.
- Feet (`sole_probe.py`): Standing, Attack, AttackRanged, Fidget soles at 0; Walking -1.2..+1.3 cm. Installed floor audit
  (scale 152): stand 0, walk -0.1..+2.0, living -2.4, dead 0, **0 problems** (after `floor_fix.py --raise Death --raise Walking`).
- `check_actor_heights.py`: Giant E/F drawn top 304, launch from the palm socket, ok; B/C have no ranged attack.
- Texture quality (`texture_quality.py`, before the head merge): body atlas **78.2 %**, spread 1.13, stretch p90 1.22; head atlas
  **83.4 %**, spread 1.14, stretch p90 1.19. Fragments 18 % of the surface on both, nearly all hair cards (145 beard / brow / tuft
  pieces), 127 torn cloth flaps and the teeth: the documented card exception.
- LODs: LOD1 `build_actor_lods.py`; LOD2/3 the playbook ladder (`lodrepair/`), **r25_12 accepted** (LOD2 outline 2.3 % / colour
  7.8, LOD3 3.3 % / 7.5; the plain LOD3 scored 16.4 / 27.4); shadow LODs tucked. Winding: 0 inverted closed parts (body, hooks).
- Ceilings: where the giants stand in DD-24 the sectors are 640-2048 high; the model is 304 and the raised hook in the attack
  about 420.

## In game

- Polish pass (2026-12-01, reinstalled): XD-21 again, `review/ingame/xd21_polish_sheet.png`; bestiary recaptured; validation 342
  descriptors, 0 refused; floor audit 0 problems; far LODs re-run r25_12 (LOD2 2.4 % / 7.7, LOD3 3.3 % / 7.7).
- XD-21 (`build-xeen`, tour `review/ingame/tour_xd21.yml`): `review/ingame/xd21_sheet.png`: B, C, E, F side by side,
  their corpses, and two wild giants walking in and chopping at the party with the hooks.
- DD-24, the Giants' Hall (`review/ingame/tour_dd24.yml`): `review/ingame/dd24_sheet.png`: the People (green) standing among the cyclopes (Cyclops D) in the hall.
- Bestiary recaptured for 11081, 11082, 11084, 11085 (`tools/xeen_site/capture_monsters.py`); before/after sheet:
  **`review/before_after.jpg`** (D22, the old MM8-cyclops capture, the new capture). Old captures kept in `review/before/`.

## The ogre option (for the user)

`review/ogre_option.png`: the X32 Ogre sprite, the current ogre body (`xeen_ogr`, bestiary 11060), and this body at giant scale
(304) beside it at ogre scale (196) in a preview ogre skin (brown skin, black trousers; `scripts/ogre_preview.py`, not bound).
My read: the X32 ogre is a different design from D22 rather than a smaller giant: a huge round head with no beard, a black fur
vest over the whole torso and long thin limbs. This body in an ogre skin still has the beard and the bare belly, so it would read
as "small giant" more than as X32. Nothing was rebound.

## Replay

```sh
TOK=<lease>; P=level_generation/creatures/xeen_giant_claude
# one-off: examine_parts.py (HEIGHT=2.0, st_v1), meshy_joints.py, source_rest.py (Unarmed.glb),
#          grip_from_source.py (SIDE=R ArmedIdle:0; L = mirror, see grip_source_L.json), make_hooks.py, hook_tex.py
TOK=$TOK STAGE=rig $P/scripts/rebuild.sh
cp $P/work/rig_v5.blend $P/work/measure_ref.blend          # the previous build's final body (elbow_clear)
TOK=$TOK STAGE=anim $P/scripts/rebuild.sh                  # carry needs work/hooks.json from a previous build
TOK=$TOK $P/scripts/gates.sh
# textures (once, layout locked): uv_giant.py -> requests/retexture_v1.json; dump_uv_sets.py, bake_ao_giant.py,
#          compose_giant.py; cp work/uv_v1.blend work/rig_v6.blend (first time only; clips are synced into it)
TOK=$TOK $P/scripts/build_runtime.sh
LOD_REPAIR_PYTHON=../lod_repair_claude/venv/bin/python python3 lodrepair/scripts/repair.py --source $PWD/export/xeen_giant.glb xeen_giant
# -> lodrepair/export/xeen_giant.glb -> export/xeen_giant.glb; floor_fix.py --raise Death --raise Walking;
#    install_model.py (body and both hooks) --world xeen; flock output/xeen_locks/bindings.lock scripts/bind_locked.sh
```

## Open points

- Death keeps 3.8 cm of the left forearm inside the torso for about two frames of the fall (confirmed by ray parity).
- No review viewer page was built (the brief's checks did not ask for one); no LOD close-up review beyond the ladder's scores.
- Tier colours B/C/E/F are design calls from one sprite. The ogre option is the user's decision.
- `mirror_fingers.py` is kept only as the record of the abandoned left-finger repair (not in the chain).
