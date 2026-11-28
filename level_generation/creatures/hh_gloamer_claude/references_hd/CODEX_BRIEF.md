# Gloamer HD masters, Creepmire hellworld look (hh_gloamer, Hesper map 1, lane K7b)

## Scope

Image generation only. Write only into `level_generation/creatures/hh_gloamer_claude/references_hd/`. No builds, no
Meshy, no other files.

## What this is

The Gloamer already exists as a finished, rigged 3D model. Its shape, pose and proportions are FIXED: they are exactly
the grey clay renders `inputs/00_three_quarter.png` ... `inputs/04_right.png` (renders of the real mesh). We need the
SAME creature, SAME pose, SAME silhouette, SAME framing and canvas, painted in a new look. These images are projected
onto the existing 3D model by a retexture service, so every outline (head, jaw, long arms, hands and fingers, legs,
feet, toes and the egg-shaped throat sac under the jaw) must stay where it is in the matching clay view. Change the
surface only. The Gloamer is a native tar-dweller of a hell planet: an eyeless, hunched, long-armed biped that rises out
of black tar lakes. It is NOT a demon: no horns, no armour plates, no spikes.

## Inputs (attached in this order)

1. `inputs/00_three_quarter.png` - shape/pose/framing authority for `00_three_quarter.png`.
2. `inputs/01_front.png` - authority for `01_front.png`.
3. `inputs/02_back.png` - authority for `02_back.png`.
4. `inputs/03_left.png` - authority for `03_left.png` (the creature faces image LEFT, its left flank visible).
5. `inputs/04_right.png` - authority for `04_right.png` (the creature faces image RIGHT, its right flank visible).
6. `inputs/identity_old_three_quarter.png` - the creature's old pale look: anatomy detail only (eyeless broad
   cranium, blunt jaw with small teeth, ribs, the rows of pore bumps along the spine and the outer forearms). Do NOT
   copy its pale colour or its slightly different proportions.
7. `inputs/look_d07_tar.png` - mood/palette reference of its home (black tar, bone, red sky). Look only.
8. `inputs/look_kreegan_palette.png` - the world's creature painting style (painterly-realistic detail). Style only;
   do not copy any creature from it.

## Deliverables

Five unresized 1024x1536 portrait PNGs with a TRUE transparent background (alpha), one creature each, no floor, no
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

- **Skin**: tar-slick, near-black skin, as if the creature just rose out of a tar pit: deep black-brown with oily
  dark-umber and faint purple-bronze variation, thin glossy streaks and drips of tar running down the shoulders, back,
  arms and thighs, wrinkled wet folds at the joints. It must read as near-black but not flat pure black: keep visible
  muscle forms, ribs, veins and wrinkles in dark umber/charcoal tones (roughly 10-25 % brightness). A subtle wet sheen
  is suggested only by slightly lighter oily streaks, never by bright specular highlights.
- **Bone**: pale bone-ivory where bone breaks through: the small teeth, the finger and toe claws/nail tips, the knuckle
  caps, the elbow points, the ridge of the spine and the brow ridge of the cranium. Warm ivory with grey-brown roots and
  fine cracks.
- **Pores**: the rows of small round pore bumps along the spine, the back of the skull and the outer forearms glow a
  faint sickly yellow-green (like swamp bioluminescence), small and sharp-edged; no light spill around them.
- **Mouth**: the inside of the mouth between the teeth is dark wet red-maroon.
- **Throat sac** (the egg shape under the jaw): stretched, slightly translucent dark membrane, near-black with dark
  red-maroon veins and a faint yellow-green glow showing through at its lower part.
- Hands: four fingers and a thumb; feet: four toes, as in the clay.

## Do NOT

- change the silhouette, pose, proportions, head shape, jaw, arm length, finger or toe count or the throat sac;
- add eyes, horns, spikes, armour, plates, clothes, weapons, hair, wings or a tail;
- add tar puddles, drips leaving the outline, floor, shadow, background colour, text or a second creature;
- make it grey, pale, blue, green-skinned or glossy-white-highlighted. Skin is tar-black.

## Per-image checks (re-run before selecting a view)

- Overlay against its clay input: outline, head, hands, feet and sac in the same place (within a few pixels at this
  size); pose unchanged.
- No eyes; five digits per hand, four toes per foot; one head.
- Left view faces image left, right view faces image right; back is from directly behind.
- Tar-black skin with visible form, ivory bone points, small yellow-green pores, maroon mouth.
- True alpha, 1024x1536, nothing cropped.

Stop after one corrective regeneration per view. Once `00_three_quarter.png` passes, freeze it.

## Records

Write `generation_runs.json` (per image: prompt, input files with sha256, output path, selected flag, reason,
superseded attempts) and `selected_views_review.png` (the five selected views side by side).
