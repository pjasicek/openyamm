# Lead review 5: the head turn (Claude, 2026-12-18)

The colours of stage 4b are accepted and installed. The user found a fault in the game: when the man turns his head to look at the party,
his jaw folds into the neck. It is in the weights. See `review/look/before_mm6_pman_v2.png` (turns left to right, top to bottom:
0,0; 60,0; -60,0; 35,0; -35,0; 60,-20; -60,-20; 60,20; -60,20; 0,30; 0,-30; 45,-30 as yaw,pitch): eyes and forehead turn, but mouth, chin,
lower cheeks and jaw lag behind and the face shears. `before_mm6_pfem.png` shows the woman with the same turns: her face turns as one piece.
Stage 2b reported this as "the lower cheek stretches" and the lead let it pass. That was wrong.

**Cause:** `scripts/bind.py` fades `Neck` to `Head` across the face (`reach`, `front`, `jaw`, `locks`, `ear`).

## Do

1. **Rigid head.** Every vertex of the skull, face, lips, eyes, ears, jaw (both angles and the whole lower edge), chin and all hair down to the
   nape line gets 100 % `B_Head`.
2. **Twist in the neck.** Blend `B_Head` to `B_Neck` to `B_Spine2` between the underside of the jaw and the collar, smoothly around the whole
   ring; throat and nape may start at different heights. The skin in the V and under the collar stays with the chest. If the visible neck is
   too short for a smooth twist, continue the blend below the collar where nobody sees it, with no skin through the cloth.
3. The same in LOD1, LOD2, LOD3 and all shadow levels.
4. Nothing else changes: positions, UVs, normals, textures, joints, clips and all other weights stay byte-identical. If a small position edit under
   the jaw is needed for a clean fold, name it and prove that the rest pose does not change visibly.

## Gates

- **Rigidity:** over all twelve turns above plus (+-60, +-35), every vertex of the head set keeps its place in the `B_Head` frame within
  0.1 mm. Report how many vertices the set has per LOD and show the set as a coloured picture from front, side and below.
- **Neck:** edge length ratio against the rest pose between 0.6 and 1.6, no flipped faces, no intersection with collar or jaw.
- The earlier 1,016 engine poses, the clips' parity for everything outside head and neck, floor, gait with `--candidate`, viewer check.
- **Pictures, looked at by you at full size:** `claude_shared/look_check.py` (the lead's script, use it as it is; default turns) on the exported GLB
  into `review/look/after_pman.png`, the same sheet for clip `Fidget`, and one close-up per side of jaw angle and throat at 60 degrees.
  Compare them with the woman's sheet. If the neck shows a crease or a candy-wrapper twist at 60 degrees, improve the blend before you stop.

Export to `export/mm6_pman_astra.glb`, append part D to `review/STAGE4_REPORT.md`. No install, no Meshy, nothing outside this folder. Stop.
