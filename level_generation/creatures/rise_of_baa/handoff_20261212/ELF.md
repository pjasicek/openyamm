# rob_corrupted_elf head fix (lane rob_fix_elfhead), stopped 2026-12-12

Project: `level_generation/creatures/rob_corrupted_elf_claude`, work in `work/headfix/`. Nothing installed;
`assets_dev`, `assets_source` and `assets_cooked` untouched. Lease released. Meshy: 30 of 40 credits spent (three head
retextures `retexture_hf_head_{a,b,c}_v1`, 10 each, downloaded in `meshy/`); no job pending.

Base: the installed export `work/heads/capped_a6.glb` (sha 6c7ed958...be025).

- **hf6 (rejected by the orchestrator):** a new head primitive with full Meshy paint and a new short slicked-back
  hair cap. Next to Maestro it read as a mannequin: short hair instead of the long centre-parted, braided hair, and a
  pale, flat, smooth face. Sheets: `review/headfix/hf6_head_{a,b,c}.png`, `hf6_far_lods.png`.
- **hf7 direction (orchestrator):** keep the installed head, hair and braids. Fix locally: ribbon strips, temple slit,
  stringy strands. Take hf6's eyes, mouth and nostrils onto the installed face, keeping the body's skin tone and
  shading. Match the ears to the cheek; no hard hairline. Face shape is out of scope.
- **hf7, half done:** `work/headfix/out/hf7.glb` (sha 030b02f4...2fe80), built by `bash work/headfix/hf_build.sh hf7`.
  - `scripts/hf_face_clone.py`: Poisson clone of hf6's features on a 3D texel graph, with the installed brows put back.
  - `scripts/hf_cap_fix.py`: skin flecks refilled, ears toned to the cheek, the loose strand removed at all LODs and
    shadows, the head paint at the temples turned to hair and the painted lock in front of the ears to skin.
  - `scripts/hf_far.py --atlas`: far-LOD repaint.
  - LOD0 is good on A, B and C: clean symmetric eyes, no rings, closed mouth, installed brows and tone.
  - Far LODs: `review/headfix/hf7_far_lods.png`; LOD1 eyes: `review/headfix/hf7_lod1_eyes.png`.
- **Wrong, not fixed:**
  1. **Tier A LOD1 face is broken** (brown smears, no eyes); B and C LOD1 are fine. Being traced: the atlas island
     nearest the LOD0 eye has no eyes on A, so A's LOD1 head may use texels the installed A paint keeps elsewhere.
     Compare capped_a6, hf7_f and viewer M154_A around uv (0.881, 0.053) (scratch script `atlas_eye2.py` was running).
  2. The A temple still looks torn, from the cap's jagged front-edge geometry.
  3. The eye area is smoother than the installed skin, and B keeps a soft grey band under the brows.
- **Not run on hf7:** gates and the Blender sheets (cancelled at the stop). Next: fix item 1, then
  `bash work/headfix/hf_gates.sh work/headfix/out/hf7.glb hf7`, `bash work/headfix/sheets_render.sh hf7`, then
  `python3 scripts/hf_sheet.py work/headfix/renders hf7 review/headfix`. Wait for the orchestrator before installing.
- **Gate drift from another lane:** grip_audit_gate's new `front_cover` rule (lane F1, 2026-12-12 11:32) fails the
  installed elf too (front 8.9 %); nothing in the hand changed.
