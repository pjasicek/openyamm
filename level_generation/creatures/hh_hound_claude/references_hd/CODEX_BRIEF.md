# Hell hound HD masters, hellworld look (hh_hound, Hesper hive slice 1)

## Scope

Image generation only. Write only into `level_generation/creatures/hh_hound_claude/references_hd/`. No builds, no
Meshy, no other files.

## What this is

The hound already exists as a finished 3D model. Its shape, pose and proportions are FIXED: they are exactly the
creature in the five `input_old_*.png` images (the model was built from them). We need the SAME creature, SAME pose,
SAME silhouette, SAME framing and canvas, repainted in the new hellworld look of the concept painting. These images
are projected onto the existing 3D model by a retexture service, so every outline, the head, jaw, ears, horns,
legs, paws, claws and tail must stay where they are in the matching `input_old_*` view. Change the surface only.

## Inputs (attached in this order)

1. `input_old_00_three_quarter.png` - shape/pose/framing authority for `00_three_quarter.png`.
2. `input_old_01_front.png` - authority for `01_front.png`.
3. `input_old_02_back.png` - authority for `02_back.png`.
4. `input_old_03_left.png` - authority for `03_left.png` (the hound faces image LEFT, its anatomical left flank visible).
5. `input_old_04_right.png` - authority for `04_right.png` (the hound faces image RIGHT, its anatomical right flank visible).
6. `input_concept_cerberus.png` - LOOK authority only (the three-headed hound of the concept line-up): surface
   materials, colours, plate pattern, glow. Do NOT copy its three heads, its pose, its spikes' silhouette or its
   bulk. Our hound has ONE head and the slimmer body of the input_old images.
7. `input_concept_kennel_palette.png` - palette reference (purple-black triangle-tessellated chitin, red flesh, bone).

## Deliverables

Five unresized 1536x1024 PNGs with a TRUE transparent background (alpha), one creature each, no floor, no shadow,
no text, no extra subject:

| File | Matches |
| --- | --- |
| `00_three_quarter.png` | input 1 |
| `01_front.png` | input 2 |
| `02_back.png` | input 3 |
| `03_left.png` | input 4 |
| `04_right.png` | input 5 |

Generate `00_three_quarter.png` first, check it, then the other four with `00_three_quarter.png` as an extra input so
all five show the same surface design.

## Prompt content (the look)

A faithful repaint of the given hell hound for a 3D texture reference, game creature, painterly-realistic detail,
even soft neutral studio light (no dramatic light, no rim light, no glow halo spilling onto the background).

- **Chitin plates**: near-black chitin with a clear purple cast (deep aubergine/violet-black, highlights dull
  violet), cut into small TRIANGLE-tessellated plates with thin darker grooves between them, like the concept
  painting. Plates cover the top and sides of the skull and snout, the back of the neck, the shoulders, the spine
  ridge, the back and croup, the outer upper legs and the top of the tail. Plates lie FLAT on the body: painted
  armour, not raised spikes that would change the outline.
- **Flesh**: dark red-maroon raw muscle/flesh with fine veins on the throat, chest, belly, inner legs, lower legs
  between plates, the underside of the tail and the gaps between plate rows. Deep crimson to maroon, never pink, never
  bright red.
- **Bone**: the two swept-back horns, the claws, the teeth and a row of small low bony ridges down the spine are
  bone: warm ivory-tan with darker roots and fine cracks.
- **Ember glow**: narrow ember-orange glowing cracks between some plates (sparse: on the neck, flanks, shoulders and
  thighs, about 5 % of the surface), glowing ember-orange eyes, and an ember-orange glowing throat and mouth interior
  between the teeth. Glow is a flat bright orange paint inside the cracks; no light spill or haze around it.
- Ears: small pointed, chitin outside, dark flesh inside.

## Do NOT

- change the silhouette, pose, proportions, head shape, jaw opening, ear or horn shape, leg positions or tail path;
- add heads, spikes sticking out of the outline, armour pieces, collars, chains, wings, fur, lava drips or fire;
- crop anything; add floor, shadow, background colour, text or a second creature;
- make it blue, grey, brown or bright red; plates are purple-black, flesh dark maroon.

## Per-image checks (re-run before selecting a view)

- Overlay against its `input_old_*` view: outline, head, horns, ears, paws and tail in the same place (within a few
  pixels at this size); pose unchanged.
- Exactly two horns, four legs, four main claws per paw, one head.
- Left view faces image left, right view faces image right; back is from directly behind.
- Purple-black triangle plates, maroon flesh, bone horns/claws/teeth, sparse ember cracks, ember eyes and maw.
- True alpha, 1536x1024, nothing cropped.

Stop after one corrective regeneration per view. Once `00_three_quarter.png` passes, freeze it.

## Records

`generation_runs.json` (id, prompt, input sha256, output path, selected flag, reason, superseded runs) and a
`selected_views_review.png` contact sheet of the five selected images next to their `input_old_*` views.
