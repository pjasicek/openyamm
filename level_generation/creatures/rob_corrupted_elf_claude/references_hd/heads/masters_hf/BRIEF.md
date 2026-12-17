# Codex brief: Corrupted Elf head paint-over masters (head-fix lane, 2026-12-12)

Scope: image generation only. Write ONLY into
`level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads/masters_hf/<tier>/` (and its `raw/`).
No builds, no Meshy, no other files.

## Why
The installed head's paint was projected from masters whose eyes, nose and mouth sat off our mesh: the eyes ended up
above the mesh's lid slits (dark rings under the eyes), the eyes uneven, the nostrils and mouth dark. This time you
paint **over renders of our own mesh**, so every feature lands exactly where the mesh has it. Meshy then textures the
mesh from your four views (front, left, back, right), so the views must agree like one object turned.

## Inputs per tier
- `work/headfix/base_views/<tier>/00_three_quarter.png, 01_front.png, 02_back.png, 03_left.png (he faces IMAGE LEFT),
  04_right.png (he faces IMAGE RIGHT)`: orthographic renders of the exact mesh, 1024 x 1024, transparent background,
  flat colour codes with soft shading:
  - skin colour = face, ears, neck;
  - golden = hair (tier A: the hair volume and the scalp; tier C: the scalp under the hood);
  - dark red = tier B's scalp: the inside of the crimson hood, a close cloth cap (wool, deep crimson, darker in folds).
- Maestro's sprite sheet for the tier (`rise_of_baa/native/xm1049|xm1050|xm1051/standing_views.png`): the identity
  authority (palette index 0 is background).
- The face reference `references_hd/heads/masters/a/head/01_front.png` (an earlier accepted master): the same elf's face
  (light warm skin, light brows, grey-blue eyes, straight nose, calm closed mouth), but NOT its eye position.

## Rules (every view)
1. **Paint only. Same canvas, scale and position: every outline pixel stays, alpha stays exactly as the input.** Do not
   move, resize, reshape or add anything: no new hair strands outside the golden area, no hood, no collar, no
   background.
2. **Features exactly on the mesh's shapes.** The eyes are painted INSIDE the lid slits you can see in the render (the
   thin dark crease between the upper and lower lid bulges, both sides): the visible eyeball (iris and some white)
   fills the slit, the upper lid line sits on the slit's upper edge, the lower lid line on its lower edge. Both eyes
   the same size, the same height and the same openness (symmetric). The eyebrows on the brow ridge above them. The
   nose painted on the nose shape with small, soft nostrils (not black holes). The mouth on the lip shapes, **closed**
   (lips together, a soft thin line between them, no dark open slit). The ears' inner folds on the ear shapes.
3. **No dark rings, bags or creases under the eyes**, no heavy eye makeup, no stubble, no scars, no dirt. Young,
   lean, smooth elven face with soft natural shading only (soft cheekbones, jaw and temple shading), no hard shadows,
   no baked strong light: even, soft, neutral front light.
4. Realistic painted 3D-render style like Maestro's sprites (a 1990s pre-rendered CG elf), not cartoon, not anime.
5. Hair (tier A, golden area): long, straight, pale golden-blond hair combed straight back from a high forehead,
   lying close to the skull, flowing back and down behind the ears and down the back to the hem of the golden area.
   Fine strand texture following the flow (back and down), slightly lighter on top, slightly darker underneath and at
   the ends. A soft natural hairline (no hard line), no visible parting line, no braids, no clasps, no ribbons. The
   ears (skin areas sticking out at the sides) are pointed elf ears, skin coloured, with soft inner-ear shading.
6. Tier B: the dark red area is the hood's crimson wool lining cap (fine cloth weave, soft folds, a slightly darker
   edge along the face). Tier C: the golden scalp area is the same blond hair combed back (it is mostly hidden by a
   green hood later). The face, neck and ears exactly as rule 2-4, the same elf as tier A.
7. All five views of a tier agree like one object turned: the same eyes, brows, skin tone, hair colour and flow.

## Order and output
Make `00_three_quarter.png` first, then `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` matching it. At
most one corrective regeneration per view. Keep raw returns as `raw/run1_<view>_<n>.png`; the selected outputs as
`<tier>/<view>.png`. Do not threshold, key or rebuild alpha (Claude conforms alpha to the base afterwards). Write
`<tier>/generation_runs.json` and a contact sheet `<tier>/selected_views_review.png`, then stop.
