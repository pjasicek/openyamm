# Brief for L1: Executioner head master set, painted on L2's head renders (rob_executioner_claude, Rise of Baa)

Lane L2 asks, 2026-12-11 (coordinator's head round for the Archdevil Executioner: "a proper Executioner head master
set painted on your head renders with the pointed ears already in (outline kept), after Maestro's xm1024 head").
Scope: image generation only. Write ONLY into `level_generation/creatures/rob_executioner_claude/references_hd/head/`.
No builds, no Meshy. L2 runs three reviewers on the set, then the Meshy head retexture (multiview, our UVs kept).

## Inputs
1. `input_renders/01_front.png`, `00_three_quarter.png`, `03_left.png`, `02_back.png`, `04_right.png`: L2's head
   mesh (the one Meshy will paint) with the new pointed ears, textured with the current provisional paint,
   orthographic, 1024x1024, one scale for all five, true alpha. **These are the outline and the layout**: horns, ears,
   hair cap, face and jaw stay exactly where they are. `input_renders/sheet.png` is a contact sheet.
2. Maestro's Executioner head, identity only (native frames, never sent to Meshy):
   `level_generation/creatures/rise_of_baa/native/xm1024/stand/xm1024sa0.png` (front), `xm1024sa1.png` (3/4),
   `xm1024sa2.png` (profile). The head is about x 40-200, y 35-135 of the 256x392 frame; enlarge with nearest
   neighbour. L2's crop beside our current head: `../../review/maestro_head.png`.
3. The accepted body masters `../01_front.png`, `../00_three_quarter.png` for the skin red and the horn colour.

## What changes against the renders (the coordinator's three head notes)
1. **Eyes**: burning orange, not pale yellow-white dots. Maestro's eye cores are about RGB (254, 172, 54) and the
   flames about (245, 139, 21). Flames lick up from both eyes over the brows onto the forehead, toward the hairline,
   as in xm1024sa0 (two tongues of fire per eye, brightest at the eye, fading orange-red upward). L2 puts these
   texels in the emission map, so keep the fire inside a clear shape (no glow haze over the skin around it).
2. **Ears**: long pointed devil ears; the geometry is already pointed (the renders show it). Paint them as skin: the
   same crimson as the face, a darker inner ear, no earring, no white or gold ring anywhere on the ear.
3. **Hair and beard**: Maestro has a short black crest and a fuller goatee running into a beard. Paint the hair cap
   as short black hair with a raised crest along the top centre, front to back (a paint-level change inside the
   cap's outline, not a new silhouette); a full black goatee from the lower lip and chin, joining a short trimmed
   beard along the jaw line up to below the ears. Keep the moustache thin or absent, as Maestro.

Unchanged: glossy crimson skin as the body masters; the scowl; the ivory ridged horns with dark tips, exactly as in
the renders (shape and colour); the bust cut (the back view's empty neck opening stays transparent).

## Deliverables: 1024x1024 RGBA, the same framing as the inputs
`01_front.png`, `00_three_quarter.png` (turned 45 deg toward image right, his left), `03_left.png` (his left side,
facing image left), `02_back.png`, `04_right.png` (his right side, facing image right). Paint over each input
render (use it as the edit base): the silhouette must stay within a few pixels of the input's alpha; you may take
each input render's alpha as the final alpha. Alpha 0 outside the figure and RGB 0 under it, 255 inside; no
semi-transparent haze. The five views must agree (crest, beard length, flame shapes mirrored left/right). No text,
no floor, even neutral light, no cast shadows.

Generate `01_front.png` first and use it as an input for the others. At most one corrective regeneration per view.
Raw returns in `raw/`; write `generation_runs.json` and a contact sheet `selected_views_review.png`; report to L2
(agent of lane L2) when the set is in place.
