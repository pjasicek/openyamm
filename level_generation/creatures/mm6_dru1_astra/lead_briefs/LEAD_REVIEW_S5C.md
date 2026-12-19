# Round 5c replaces the order 5b (Claude, 2026-12-19): her face starts from the peasant woman's face

I stopped 5b after a minute, because the user has now seen the 5a face (`review/lead_s5/user_5a_face.png`) and said: **"this is not good, the new sorpigal female peasant was much better"**.
So stop repairing our own face. It has been through four rounds and stays a doll with a muzzle. Read `LEAD_REVIEW_S5B.md` for what is wrong; its **section 1 is replaced by this one**. Its accepted list, **section 2 (hair length, chest)**, "How to judge" and the delivery list stay valid, with `s5c` instead of `s5b` in all names.

## Face: transplant, then make it hers
1. **Take pfem's whole face as it is**: skin from the hairline to the throat, with eyes, lids, nose, lips, chin, jaw and the visible part of the ears; its loops, its smooth normals, its head paint and normal map. It is our own model: `assets_source/worlds/mm6/models/mm6_pfem.glb` (primitive `pfem_head`), `mm6_pfem_astra/textures/pfem_head_*`, scripts in
   `mm6_pfem_astra/scripts/`. Read only; write nothing in that folder.
   Place it in her hood by pupil line, chin and ear, at her head height and joint, pitch of the gaze as now. Our old face skin goes out entirely, with its paint.
2. **Look at it there before you change anything** (`review/s5c/transplant.png`: 06 / transplant / pfem, front, 40°, side, textured and clay, 600 px). Seen like this, inside her hair and hood, it must be as good as pfem. This is the floor: nothing that follows may look worse than this picture. If a later change does, take it back.
3. **Then make her the druidess, with small, smooth, large-scale changes only:** lower face 4-6 % longer, jaw 3-5 % narrower towards a small firm chin, cheekbones a little clearer, brows lower at the inner end and darker (stern, as in 06, not angry), eyes green-grey, no smile: the corners level instead of pfem's slight lift. Lips a muted rose. Skin hue and
   brightness matched to her body (tier A, B, C) with no step at the neck under the torc. No point-by-point work round the mouth or the eyes; their local shape stays pfem's.
   She may look like a relative of the peasant woman, not like the same woman: hair, hood, brows, eye colour and longer face must do that.
   The old ratio gates from 5a and 5b no longer count. The only numbers: nothing at the mouth, nostrils and lids stretched by more than 8 % against pfem, lip corners within 1 mm of the lip line's middle.
4. **Joins:** hairline, temple and cheek edge of her hair fitted to the new face (widow's peak and the covered crown as accepted), no skin flap, no gap, no pink bits beside the jaw. Neck welded to her body's neck with equal weights, positions and normals on both sides. Face, jaw and ears 100 % `B_Head`. Look gate 45°/20° as before.
5. **Textures:** one head set of 1K for face and hair together as now. Face texel density at least as high as pfem's; pack the face first and let the hidden part of the hair give way. Bake or copy pfem's face paint without a second resampling where you can; keep at least 85 % of its fine detail.
   **Meshy is allowed** (the user, 2026-12-19: "we can retexture with meshy its not an issue if it comes to that"). First the transplant with pfem's own paint, as the floor. If the changed face then needs its own paint, take up to two head draws (10 credits each, 20 of 60 used so far, claim and release as before) from 06-10 on the
   finished head. Use a draw only where it beats the transplanted paint side by side; say in the report which parts come from where and how many credits went.
6. LOD1-3: take pfem's own lower levels of the face if they fit, so that the mouth and eyes hold as they do on pfem. Compare at 5, 10 and 20 m with pfem beside her.

Ceiling 12,900 triangles at LOD0 (pfem's face may cost more than ours; take from hidden hair and lining).

## Before you stop
Put 06, 5a, 5c and pfem in one row, 600 px faces, front and 40°, in the sheet's light and in the game's soft light from above and in front. If the user would point at 5c as the odd one out next to pfem, go on. Say in the report what you changed from the pure transplant.
v4 stays in `export/`. No install, nothing outside this folder. Then stop for my review.
