# Codex brief: HD masters for the Hesper Kreegan Overseer (hellworld look)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_overseer_claude/references_hd/`.
Do not edit any other file, do not run builds, do not call Meshy.

These masters drive a Meshy RETEXTURE of an EXISTING 3D model whose shape is final. The images must therefore show
exactly the model's shape, pose and parts (inputs 1-5) painted in the new material look (input 6).

## Inputs (attached, in this order)
1. `references_hd/guides/mesh_front.png` - render of the existing 3D model, front. SHAPE AUTHORITY.
2. `references_hd/guides/mesh_left.png` - the creature's LEFT side (its left arm and wing are nearest the camera; the
   creature faces image-left in this view). SHAPE AUTHORITY.
3. `references_hd/guides/mesh_back.png` - back. SHAPE AUTHORITY.
4. `references_hd/guides/mesh_right.png` - the creature's RIGHT side (faces image-right). SHAPE AUTHORITY.
5. `references_hd/guides/mesh_tq.png` - front three-quarter (camera to the creature's front-right). SHAPE AUTHORITY.
6. `level_generation/projects/hesper_hive/concept/art/raw/s01_creatures.png` - STYLE AND PALETTE AUTHORITY: the
   material treatment of the new Kreegan (dark purple-black chitin plates tessellated in small triangles, red veined
   flesh, bone-coloured horns and claws, thin ember-orange glowing cracks). Copy its materials, not its creatures.
The renders' colours (violet skin, ivory plates, gold belt, grey sash, black wings) are the OLD look and are replaced.

## Deliverables (transparent background, 1024 x 1536 portrait, unresized returns)
| File | View | Matches input |
|---|---|---|
| `00_three_quarter.png` | front three-quarter (generate FIRST) | 5 |
| `01_front.png` | front | 1 |
| `02_back.png` | back | 3 |
| `03_left.png` | creature's left side (creature faces image-left) | 2 |
| `04_right.png` | creature's right side (creature faces image-right) | 4 |
Generate 01-04 with the selected 00 as an additional input so all five are the SAME creature. Allow at most one
corrective regeneration per view. Also write `generation_runs.json` (id, prompt, inputs with sha256, output path,
selected flag, reason, superseded runs) and a `selected_views_review.png` contact sheet of the five selected views.

## Prompt content (adapt per view)
TASK CONTEXT - GAME ASSET TEXTURE REFERENCE: repaint the EXACT 3D model shown in the render (same silhouette, same
pose, same proportions, same parts in the same places) in a new hellish material look, as a reference for texturing
that model. Not a new design. ONE complete creature, full body head-to-talons plus the complete wingspan, centred,
generous margins, near-orthographic camera, transparent background, no floor, no shadow, no scenery, no text. Even
soft neutral studio light (no dramatic or coloured lighting, no lava glow on the body, no rim light) that still shows
form. Semi-realistic hand-painted game materials with crisp fine detail, in the style of input 6.

The model (keep all of it): a tall gaunt winged demon (MM6 Devil Captain body). Small horned head with a wide grinning
mouth full of sharp teeth, pointed ears, two curved horns from the brow and a small crown spike. Large bat wings raised
in a high V from the upper back, finger struts with a hooked claw at each wing wrist. Three curved spikes on each
shoulder, a plate on each shoulder, forearm bracers with a row of short spikes on the outer edge, long arms with large
hands and long curved claws, a ribbed chest and belly, a belt with a front buckle, a long diagonal sash strap over one
shoulder to the opposite hip with a hanging end, plated shin guards, long thin legs, feet with long curved talons.

Materials and colours (the new look, all views):
- Skin of head, neck, arms, legs, hands and feet: dark red-maroon flesh (deep oxblood, never pink or violet) with
  darker veins and a fine stippled hide texture, a slight wet sheen.
- Ribbed chest and belly scutes: near-black chitin with a purple cast.
- Shoulder plates, forearm bracers, shin guards: near-black chitin with a dark purple cast, tessellated into small
  triangular plates like input 6, a few thin ember-orange glowing seams between plates (small, not everywhere).
- Horns, crown spike, shoulder spikes, bracer spikes, finger claws, toe talons, wing-wrist claws, teeth: weathered
  bone (warm off-white to tan, darker at the base), NOT polished ivory, NOT gold.
- Belt: dark chitin band with bone studs; the buckle is a round ember-orange glowing gem in a bone setting.
- Sash: dark oxblood leather strap with frayed hanging end, a few bone rings.
- Wings: membrane deep red-maroon flesh with dark branching veins (like input 6's wings, but darker); wing bones and
  struts near-black purple chitin.
- Eyes: glowing ember orange. Mouth interior dark red.
Do NOT: change the shape, pose or proportions; add or remove parts; add weapons (hands empty, open); add a tail; use
blue, cyan, gold, brass, ivory-white porcelain or bright violet; make the whole body glow; crop wings or talons.

## Per-image checks (re-run before selecting)
Matches its render's silhouette and pose; whole wingspan and talons in frame; three spikes per shoulder; bracer spike
rows; horns + crown spike; ember eyes; bone (not ivory/gold) horns and claws; maroon flesh (not violet/pink);
purple-black chitin plates with triangle tessellation and a few ember seams; sash and belt present; hands empty;
left/right views agree with front/back (the sash runs over the same shoulder in every view); transparent background.
