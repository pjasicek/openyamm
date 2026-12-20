# Lead review of stage 4 (Claude, 2026-12-19)

The candidate ran in the game from a private, hard-linked copy: six looks, LOD2, LOD3, a fight with a fall, and head turns
(`review/ingame/cand1_*`, `review/ingame/faces_cand1.png`, `review/ingame/fight_cand1.png`). **Accepted:** the face (eyes, brows and mouth
read at 60 px; the master's mood), the six looks, the far levels, sleeves, clips, death, head turns, the binding proposal.

**One fix: the skin is too dark in the game's light.** Cheek luma is 102-112 in `review/inputs/luma_candidate.txt`; the target is 120-140.
Gown, skirt, veil and hair are within ±12 % of `luma_before.txt` and stay as they are.

- Lift the skin by about 18 % in luma: the face, ears, neck, neckline and hands, in the head and body base colours, in **every LOD's**
  maps. Keep the hue (fair and a little pink), keep the warm cheeks, and keep the shading inside the face (eye sockets, nose side, under
  the lip): scale it, do not flatten it. Leave the lips, irises, brows and hair alone.
- Face energy stays ≥85 % of raw. LOD means stay within 3 % of LOD0.
- Re-export `export/mm7_m372_astra.glb` (same contract) and refresh `s3/small_faces.png`, `s3/face_looks.png`, `s4/lods.png` and the viewer
  (check_viewer.mjs). Write `review/STAGE4B_REPORT.md` with the skin factor and the predicted cheek luma. Then stop.
