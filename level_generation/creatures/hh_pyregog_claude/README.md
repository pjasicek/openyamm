# Pyre-Gog (`hh_pyregog`) and the High Pyre: Hesper hive slice 1, lane C1

New creature from the Hesper concept (`source/concept_crop.png`, design authority; decision H-7 in
`level_generation/projects/hesper_hive/DECISIONS.md`): a squat, hunched fire-caster about 1.75 m to the horn tips,
dark red flesh with ember cracks, purple-black chitin (pauldrons, forearm guards, shin plates, loin flap), bone horns,
claws and teeth, a fanged maw with a tendril beard, a burning orb in the right hand. Tiers `HH Pyre-Gog A/B/C`; boss
`HH High Pyre` = the same GLB x1.25 with its own ramp and a horn crown attachment.

Route: [humanoid playbook](../CLAUDE_HUMANOID_NPC_PLAYBOOK.md) (source-frame rig with gates), gob2 as the closest
template (big head, short neck, pauldrons, skirt strips), natm scripts copied into `scripts/` and adapted.
Hesper lane C1 produced this family under its 750-credit project allocation.

## Production on 2026-11-24

The source-frame humanoid rig was fitted to the 1.75 m Meshy body and its projecting jaw. The two hands have a
thumb and three fitted claws. Separate beard tendrils, horns and teeth follow the skull, the forearm guards and
pauldrons move with the arms, and the waist plates follow the pelvis. `scripts/animate_family.py` builds the
weights. `scripts/retarget_body_motion.py` rebuilds the local Mixamo takes, adds the prop sockets and transfers
the corrected actions onto the frozen 9,496-triangle textured mesh. The sloping upper spine and horizontal neck
keep their fitted rest directions. The torso and skull pitch are bounded during live combat, preserving a
forward gaze on an already hunched body. Death falls freely and the final corpse lies on the reduced mesh floor.

The original fitted Mutant Swiping take reaches its maximum left-hand extension at 1.333 s. The right-hand orb disappears on the release frame, 0.800 s on Throw and 1.867 s on Cast. The four ranks share these cues. [Installed timing check](../../../output/hesper_hive/review/motion-selection/attack-timing.log)

The 4K original-UV paint uses 73.5% of the 2K body atlas. Ordinary/head density spreads are 1.13×/1.14×,
fragments 2.0%, and p90 stretch 1.21. The four variants share the dark red hide, chitin, bone and face anatomy.
Authored fissures follow the chest, beard and forearms in 3D. The eyes and brow are part of the same emission
channel, which exceeds one quarter on 2.39% of the UV islands. `work/motion_metrics.json` measures every frame.
Walk/run strides are 1.8618 m and 1.5344 m. The hand release is at 0.800 s in Throw and 1.867 s in Cast. The orb
vanishes at release and reforms over the recovery.

The three tiers use scale 100 and the High Pyre uses 125. The black iron crown with its brow ember attaches at
`Socket_Crown`; the scrolling tier-coloured fire orb attaches at `Socket_Orb`. Both assets have four levels
and passed winding. The body Smart Topology, auto-rig and original-UV 4K paint cost 20 Meshy credits in total.

## Final production checks

The four-claw chains carry the complete digits and webs. The rear apron hangs from the pelvis between the thighs. Its lower tip clears the floor during the swipe. Every animation frame was measured on the final skinned mesh. Maximum hand-edge stretch is 3.97×, arm stretch at the 99th percentile is 1.96×, wrist swing is 59.0° and forearm twist is 0.0°. The 30 fps attachment audit found zero detached parts over 761 poses. The separate 48 fps joint-motion report is `output/hesper_hive/C1/pyregog_final_jerk.txt`.

The source for these measurements is `work/body_uv.blend`. The fitting steps and retained rig are in the [Hesper C1 build instructions](../../projects/hesper_hive/lanes/C1.md). All four installed actor bindings plant their idle, walk and corpse correctly in native units. The four body levels have 9,496, 4,748, 2,370, 1,187 triangles. The first shared far-LOD candidate passed all silhouette and colour comparisons with transferred emission and zero inverted closed parts. The installed source SHA-256 begins `df92f4ddd1dc`. Its desktop model begins `53b15d5fb3f7`.

The local viewer exercised 10 clips across four skins, and `review/playback/` holds 20 recordings at 1× and 0.5×. See `review/shots/` for the face, attack, three regular tiers, boss equipment front and back and the corpse. The [native photographs](../../../output/hesper_hive/C1/native/) show the tiers on outdoor and indoor maps, the bosses in combat and their two Hesper encounter rooms. The mounted Hesper package validates 35 actor descriptors on 12 models.

## First production session, 2026-11-23

| Step | State |
|---|---|
| HD masters | gated 2026-11-23; hashes in `creature_3d_progress.json` `references_hd`. `03_left.png` rescaled x1.169 to the right view's height (Codex returned it 14 % smaller); original `03_left_codex_unscaled.png` |
| Smart Topology | `smart_topology_v1` (5 cr, task 01a20a0d-3b57-7057-ad0a-6fad98f4f235): downloaded to `meshy/smart_topology_v1/`; 58 loose parts, 15.6k tris, normalised to 1.75 m, faces -Y (`work/st_v1_parts.blend` + `.json`, renders `review/st_v1_*`, clay sheets in `output/hesper_hive/C1/pyregog/sheet_*.png`). Looks right: hands three claws + thumb, three toes, pauldrons, loin flaps, beard, horns |
| Scripts | natm's `scripts/` copied (superset of gob2's). Adapted so far: `examine_parts.py` (1.75 m), `step1_clean.py` (join only, `piece` + `orig_co`). New: `part_shots.py` (clay close-ups), `clip_probe.py` (G1 hand-speed numbers), `g1_preview.py` (Mixamo clips on the Warrok brute, 8-frame strips to `review/g1/`), `orb_texture.py` (done: `textures/orb_core_{a,b,c}.png`, `orb_shell_{a,b,c}.png`) |
| Step1 / auto-rig / G1 strips | **not run** (paused 2026-11-23 while queued for a slot; nothing half-written) |

## Paused 2026-11-23: handoff

Nothing is in flight (no Meshy, Codex or Blender job). Meshy spent: 5 credits (Smart Topology, logged in
`level_generation/projects/hesper_hive/SPENDING.md`, row "C1 hh_pyregog Smart Topology"). Next, in order:

1. `step1_clean.py -- work/st_v1_parts.blend work/step1.blend`, then `export_clean.py -- work/step1.blend
   export/gog_clean_v1.glb` (Blender in a slot, `tools/slot.sh 16`). Run them as separate slot jobs, not chained.
2. Meshy auto-rig: write `requests/rig_v1.json` = `{"model_url": "@file:export/gog_clean_v1.glb", "height_meters":
   1.75}`, submit with `--kind` rig, 5 credits; log it in SPENDING.md.
3. G1: `g1_preview.py -- review/g1 <fbx...>` on the clip plan below; look at the strips and choose.
4. Rig route as gob2/natm: `meshy_joints.py`, `arm_rings.py`, `compose_joints.py`, `build_rig.py`, `fit_fingers.py`
   (set NPIECES for thumb + 3 fingers; there is no pinky), `finger_joints.py`, then `rebuild.sh` with our clip lists.
5. Orb attachment, crown, textures, tiers, LODs, install, binding (sections below).

## Clip plan (G1 candidates, numbers from `clip_probe.py`; not yet checked on our body)

Retargeted from Mixamo by `retarget_mixamo.py`. The Warrok-hunched Mutant set fits this body.

| Role | Candidate | Numbers |
|---|---|---|
| standing | Mutant Breathing Idle (or Mutant Idle) | in place |
| walking | Mutant Walking | 1.89 m per 1.43 s cycle |
| run | Mutant Run | 0.87 s, in place |
| attack_ranged (main) | Standing 1H Magic Attack 01 | right hand 12.2 m/s forward at head height, t 0.80 s: overhand throw from the orb hand |
| alternatives | Standing 1H Magic Attack 02 (right, 0.50 s, chest), Fireball (two-hand push, 1.87 s of 3.37), Throw (pitch, follows through downward) | |
| cast (spells) | the same throw, or Fireball for the two-hand Meteor Shower | |
| attack_melee | Mutant Swiping (left claw 27.6 m/s at 1.27 s, 2.67 s long) or Mutant Punch (1.1 s) | |
| hit | Hit Reaction (4) (0.43 s) or the set's Unarmed get-hit | |
| dying | Mutant Dying (travels 0.89 m: halve it) | |
| fidget | Mutant Roaring (5.4 s) or Mutant Flexing Muscles | |

## Orb plan

- Separate static GLB `hh_pyregog_orb.glb` on a non-deforming `Socket_Orb` bone in the right palm (the concept has
  the orb in the creature's right hand). Core sphere about 0.09 m radius, unlit, emissive with `orb_core_*`, slow
  `openyamm_uv_scroll` and `openyamm_flicker`; an additive blended shell about 0.12 m with `orb_shell_*` scrolling the
  other way. Variants named like the body's skins (A orange, B yellow, C and the High Pyre white-gold).
- Engine check done: attachments use their node's world matrix including scale, and a zero-determinant node is
  skipped (`modelMatrixVisible`), so scaling `Socket_Orb` down at the throw's release and regrowing it over about
  0.4 s reads as "orb thrown, orb reforms".
- Events: `attack_ranged: {impact: <release at peak right-hand speed>, glow: [orb]}` with `sockets: {orb: Socket_Orb}`.

## Binding facts gathered

- W's `world/source/monsters.yml`: family block 10040 (A Pyre-Gog L50, B Pyre-Magog L65, C Pyre Zealot L80,
  Fireball spells, Fire missile), boss 10049 The High Pyre. Borrowed family AGog (speed about 200-220).
- Scale: humans bind about 99 units per metre (bar1 98.9), so about 100 for A/B/C (H-7: tiers differ only by ramps
  and ember colour) and 125 for the High Pyre.
- Lane W's item text calls the Pyre Crown "black iron with an ember at its brow"; the crown attachment should be
  black obsidian/iron horns with ember seams and an ember at the brow.

## Parts of the Smart Topology return (`work/st_v1_parts.json`)

P00 body skin with hands, feet, shin and forearm plates fused (9.4k tris); P05/P06, P11/P12, P13/P14 pauldron
layers; P07/P09 horns; P08/P10 head crest and back plate; P03/P04 forearm guards; P01/P02 loin flaps (back/front),
P21 back hem; P22/P23 hip plates; P15-P20, P25, P28-P30 beard tendrils; P33-P57 teeth; P24, P26, P27, P31, P32,
P37, P38, P47 guard spikes.

## Meshy spending

| Job | Credits |
|---|---|
| smart_topology_v1 (lead) | 5 |

## Tier colours since 2026-11-25 (lane KC, DECISIONS H-77)

The ramps and glow colours of the skins the Hesper game binds are set after export by
`level_generation/projects/hesper_hive/tools/kc_apply.py` (SKINS), which also renormalises the shared HSD body mask
and gives the Pit Lord armour its pl_a/pl_b/pl_c variants. After re-exporting a model listed there, run
`kc_apply.py build <model>` and `kc_apply.py install <model>` instead of installing the export directly, or the
installed tiers fall back to the old red ramps.
