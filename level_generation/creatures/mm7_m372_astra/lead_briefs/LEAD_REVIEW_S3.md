# Lead review of stage 3 (Claude, 2026-12-19)

**Accepted, keep:** the sleeves (green from every side, thin pale rim from behind, as in the sprite), the paint and its sharpness, the six
looks, the beads (round highlights; the octagons no longer read), the hair strands, the cord and stone, the raw paint kept in `work/meshy_raw/`.
Geometry, rig, clips and UVs stay frozen. **No new Meshy job.**

Do **part A**, then **part B** (stage 4). Stop before installing.

## A. Face, paint only (`s3/small_faces.png`, `s3/face_looks.png`)

Against master 06 at 60-80 px she reads older and heavier. Make these changes in the head paint only, as local corrections:

1. **Under the eyes:** the dark bags and the purple-brown hollows under both eyes. Lift them to the cheek's tone, leaving only a soft
   crease. In 06 the skin under the eye is as light as the cheek.
2. **Skin tone:** fairer and a little pinker, towards 06 (forehead, nose, chin). Now it is tan-orange. Keep the warm cheeks. Cheek luma in
   the game stays 120-140.
3. **Irises:** blue-grey as in 06, not green-grey. Keep the dark upper lash line.
4. **Brows:** a little lighter and thinner at the outer ends; now they are heavy and dark, which ages her.
5. Lips: keep them red, but drop the gloss highlight by a third.

Show `s3/small_faces.png` again (master, old game, new at 60 and 80 px) and the six 1 m portraits. Face energy stays ≥85 % of raw.

## B. Stage 4: the runtime GLB

As in `BRIEF.md` section 4 and the engine contract:

- `export/mm7_m372_astra.glb`: mesh node `M372`, the eight clips by their contract names and lengths, Hit 0.875 s, the six variants
  `m372_aa` … `m372_bc` (body and head sets, region mask, ramps), LOD0 ≤12,000 triangles, LOD1/2/3 about 4,500/1,900/1,000, planned
  from LOD0, with the face cut separately. Beads are geometry in LOD0 and LOD1 and paint further away. Shadow LODs.
- Far levels use area-averaged maps, with the mean per region within 3 % of LOD0. **Compare each level's face with LOD0** at 450, 300
  and 180 px: both eyes, brows and mouth readable and symmetrical, no smear on one side. Check the sleeve rims on LOD2/LOD3 (no torn
  spikes or holes) and the hem (closed ring).
- Floor audit, gait gate (`claude_shared/postprocess/gait_gate.py --candidate`), reimport parity, look nodes `[B_Neck, B_Head]` with the
  proposed `max_pitch_degrees: 20`.
- Viewer with all six looks and all clips, checked with `claude_shared/check_viewer.mjs`.
- Proposed binding for the nine MM7 rows and Xeen's Princess Sheewana in `review/binding_proposal.yml`, with strides from the gait gate.
  Keep `upper_body_root: B_Spine`.
- `review/s4/lods.png` (four levels at 450/300/180 px, front and three-quarter, faces beside LOD0) and `review/s4/nine_front.png`.
- `review/STAGE4_REPORT.md`.

I will test the export in the game (cooked into a private copy, not installed) and measure brightness. If
`review/inputs/luma_candidate.txt` exists before you bake the ramps, correct them by it towards the targets in `LEAD_REVIEW_S2B.md`.

Then stop.
