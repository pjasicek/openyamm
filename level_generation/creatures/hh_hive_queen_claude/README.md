# hh_hive_queen_claude: the Hive Queen (D14 finale boss) and her Queen's Egg Sacs

Lane V-C1, sub-agent `V-C1-queen` (Hesper map 2; `level_generation/projects/hesper_hive/lanes/V-C1.md`, rules in
`lanes/K7b_brief.md`). Plan: `level_generation/projects/hesper_hive/maps/d14/PLAN.md` (room 53 The Brood Throne,
"The finale: the Hive Queen, step by step"), painting `concept/map2/art/d14_a_brood_throne.webp`. Identity
`hesper:hh_hive_queen`, Meshy workspace budget 450, lease token in `work/LEASE.txt` and `creature_3d_progress.json`.
Scratch: `output/hesper_hive/V-C1/queen/`.

## Models

| Model | Descriptor (row exists, lane V-W) | Route |
| --- | --- | --- |
| `hh_hive_queen.glb` | `HH Hive Queen` (10239, queen block, L160) | Codex masters -> Meshy Smart Topology (body: torso, head, horns, two arms, egg sac, throne root mass) + one scythe-limb Smart Topology instanced 8x -> own rig (static throne, spine/neck/head/jaw, arms, 8 limb chains, sac pulse, dead-sac shell) -> procedural clips |
| `hh_queen_eggsac_actor.glb` | `HH Egg Cluster B` (10101, eggs tier B, L110) | the egg-cluster prop pipeline of `hh_brood_claude/eggs` copied into `sac/`: intact sac + burst husk (two Smart Topology models, two 4K paints) on two bones, scale swap at death |

## State

2026-11-25: both models built, painted, LODded, installed into `output/hesper_hive/root` (the Queen through
`tools/kc_apply.py`, H-77) and bound (`binding.yml`, merged by build.py, stand-ins of `hh_standins_map2` dropped
for both descriptors). Gates below. Meshy: 60 credits.

## Steps

1. **HD masters** (Codex, `references_hd/{queen,limb,sac,sac_burst}/`, briefs `CODEX_BRIEF.md`, runs in
   `generation_runs.json`): the Queen's body WITHOUT the scythe limbs (eight empty chitin sockets on the back; the
   limbs are one separate master instanced 8x), the limb, the intact sac and the burst husk. Inputs: crops of
   `d14_a_brood_throne.webp` (`source/queen_crop.png`, `eggsac_crop.png`) and `s01_creatures.png`.
2. **Smart Topology** (meshy-t2): `queen_st_v1` 15,713 tris (17 pieces: body, root mass, teeth), `limb_st_v1` 3,235,
   `hh_queen_eggsac_st_v1`, `hh_queen_eggsac_burst_st_v1` (sac requests use the alpha-thresholded master).
3. **Limb** (`scripts/limb_prep.py`): specks dropped, reduced to 849 tris, local frame (root ball at 0, +X to the tip,
   blade curls -Z), groups Seg1-3 (knuckle 0.46, blade collar 0.73), uv_atlas: atlas 65.7 %, spread 1.21,
   fragments 0.2 %, stretch 1.24 (`work/limb_layout_quality.json`).
4. **Rig** (`scripts/queen_build.py`, numbers from `scripts/measure.py`): body reduced 15.7k -> 13.0k, 15 m to the
   horn tips, origin under the sac centre, the roots behind compressed x0.75. Bones: Root, Throne (static), Sac,
   SacDead, Spine1-2, Neck, Head, Jaw, Socket_Mouth, UpperArm/ForeArm/Hand L/R, eight limbs L<R|L><1-4>_1..3 on the
   upper back (lengths 6.3-7.2 m). Weights by ownership (sac sphere fit r 3.45 m, arm capsules, torso by height,
   jaw box, horns on Head, root mass on Throne); limbs by segment. LOD0 19,792 tris (body 13,000 + 8 x 849).
   Materials: QueenBody, QueenHead (its own set), QueenLimb (shared), SacDead (death shell, at export).
5. **UVs** (`scripts/queen_uv.py`): body packed in v 0..0.75 and head in v 0.75..1 of one square, so one 4K paint
   covers both; compose cuts the body set (2048 x 1536) and the head set (2048 x 512). Gate (`scripts/gate_split.py`):
   body atlas 69.0 %, spread 1.21, fragments 0.3 %; head 68.4 %, spread 1.18, fragments 1.7 % (stretch read on the
   square; the sets' own aspect removes the v scaling). `scripts/uv_transfer.py` carries the painted layout onto a
   rebuilt rig (same topology).
6. **Paint** (meshy-7 4K on our UVs): `queen_paint_v1` (body + head, masters 01/03/02/04), `limb_paint_v1`;
   `scripts/compose.py body|limb`: grade, normal/ORM half size, RGB region mask (flesh / chitin: darker and bluer
   than the flesh / bone), emission mask (the sac: its geometry x the paint's hot ember; the eyes), boss ramps.
7. **Clips** (`scripts/queen_clips.py`, 30 fps, world-axis rotations conjugated into each bone's rest frame; floor
   rule on blade tips and knuckles): Standing 4.0 (breath, two-beat sac pulse, limb sway), Fidget 3.0, Attack 1.8
   (lower limbs rear and hack forward-down, impact 0.85), Spit 1.5 (release 0.80 from Socket_Mouth), Cast 1.8 (impact
   1.00), Hit 0.7, Scream 2.6, ShieldRaise 2.4, Enrage 3.0, Death 3.2 (convulse, sag onto the sac, limbs fall, the
   dark shell grows over the sac 0.8-1.9 s), Dead 1.0. Arm motion is kept small (ARM_K 0.3): the hands stay on the sac.
8. **Egg sac** (`sac/`, the egg-cluster prop pipeline of hh_brood_claude/eggs): intact 3,600 tris atlas 78.1 %,
   spread 1.12, fragments 0 %, stretch 1.2, winding 0; Meshy painted the cells orange, so `sac/scripts/maps.py`
   recolours the glowing cells to bile yellow-green (`cell_tint`) with a green emission on them (H-61; pale spikes
   kept out by saturation); husk 3,199 tris, atlas 67.2 %.

9. **Export / runtime** (`scripts/finish.sh` = export.py + runtime.sh; `slot.sh 16`): dark SacDead shell (1,977
   tris, 1.2 % outside the sac) on its own bone; LOD triangles 21,769 / 10,883 / 3,896 / 1,274 (LOD0 = 19,792 +
   the shell, shown only in death); far LODs lod_repair `r25_12` accepted (LOD2 outline 4.4 % colour 12.4, LOD3 6.1 %
   / 10.6); `scripts/fix_winding.py` 0 parts, `check_winding.py` 0 inverted. Emission: the sac (ember [1, .32, .06] x2.2,
   pulse .3 / 2.0 s, the Standing heartbeat), the eyes. Install: `kc_apply.py build|install hh_hive_queen.glb`
   (SKINS block "V-C1 (map 2)": flesh = the paint's ramp, chitin CHITIN, bone BONE).
10. **Gates** (LOD0, `texture_quality.py`): QueenBody atlas 69.0 %, spread 1.23, fragments 0.3 %, stretch 1.15;
   QueenHead 68.4 % / 1.18 / 1.7 % / 1.24; QueenLimb 65.7 % / 1.27 / 0.2 % / 1.24. Floor audit (`floor_audit.audit`
   on `binding.yml`): Queen standing/living/corpse 0.0, egg sac -0.4 (tolerance 2.8), no problems. Stretch gate
   (`scripts/stretch_gate.py`, edges over 2x or under 0.4x their rest length, of 30k): Standing/Fidget 0, Hit 2,
   Attack 10, ShieldRaise 15, Spit 20, Cast 26, Enrage 32, Death/Dead 42 (armpits, the waist under the elbows),
   Scream 46 (the jaw corners at full gape; `scripts/stretch_where.py`). Viewer `review/viewer/` +
   `review/viewer_sac/`: `run_creature_review.py check` 11 clips, 0 console errors; shots `review/viewer_sheet.jpg`.
11. **Egg sac actor** (`sac/scripts/actor.sh`: build_egg_actor.py -> LOD1/shadows per state -> hide collapsed ->
   egg_lods.py far LODs per visible state): Standing 2.6 (pulse), Walking, Fidget 1.2, Hatch 2.4 (membrane splits at
   0.70 s, regrows 1.4-2.4 s), Hit 0.5, Death 0.6 (burst: husk in at 0.27-0.33 s), Dead. Far LODs: intact c40_25
   accepted; the husk misses LOD2's outline gate narrowly (c45_30: 6.2 % against 6 %, colour 18.5 passes; ratios
   from 0.5 fail to build) and keeps that step (`egg_lods.py` warns). Winding 0. Installed with
   `install_model.py --world hesper --root output/hesper_hive/root`.

12. **In game** (`scripts/ingame.py`: a probe tour reads `evt.FloorHeight` through a Lua error, then `model spawn`
   of both installed GLBs with a Drudge for scale, clips scrubbed and paused): Kreegfall under the red sky
   `review/ingame/out4/sheet.jpg` (close-up `standing_crop.jpg`): the Queen reads at the painting's scale and shape
   (horn crescent, eight scythes, glowing sac in the root throne), the death shell darkens the sac, the egg sac glows
   bile green and bursts into the husk. D04's Brood Nest `review/ingame/in3/sheet.jpg` (the native Brood Mother stands
   in front; the 15 m Queen meets the nest's ceiling). The sac's glow was toned to [1, .33, .06] x1.0 after
   `out2` (x2.2 read pale yellow). No model load warnings.

## Requests (for V-W)

1. **Rows** exist (10239 `HH Hive Queen`, 10101 `HH Egg Cluster B`); size proposals in `proposal_monsters.yml`
   (Queen height 900 -> 1500, radius 300 -> 350; sac 270/160 -> 280/120).
2. **hive_queen.lua** (exists, V-W): the `scream` perform uses `seconds = 1.6`; the clip is 2.6 s (head thrown back,
   jaw wide, limbs spread and quivering): `seconds = 2.6`. Proposed additions: at 0.7 after `restoreShield()`
   `self:perform{clip = "shield_raise", seconds = 2.4, fallback = "fidget"}` (the head bows, the sac swells, the
   limbs fold forward round her like a cage); at 0.35
   `self:perform{clip = "enrage", seconds = 3.0, fallback = "fidget"}` (torso wrenches, lower limbs hack at her roots,
   the sac pulses fast). Script clip names in `binding.yml`: `scream`, `shield_raise`, `enrage`.
3. **egg_sac.lua** (exists): `hatch` is 2.4 s (swell and shudder, the membrane splits at 0.70 s, a new sac swells
   back 1.4-2.4 s): `seconds = 2.4`. Death 0.6 s: the sac swells and bursts into the husk at 0.27-0.33 s (the
   `onDeath` acid effect lines up with it).
4. **Sockets and lights** (model metres at scale 100, origin under the sac's centre, face toward the party):
   `Socket_Mouth` at (0.08, 1.23 ahead, 11.95 up) m: the acid spit and the Cast glow. The plan's belly light belongs at
   the sac's centre: 444 units up, 0 ahead (radius 345); 350 ahead puts it on the sac's front face. Each egg sac's
   light: about 150 units up (the sac's middle at scale 80).
5. **Placement (V-D2)**: the throne's roots reach 5.4 m ahead of the origin (flat on the floor), 6.5 m to each side and
   5 m behind; the scythe limbs 8 m to each side at 6-14 m up. With the origin at (2330, 4448) facing west, her back
   roots reach x 2830: the plan's root-mass rect (x to 2752) clips 0.8 m of root ends into the wall (fine).
6. **Skins**: one boss skin `hh_hive_queen`. An `enraged` skin is not possible: the engine has no runtime skin swap
   (the skin is the binding's); phase 3 reads through the Enrage clip, haste and the sac's fast pulse instead.
7. **Death / finale**: Death 3.2 s at `death_rate` 1.25 (2.56 s): convulse 0-0.9 s, sag onto the sac 0.7-2.6 s,
   the limbs droop and fall, the sac's glow goes out 0.8-1.9 s (dark shell). The cinematic's shot (1) "the Queen
   convulsing on her throne" is the first second of Death; Dead holds the slumped pose.

## Resume

- Rig/clip rebuild without touching the painted layout: `scripts/bl.sh chain.py queen_build.py
  meshy/queen_st_v1/model_urls_glb.glb 13000 ::: uv_transfer.py work/queen_rig.blend work/queen_uv.blend
  work/queen_rig_uv.blend ::: queen_clips.py work/queen_rig_uv.blend work/queen_anim.blend work/queen_preview.glb`,
  then `python3 scripts/stretch_gate.py work/queen_preview.glb`. Never re-run `queen_uv.py` or `limb_prep.py`.
- Maps: `scripts/compose.py body queen_paint_v1`, `scripts/compose.py limb limb_paint_v1`.
- Runtime: `tools/slot.sh 16 scripts/finish.sh`, copy `lod_repair_claude/work/vc1_hh_hive_queen/hh_hive_queen/<chosen>.glb`
  through `scripts/fix_winding.py` to `export/hh_hive_queen.glb`, then `kc_apply.py build hh_hive_queen.glb` and
  `kc_apply.py install hh_hive_queen.glb` (never a plain install: H-77).
- Sac: `sac/scripts/run_prop.sh <prop>` (prep, gate, paint, finish), `sac/scripts/maps.py hh_queen_eggsac`
  (cell tint), `sac/scripts/finish.sh hh_queen_eggsac --from export`, `tools/slot.sh 16 sac/scripts/actor.sh`.
- Viewer: `scripts/viewer.py queen|sac`; in game: `scripts/ingame.py <run> outside|inside [distance] [queen|sac|both]`.

## V-W answers (2026-11-25)

- Sizes merged: the Queen 1500/350, the Queen's Egg Sac 280/120 (`world/source/monsters.yml`).
- `hive_queen.lua`: scream 2.6 s with its effect at the mouth (height fraction 0.8, 123 ahead), `shield_raise` 2.4 s at
  70 %, `enrage` 3.0 s at 35 % (haste kept); `egg_sac.lua` hatch 2.4 s. `tests/vw_bosses.yml` asserts both phase
  calls (`hh_hook_queen_phase` 2, then 3) and passes.
- Lights: the belly light (444 up at the sac's centre) and the sacs' lights are D14's map lights (lane V-D2).
