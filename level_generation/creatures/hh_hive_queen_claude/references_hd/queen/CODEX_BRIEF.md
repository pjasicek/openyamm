# Codex brief: HD reference views for the Hesper final boss "the Hive Queen" (hh_hive_queen), BODY without scythe limbs

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_hive_queen_claude/references_hd/queen/`.
Do not edit any other file, do not run builds, do not call Meshy.

Use your built-in image generation. Attached inputs, in order:
1. `source/queen_crop.png`: crop of the boss room's concept painting. IDENTITY authority for the head, the two great
   curved horns and the spiked crown between them, the slender plated torso, the two small arms, the huge glowing
   egg sac below the torso and the root mass she grows from. IGNORE the long scythe limbs that fan out from her back
   in the painting (they are modelled separately and must NOT appear), the walls, the roots climbing the wall and the
   floor.
2. `source/concept_lineup.png`: the Kreegan creature line-up: MATERIAL and PALETTE authority (purple-black chitin
   plates made of sharp triangular facets, dark red-maroon flesh, bone-coloured horns, spikes and claws, ember glow in
   cracks). Ignore every creature's anatomy.
3. (Phase 2 only) `references_hd/queen/00_three_quarter.png`, the frozen primary.

## Phases
- **Phase 1 (this run unless told otherwise): generate ONLY `00_three_quarter.png`.** At most one corrective
  regeneration. Then stop.
- **Phase 2 (separate run):** with 00 as input 1, generate `01_front.png`, `02_back.png`, `03_left.png`,
  `04_right.png`: the SAME creature, SAME pose, SAME proportions. At most one corrective regeneration per view.

## Deliverables
Transparent background, **1024 x 1536 portrait**, unresized returns, one creature per image:
- `00_three_quarter.png`: front three-quarter (turned about 35 degrees, her front and her right side visible), camera
  at the height of the egg sac's top, slightly above.
- `01_front.png` front; `02_back.png` back; `03_left.png` pure side view with her LEFT side nearest the camera, so she
  faces the image's LEFT edge; `04_right.png` pure side view with her RIGHT side nearest the camera, so she faces the
  image's RIGHT edge.
- `generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded runs) and,
  after phase 2, a `selected_views_review.png` contact sheet.

## Prompt content (adapt per view)
TASK CONTEXT: FANTASY GAME FINAL BOSS, 3D MODELLING REFERENCE: a clean turnaround reference of ONE complete creature,
centred, generous margins, near-orthographic camera, transparent background, no floor, no shadow, no scenery, no wall,
no text, no glow halo, mist or particles outside the body. Even soft neutral studio light (no dramatic light, no rim
light) that still shows form. Credible fully three-dimensional sculpt, semi-realistic game materials, sharp detail.

Identity: **the Hive Queen**, the immobile demon matriarch of an insect-like devil hive, fused into a throne of her own
flesh and roots. She never walks. Total height about 16 m. From bottom to top:
- THRONE / ROOT MASS (bottom fifth): a broad, low, knotted mass of thick dark red-maroon flesh roots and purple-black
  chitin ribs that she grows out of. Thick roots spread outward on the ground on all sides like the roots of a great
  tree (flat underside). Behind the egg sac the mass rises into a low curved BACKREST of chitin ribs and roots, up to
  the height of her waist, flaring outward to both sides like the back of a throne. No chair legs, no seat: it is
  living tissue.
- EGG SAC (the largest part, middle): a huge swollen ovoid egg sac, about as wide as a third of her height, hanging
  from her lower abdomen and resting on the root mass. Its membrane is translucent dark red-orange flesh covered in a
  net of thick dark-purple raised veins in a diamond / honeycomb pattern, glowing ember orange from inside (the glow
  stays inside the membrane, strongest in the middle, darker toward the edges; no glow outside the body). Dark eggs
  faintly visible inside.
- TORSO (above the sac): a slender, tall upper body (non-sexualised, armoured): a narrow waist and ribcage covered in
  purple-black faceted chitin plates, the plates overlapping like segmented armour over the chest and belly, dark red
  flesh in the gaps, a ridge of short bone spikes down the sternum. Broad shoulders with layered chitin pauldrons. On
  the upper back, behind each shoulder blade, FOUR round chitin SOCKETS in a vertical row (eight in all), each about
  the size of her head, empty and closed by a ring of chitin (the scythe limbs attach there later): NO limbs, NO
  scythes, NO wings.
- ARMS: exactly two slender arms with long clawed bone fingers (five fingers), bent at the elbow, both hands resting on
  the top of the egg sac in front of her, fingers spread on the membrane, arms clearly separated from the torso by an
  air gap at the elbows.
- HEAD: a narrow demonic female face with a long jaw and a small fanged mouth slightly open, glowing ember-orange eyes,
  dark red skin; a crown of five short bone spikes on the top of the head; and two HUGE curved bone-coloured HORNS
  sweeping out sideways and up from the temples (each horn as long as her torso is tall), ribbed, curving inward at
  the tips like a crescent. A collar of chitin plates frames the neck.
- Scale feel: a colossus; her hand is as long as a man is tall.

Do NOT: add the scythe limbs, wings, legs or feet, extra arms, weapons, clothing, jewellery; do not show breasts or
nudity (the chest is chitin armour); do not change the colours (dark red-maroon flesh, purple-black faceted chitin,
bone horns, spikes and claws, ember glow only inside the egg sac and the eyes); do not crop the horn tips, the roots or
the base; no slime strings, no dripping, no smoke, no floor.

## Checks per image (re-run before selecting)
One creature, whole body, both horn tips and the spreading roots inside the frame with margins; exactly two arms with
hands on the sac; no scythe limbs or wings; eight empty sockets on the upper back (visible in the back view, two rows
of four); egg sac glowing from inside; throne backrest of chitin ribs behind the sac up to waist height; transparent
background; 1024 x 1536; in phase 2 the same pose and proportions as the primary; in 03/04 the correct side nearest the
camera (03: facing image-left; 04: facing image-right).
