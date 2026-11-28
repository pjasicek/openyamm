# Codex brief: HD paint-over masters for the Hesper Hellwyrm (hh_hellwyrm)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_hellwyrm_claude/references_hd/` and
`level_generation/creatures/hh_hellwyrm_claude/references_head/`. Do not edit any other file, do not run builds, do not
call Meshy.

The 3D mesh already exists (an upright, rearing winged dragon). These masters are the PAINT for that exact mesh: each
master is a paint-over of one render of it, keeping its silhouette, pose, proportions, horn/spike/claw count and the
camera EXACTLY, and changing only the surface (materials, colours, scale pattern). Meshy projects these paintings onto
the mesh, so any change of outline makes the texture slip.

Attached inputs, in order:
1. `source/dk_q34.png` - render, front three-quarter (SHAPE AUTHORITY for 00)
2. `source/dk_front.png` - render, front (for 01)
3. `source/dk_back.png` - render, back (for 02)
4. `source/dk_left.png` - render, the creature's LEFT side; it faces the image's LEFT edge (for 03)
5. `source/dk_right.png` - render, the creature's RIGHT side; it faces the image's RIGHT edge (for 04)
6. `source/head_front.png`, 7. `source/head_q34h.png`, 8. `source/head_right.png` (head faces image RIGHT),
   9. `source/head_back.png` - head close-up renders (for the head set)
10. `source/concept_wyrm_crop.png` - the approved Hesper hellwyrm concept: MATERIAL AND PALETTE AUTHORITY (not shape)
11. `source/concept_lineup.png` - the whole Hesper line-up (palette: purple-black triangular chitin plates, bone-ivory
    horns, ember-orange lava cracks). Dark background is not part of anything.

## Deliverables (transparent background, square 1024 x 1024, unresized returns, one creature per image)

`references_hd/`: `00_three_quarter.png` (from input 1), `01_front.png` (2), `02_back.png` (3), `03_left.png` (4),
`04_right.png` (5).
`references_head/`: `h01_front.png` (6), `h00_three_quarter.png` (7), `h04_right.png` (8), `h02_back.png` (9).
Plus `references_hd/generation_runs.json` (id, prompt, inputs with sha256, output, selected flag, reason, superseded)
and `references_hd/selected_views_review.png` (contact sheet: each render left, its master right).

Order: generate 00 first and check it; then each other view with input 1's master (00) as an extra input so all show
the same creature. At most one corrective regeneration per view. Then stop.

## Prompt content (adapt per view)

TASK CONTEXT - FANTASY GAME CREATURE 3D TEXTURE REFERENCE: repaint the attached 3D render of a dragon as the
"Hellwyrm", a demon dragon of the Kreegan hell-planet (Might and Magic VI Kreegan / Heroes III Inferno look), for a
texture artist. KEEP THE EXACT SILHOUETTE, POSE, CAMERA AND EVERY SHAPE of the render (wings, wing fingers, horns, head
frills, dorsal spikes, claws, tail): it is a paint-over, not a redesign. Transparent background, no floor, no shadow,
no scenery, no text, no glow halo, sparks, smoke or fire outside the body. Even soft neutral studio light (no
dramatic or coloured light, no rim light) that still shows form. Semi-realistic game materials, sharp fine detail.

Surface:
- Body, neck, legs, tail top: overlapping armoured SCALE PLATES, larger angular plates on the back, neck and tail top
  (triangular chitin-like plates as in the concept), small scales on the limbs, near-black with a purple-graphite
  cast and dull satin highlights.
- Belly and throat: broad horizontal belly plates, dark charcoal-umber, with glowing seams between them.
- LAVA CRACKS: thin branching cracks glowing ember-orange to yellow at their cores, running along the neck, the
  chest, the flanks and down the tail (as the concept's neck), between plates; about one tenth of the body surface,
  never covering whole regions. Inside the cracks bright, the rest of the body matte and dark.
- Wing membranes: thin leathery membrane, dark crimson-maroon with darker veins, slightly lighter toward the edges;
  wing finger bones and the leading edge plated like the body.
- Horns, head spikes, frill spines, dorsal spikes, claws and teeth: BONE-IVORY, darker brown at the roots.
- Eyes: glowing ember-orange. Mouth inside dark red.
- Head: same plates finer, a scaled snout, bone teeth.

Do NOT: change the outline or pose, add or remove horns, spikes, limbs or wing fingers, add armour or riders, light
the scene in orange, paint fire or smoke around the body, crop any part, use a background.

## Per-image checks (re-run before selecting)
- Outline overlays the input render (wings, horns, tail tip and claws in the same places).
- Left/right correct: 03 faces the image left, 04 faces the image right, as their renders.
- True transparent background, nothing cropped, 1024 x 1024.
- Palette: near-black purple-graphite plates, crimson-maroon membranes, ivory horns, ember cracks only as thin cracks.
