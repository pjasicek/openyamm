# Lead review of stages 1b and 2 (m362, 2026-12-19)

I read every picture at full size beside the masters and the sprite: head_master_side, head_pairs, close, details,
clay_01, lineup, look, fidget_auditions, grip and the strips for Walking, Hit, Death and Fidget.

## Accepted, keep as it is

- **Body and outfit:** shirt, vest and its white bands, rolls (they now match the padded, striped rolls of 01),
  sleeves, cuffs, belt and studs, rapier and hanger, breeches, boots and hands. Do not touch them again.
- **Face proportions:** the measured table, the square jaw, the level mouth and the cheekbones. He is now the adult
  of the masters at 1.0 and 1.5 m.
- **Rig:** 110 joints, the hair chains and the helpers.
- **Clips:** all seven, with their donors (peasantm1 Standing/Walking, nobleman Running and Hit, highwayman
  Death2, held Dead, **guard Fidget** with the fitted hilt grip). The guard take was the right choice: it gives
  the sprite's look to his left and the hand on the hilt. The strength table and the contact gates pass.
- **Binding change:** `stride_length` 1.33 and `run_stride_length` 1.9433333 for all nine rows, as measured.
  Put them in the stage 4 proposed binding.

## 2b. Head fixes before the UVs (keep weights, then stage 3)

Change only head and hair vertices. Keep the triangle count at or below 12,000 and the topology outside the head
as it is, so weights, clips and contact results stay valid. Afterwards, run the look check and the half-frame
contacts again for the head and hair only, and report the numbers.

1. **Eyes are still staring**, as you said. On the master, the upper lid covers the top quarter of the iris and
   no white shows above or below it. The iris fills about 45 % of the lid opening's width. Ours is small, and
   white shows all round it.
   - Make the iris larger (or the opening narrower at the same width).
   - Lower the upper lid over the iris.
   - Let the lower lid touch the bottom of the iris.
   - Keep the aperture measure within 4 %.
2. **Blotchy skin shading:** cheeks, temples, jaw and neck show faceted patches in head_pairs 06/07/08 and in
   look.png. The paint must not have to hide this.
   - Make face and neck one smooth-shaded surface: no flat faces, no stray sharp edges, no split normals except at
     lips, lids and ear rims.
   - Show `review/head_shading.png`: a matcap and one hard side light, front, 3/4 and profile, at 1.0 m.
3. **Hair from 35° above** (close.png) reads as a scallop shell: every ridge runs to one point at the centre of
   the forehead.
   - Lift the front centre softly, without a point.
   - Sweep 2-3 broad locks per side back and a little outward, as in 07.
   - Make the ridges on the top at most 4 mm deep, and have none meet at one point.
4. **Hair hem:** the nape and the sides still end in one smooth rolled edge (09, 10). This was asked in S1 (A7)
   and is not there yet.
   - Give the nape 6-8 tapered, staggered tips over the collar, with 30-40 mm spread in length, in two layers.
   - In profile, locks cover the top third of the ear and fall to just under the jaw line behind it, as in 10.
   - Keep the hair one closed shell.
   - Keep the hair-alone profile IoU at 0.90 or more.
5. **Neck:** measure the neck width against the jaw width on 06 and match it within 5 %. If the master's neck is
   slimmer than ours, slim the neck under the jaw. Leave the collar alone.

Show new `head_master_side.png`, `head_pairs.png` and `close.png` (with the 35° rows) and `head_shading.png`.
**Then go straight on to stage 3. Do not stop between them**, unless a fix needs the body or the rig to change.

## 3. UVs and textures (as in the brief, with these points)

- Do everything in BRIEF stage 3 and its traps: the claim with budget 60, `tools/run_creature_meshy.sh`, meshy-7,
  4K, original UVs, at most 60 credits, release at the end, and stop on HTTP 402.
- No beard, stubble or grey patch on any part of the face or chin. Make the skin one colour from forehead to hands.
- The eyes must not read as staring in the paint either: dark upper lash line, no bright white ring.
- The hair paint follows the new locks and tips, with strands and a sheen on the swept front.
- Render every look at 70 px head height beside the master (`review/looks_70px.png`). Render all nine looks at
  full body beside the native tiers (`review/inputs/native_tiers.png`) in `review/looks_body.png`.
- Write `review/STAGE3_REPORT.md` (credits spent, task ids, texture_quality numbers), then stop. No export, no
  install.
