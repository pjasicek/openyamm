# Lead review of stage 2b (m342), 2026-12-19

**Accepted:** the head-turn weights and the limits **45° yaw / 20° pitch**, the Hit with the lean back, the Jog, all eight clips, the body UV set (81.5 %) and the region mask (dress, hair,
brows). **Body geometry, rig, clips and body UVs are frozen.**

Do this round in two parts and write `review/STAGE2C_REPORT.md`; stop **before the head retexture is submitted**.

## A. Body retexture now (Meshy allowed for the body only)

Claim with `tools/creature_workspace.py claim --project <P> --identity mm7:m342_astra --owner astra --state creature_3d_progress.json --budget 60`, submit the prepared **body**
request (meshy-7, 4K, original UVs, PBR; 01, 03, 02, 04) through `tools/run_creature_meshy.sh`, download and archive the raw result in `textures/raw/` with its hashes. Stop on HTTP 402
and report it. Do not process the paint yet beyond a first unlit look at it (`review/s2c/body_raw.png`, all five views); keep the claim open.

## B. Hair fixes, then the head UVs again (no head submit)

1. **The crown is a bald dome** (`s2b/head_clay.png`, every 35° view): from above she has a smooth cap, while the sides and back have waves. Give the crown broad strands flowing from
   the centre parting back and down into the seven back waves: 10-14 strands, grooves 3-6 mm deep between them, soft, no sharp ridge. Gate: from 35° above at 1.0 m and 1.5 m it reads
   as hair with a parting, not as a cap; dihedral 35° at most as before.
2. **Ragged hairline** (`s2b/head_clay.png`, the dark face patch and its jagged border): the edge of the hair on the forehead and temples zigzags. Make it a smooth curve: a small notch at
   the centre parting, rounded temple corners, the hair over the ears falling behind the lobes. Gate: no step or notch over 3 mm along the hairline outside the parting; the front view
   outline of the face skin is a smooth curve.
3. **Crevice above her left brow** (`look.png`, frames 1-6, 9-11: a dark slit in the front roll). Fill it; no groove deeper than 6 mm in the front roll. Gate: the twelve look views and
   `s2b/head_clay.png` again, at full size.
4. Keep the head weights (re-run `look_check.py` and the hair gate after the change), re-unwrap **only** the head set (hair, face, hoops), keep the body layout byte for byte, re-run
   `texture_quality.py` on the head set, rebuild the head request and the neutral head GLB, verify hashes.
