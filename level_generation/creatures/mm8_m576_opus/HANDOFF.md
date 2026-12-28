# mm8_m576_opus: hand-off (MM8 triton with trident, ids 133 to 135)

**Paused 28 December 2026 on the user's word, relayed by lead J. Nothing is modelled yet.** So far: reading, looking at the pictures, an empty project with copied helper scripts. No job is running. Nothing was written outside this folder.
Goal of this round: STOP A of `../opus_wave/LEADJ_NOTES.md` (body, head, crest, fins, gorget, shells, trident, rig, all clips, gates, pictures in `review/stopA/`; UVs not frozen, nothing painted). Paths below are relative to `level_generation/creatures/` unless they start with `scripts/`, `work/` or `review/`.

## Read and seen
- Read: `opus_wave/LEADJ_NOTES.md`, task `opus_wave/lead_messages/mm8_m576.md`, brief `astra_prompts/mm8/D12_mm8_m576.md`, `BRIEF.md`, `ASTRA_TIPS.md`, `waves/RULES.md`, `BATCH2` to `BATCH7_NOTES.md`, `CLAUDE_TOUCHUP.md`, `motion_trace/README.md`, `HEAD_BOB.md`, `REVIEW_PANEL.md`, `PAINT_OVER_TEXTURING.md`, `ANIM_LIBRARY.md`, `DONORS.md`, `lead_messages/ALL_dark_paint.md`, `LEADG_NOTES.md`; README and HANDOFF of `mm8_m612_opus` and `mm6_natm_opus`.
- Seen at full size: every sheet in `review/lead_native/`; of `review/lead_old/`: Attack from three sides, Walking from the side.
- Not yet: `review/lead_old/` Jog and the other Walking films; the masters (`mm8_m576_claude/references_hd`, `references_head`, `references_props`, and those of `mm8_m576_texpass_claude`); `ORCHESTRATOR.md`, `CLAUDE_ASTRA_BLENDER_ROUTE.md`, `TEXTURE_QUALITY_PASS.md`, the reduction briefs.

## Measured on the bitmaps (`review/lead_native/raw/m576sa<view>_a.png`, 256 x 256, sole in row 255)
- Scale: the installed model counts 189 body pixels = 1.697822 m, so 8.98 mm per pixel; scales 133.58 / 144.71 / 155.85 stay if the standing height from sole to crest tip stays 1.698 m. I find the crest tip in row 69 (187 rows), the bald crown at about row 81.
- Front (view 0), columns: neck 118-130 (row 102), trunk 112-138 (row 150), 108-139 (row 165), 106-143 (row 171), his right thigh 101-119 and left 130-147 (row 195), right calf 102-115 and left 135-148 (row 219), ankles 105-111 and 139-145 (row 243). Rows 69 to 170 also hold shaft, arms and shells: tell them apart by eye.
- Side (view 2): trunk 105-130 (row 155), hips 101-136 (row 173), thighs 112-144 as one (row 200), shins 105-116 and 131-141 (row 230), ankles 104-113 and 132-141 (row 239).
- Stance: ankles about 34 pixels (.31 m) apart sideways and 28 (.25 m) fore and aft, both knees bent, hips behind the feet. From the three views together the **right foot is in front, the left behind** (my reading, not checked on a posed model).
- Trident: about 186 pixels = 1.67 m, from the walk and stand sheets by hand (estimate). The task wants it taller than he is: 1.72 m was my plan.
- Side views are taken from HIS RIGHT: compare raw views 1, 2, 3 with azimuths -45, -90, -135 of `rast.view`, unflipped (as `mm8_m612_opus/README.md` says; fits what I saw here).

## What the sprite shows
- **Shells:** from the exact side (view 2) no plate is seen, only a black arch over the shoulder; from the front a trapezoid whose upper edge is nearly level and whose outer end stands off the arm. Plan: a solid curved plate with a front, a back and an underside, outer end flared, 4 or 5 spikes along the ridge.
- **Straps:** two crossed loops. Each runs from its shell over the breast, through the gem, to the ribs of the other side, round the back and up again. From the side the two together look like a ring round the ribs.
- **Gorget:** pale collar, narrow blade to the gem, a fine point below it. Two thin pale prongs a side run from it over the front of the shoulder beside the shell.
- **Ear fins** are large: about 17 cm tall, from above the brow to the jaw, 5 to 6 cm beyond the head from the front, reaching back in profile. **Thigh fin:** a long spine up and back at the top, one level in the middle, ragged ones below, on the outer back of the thigh.

## Contract facts
- Live rows (`assets_dev/worlds/mm8/models/actors.yml`): impact 1.305 for attack_melee and attack_ranged, strides 1.485 / 2.7566 / 3.754, `upper_body_root: B_Spine`, look nodes `B_Neck` and `B_Head`, 25 / 15 degrees, trident on node `Trident`.
- The regression case asks for one shared model, variants 1 to 3 bound, nodes `Trident`, `B_Neck`, `B_Head`, heights in the ratio 1.2 / 1.3 / 1.4 within 1 %, and clips Standing, Walking, **Running**, Attack, Hit, Death, Dead, Fidget. The task's clip list lacks `Running`: give it as a second name of Jog (`claude_shared/add_clip_alias.py`, as `mm6_natm` did). It checks no impact time and no duration.
- `mm8_m576.cook.yml` holds `max_size: {desktop: 4096, android: 2048}`: it kept the 2K body and 1K head in one padded 4096 x 2048 atlas.

## Scripts (`scripts/`, copied from `mm8_m612_opus/scripts/`, none run yet)
- `geo.py` (mesh tools, subdivision, tubes, nearest point and rays; compiles `bvh.c`), `rast.py` + `rast.c` (pictures without Blender), `limb.py`, `brush.py` (sculpting strokes `Clay`), `rt.py` (rig, limb solvers, donor retargeting, mirroring), `strip.py` (film strips), `donor.py` + `keysamp.py` (donor rigs to `work/donor_*.npz`), `glblib.py`, `glbpose.py`, `qem.py`, `reduce.py`.
- `dump_body.sh` + `dump_body.py`: MPFB body to `work/base.npz` in Blender. The `.sh` already has this project's path and `wave_heavy.sh j`. It needs `scripts/macro.json`, which does **not exist yet**.
- `rt.py` reads `work/rig.npz` and `work/donor_clips.json` (keys for donor clips, git-ignored); neither exists yet.
- Read but not copied, to be adapted: `body.py`, `skin.py`, `cage.py` (replacing the ears), `sculpt.py`, `parts.py`, `low.py`, `skel.py`, `rig_mesh.py`, `kit.py`, `stand.py`, `clips.py`, `export_clay.py`, `gates.sh` of `mm8_m612_opus`; `clip_attack.py` and `clipkit.py` of `mm6_natm_opus` (a thrust that keeps its shaft on one line, blow at .433 s).

## Plan (my choices, nothing built or tested)
- Body: MPFB man, slim; first guess for `macro.json`: gender 1, age .5, muscle .75, weight .25, proportions .7. Fit widths to the rows above, about 10 % tolerance.
- Skin relief: single leaf-shaped ridges (steep on one side, flat on the other, jittered in size, angle and curve) laid along a direction field, not noise and not a net. About 2 to 2.5 cm apart on trunk and back. Look at enlarged crops for the direction of each region first.
- Brow folds: a labyrinth pattern grown on the skin of brow and front skull, or hand-laid strokes. Human ears flattened into the skull, fins set there.
- Trident in the left hand, forward grip, shaft lying a little oblique in the palm so that the wrist stays under 45 degrees at the hit. Stand: hand near the hip, prongs ahead and slightly down.
- Lunge: right foot steps, left leg drives, left hand thrusts from behind the hip. Two versions to show: one hand, and right hand taking the shaft. Donors to try: `lomm/TITANGRAND` (HAttack2, RAttack1), the local set's two-handed spear clips, MM9 spear bearers, the installed clip.

## Exact next step
1. Look at the masters and the films listed under "Not yet".
2. Write `scripts/macro.json` with the first guess above, run `scripts/dump_body.sh` (waits for a place of lead J), check `work/logs/dump.log` for `BASE`.
3. Copy `body.py` and `tune.json` from `mm8_m612_opus/scripts/`, take the gog's targets and maps out, fit the body to the rows above, compare front and side with the raw sprite at equal height. Then ears, head, skin, parts, game mesh, rig, donors, clips, gates.
