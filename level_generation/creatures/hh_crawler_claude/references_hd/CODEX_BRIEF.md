# Acid crawler HD masters, Creepmire hellworld look (hh_crawler, Hesper map 1, lane K7b)

## Scope

Image generation only. Write only into `level_generation/creatures/hh_crawler_claude/references_hd/`. No builds, no
Meshy, no other files.

## What this is

The acid crawler already exists as a finished, rigged 3D model. Its shape, pose and proportions are FIXED: they are
exactly the grey clay renders `inputs/00_three_quarter.png` ... `inputs/04_right.png` (renders of the real mesh, with
its add-ons mounted: a cluster of round egg pods on top of the rear body and three pairs of round acid sacs low on the
flanks). We need the SAME creature, SAME pose, SAME silhouette, SAME framing and canvas, painted in a new look. These
images are projected onto the existing 3D model by a retexture service, so every outline (the overlapping dorsal
plates, the eight walking legs with their joint rings and claw feet, the two hooked mandibles, the egg pods and the six
side sacs) must stay where it is in the matching clay view. Change the surface only. It is a native acid-spitting
arthropod of a hell planet's brood swamp, painted in the world's hive palette.

## Inputs (attached in this order)

1. `inputs/00_three_quarter.png` - shape/pose/framing authority for `00_three_quarter.png`.
2. `inputs/01_front.png` - authority for `01_front.png`.
3. `inputs/02_back.png` - authority for `02_back.png`.
4. `inputs/03_left.png` - authority for `03_left.png` (the crawler faces image LEFT, its left flank visible).
5. `inputs/04_right.png` - authority for `04_right.png` (the crawler faces image RIGHT, its right flank visible).
6. `inputs/identity_old_three_quarter.png` - the creature's old look: anatomy detail only (plate rows, soft segmented
   underbody between the plates, leg rings, mandibles, small eyes). Do NOT copy its bone-grey and olive colours or its
   leg count/pose (the clay views are the authority).
7. `inputs/look_kreegan_palette.png` - the world's creature palette and painting style: purple-black chitin plates cut
   into small triangular facets with darker grooves, dark red-maroon flesh, ivory bone. Look only; copy no creature.
8. `inputs/look_d04_creepmire.png` - the brood-swamp mood: sickly acid-green bioluminescence. Look only.

## Deliverables

Five unresized 1536x1024 landscape PNGs with a TRUE transparent background (alpha), one creature each, no floor, no
shadow, no text, no extra subject:

| File | Matches |
| --- | --- |
| `00_three_quarter.png` | input 1 |
| `01_front.png` | input 2 |
| `02_back.png` | input 3 |
| `03_left.png` | input 4 |
| `04_right.png` | input 5 |

Generate `00_three_quarter.png` first, check it against input 1, then the other four with your selected
`00_three_quarter.png` as an extra input so all five show the same surface design.

## Prompt content (the look)

A faithful paint-over of the given clay creature as a 3D texture reference: game creature, painterly-realistic surface
detail, even soft neutral studio light (no dramatic light, no rim light, no cast shadows, no glow halo on the
background). Albedo-like: the colours themselves, not lighting effects.

- **Dorsal plates** (the big overlapping back plates and the head shield): near-black chitin with a clear purple cast
  (deep aubergine/violet-black, dull violet highlights on the plate edges), each plate subdivided into small triangular
  facets by thin darker grooves, as in the palette reference. Plates are painted, not reshaped.
- **Flesh**: the soft segmented underbody and sides between and below the plates, the belly and the leg sockets are
  dark red-maroon wet flesh with fine darker veins. Deep crimson to maroon, never pink or bright red.
- **Bone**: the legs (segments, joint rings and hooked claw feet) and the two mandibles are bone: warm ivory-tan with
  darker brown joints, roots and fine cracks; claw and mandible tips slightly darker.
- **Acid**: the inside of the mouth between the mandibles and the throat glow acid-green; the six round side sacs are
  swollen translucent membranes full of glowing acid-green liquid (bright lime-green centres, darker green veined
  edges). Glow is flat bright colour inside the shapes, no light spill or haze around them.
- **Egg pods** (the round cluster on top of the rear body): leathery sickly yellow-green egg sacs with dark red veins
  and a faint inner glow, wet, slightly translucent.
- **Eyes**: the small eye domes are glossy black with a tiny green glint.

## Do NOT

- change the silhouette, pose, proportions, plate shapes, leg count, leg positions, mandibles, pods or sacs;
- add spikes or horns that leave the outline, wings, a tail sting, armour pieces, fur, drips, puddles, smoke;
- crop anything; add floor, shadow, background colour, text or a second creature;
- make the plates grey, brown or bone-coloured; plates are purple-black, flesh dark maroon, legs bone.

## Per-image checks (re-run before selecting a view)

- Overlay against its clay input: outline, plates, legs, mandibles, pods and sacs in the same place (within a few
  pixels at this size); pose unchanged.
- Eight walking legs (four per side) where the clay shows them; two mandibles; six side sacs; one pod cluster.
- Left view faces image left, right view faces image right; back is from directly behind.
- Purple-black faceted plates, maroon flesh, ivory legs/mandibles, glowing acid-green sacs and mouth, yellow-green pods.
- True alpha, 1536x1024, nothing cropped.

Stop after one corrective regeneration per view. Once `00_three_quarter.png` passes, freeze it.

## Records

Write `generation_runs.json` (per image: prompt, input files with sha256, output path, selected flag, reason,
superseded attempts) and `selected_views_review.png` (the five selected views side by side).
