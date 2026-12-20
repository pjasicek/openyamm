# Lead review of stages 2b and 3 (m362, 2026-12-19)

I read looks_70px, looks_body, paint_details, head_pairs and the report at full size.

## Accepted

- **Head:**
  - the 2b eye, neck and hair fixes;
  - the painted faces: calm adult, upper lids over the iris, no stubble, no beard, no grey chin, one skin colour
    down to the hands;
  - the hair paint, with strands and a sheen in all nine ramps.
- **The scallop crest is gone from above** (`cb` Sweep).
- **Body paint:**
  - vest grain;
  - white bands kept white;
  - off-white linen with weave;
  - belt and brass;
  - boots with a light edge;
  - tier colour on the roll stripes and hem returns.
- **The nine looks match their native tiers.**
- **Paint record:** 20 credits spent, workspace released, UVs frozen.

## Before export: small paint fixes (no new Meshy job, no UV change)

1. **Roll stripes** (`aa` Roll): the tier colour forms large swirled patches on the white roll, a "6" shape.
   - In 01 the roll is white with 3 clean coloured bands running round it, following the roll's segments.
   - Redraw the roll part of the region mask and the paint as 3 bands of even width with soft edges.
   - Show the roll close-up again in aa, ac and cc.
2. **Skin colour:** the painted skin leans orange at 3× (`looks_70px`). Leave it until the game measurement
   decides: if the cheek saturation in the game is above 0.46, lower the skin saturation in the head and body
   paint together. Keep one colour across face, neck, chest and hands, and keep the high-frequency detail.

## 4. Runtime GLB and review: do it all, as in BRIEF stage 4

- Export, LODs (`lod_repair_claude` chain; head cut separately; far faces against LOD0 at 450 / 300 / 180 px),
  variants, floor audit, gait gate, reimport parity, viewer checked with `claude_shared/check_viewer.mjs` (all
  nine looks, all clips).
- Proposed binding: the installed one with `stride_length` 1.33 and `run_stride_length` 1.9433333 in all nine
  rows. Write it as a file in `review/`, not into `assets_dev`.
- **The game measurement decides brightness.** Run the candidate in the game without installing it: adapt
  `mm7_m352_astra/review/inputs/test_candidate.sh` into `<P>`, and use `review/inputs/luma.py` with the same boxes
  as `luma_before.txt`. Targets:
  - vest and hair within 10 % of the old model per look;
  - cheek luma 110-135 and saturation 0.40-0.46;
  - sleeve luma 150-175;
  - fine grain on the vest 4-6 %.

  Fix in the paint and measure again until they pass. Watch `ac` (black hair) and `bb` (near-black vest): they
  must not turn into voids.
- Show the game close, near and mid shots of all nine looks beside the before shots, plus a fight and the head
  turn.
- Write `review/STAGE4_REPORT.md`: GLB path, triangles per LOD, in-game table, then stop.
- Do not install. The lead installs.
