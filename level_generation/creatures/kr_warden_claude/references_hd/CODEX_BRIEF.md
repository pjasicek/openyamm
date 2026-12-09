# The Wardens' shared body (Kore boss family, lane C, kr_warden_claude, line C-21): HD masters

Scope: image generation only. Write only into `level_generation/creatures/kr_warden_claude/references_hd/`. No builds,
no Meshy, no other files.

These five images are the masters of ONE 3D body that four bosses share (the Winter, Spring and Harvest Wardens and
the Lamplighter). `00_three_quarter.png` goes to Meshy's Smart Topology to make the mesh; the other four paint it.
Each boss later gets its own season's dressing and its own polearm as separate rigid parts, so this body wears NO
dressing and holds NOTHING. Kore has no native sprites: the bestiary painting is the authority.

## Inputs (attached in this order)
1. `references_hd/concept_crop.png`: the Lamplighter in the bestiary painting, the plainest of the four (the body's
   shape, proportions and plating; ignore its lamp staff and its mirror shine).
2. `references_hd/wardens_sheet.png`: all four Wardens side by side (winter, spring, harvest, lamplighter): the body
   they share is what stays the same under their dressings (ignore the ice, flowers, wheat, mirrors and weapons).

## The body
A very tall, slender Ancient gardener automaton (about two and a half times a man's height), elegant and calm. Head:
a smooth narrow skull-like shell that sweeps back into one long curved crescent blade behind it, two round
signal-cyan (#5ee0e6) eyes. A thin neck of bronze rods. Shoulders: curved ceramic pauldrons. A narrow plated torso
with a waist of exposed bronze joints. Long thin arms of ceramic sleeves over bronze joints, hands with four long
slender fingers and a thumb, open and separated. From the waist down a long robe of overlapping pointed ceramic plate
panels (about eight panels, each a long leaf shape) hanging to the shins, open at the front between the legs so the
legs show; under it long thin legs ending in pointed ceramic feet with heel spurs.
Materials: bone-white to cream glazed ceramic plates with fine dark crazing and soft grey-brown stains; the joints,
rods and trims verdigris bronze (blue-green patina over brown bronze); a little moss in the plate seams at the hem and
feet. Natural, restrained colours: bone, cream, verdigris, moss. No red, no neon, no chrome.

## Pose and views
A-pose in all five: standing straight, arms about 35 degrees out from the body, hands open with the fingers separated,
feet apart with a clear gap between the legs, the robe panels hanging straight and not touching the arms.
| File | View | Canvas |
|---|---|---|
| `00_three_quarter.png` | front three-quarter, camera at chest height, slightly above (generate first, freeze) | 1024x1536 |
| `01_front.png` | front | 1024x1536 |
| `02_back.png` | back | 1024x1536 |
| `03_left.png` | its left side | 1024x1536 |
| `04_right.png` | its right side | 1024x1536 |
Transparent background, no floor, no shadow, no text, the whole figure with margins (the head blade and the feet
never cropped). Near-orthographic camera, even soft neutral studio light, no dramatic or coloured light (Meshy bakes
light into the paint). Generate 00 first and freeze it; then 01 to 04 from it so all five show one body. At most one
corrective regeneration per view.

## Do NOT
Add a weapon, staff, lamp, flowers, ice, wheat, vines or mirror plates; add a cape or cloth; close the robe at the
front; change the proportions (it is tall and thin); crop any part.

## Per-image checks
Five fingers on each open hand; the robe open between the legs; the crescent head blade; two cyan eyes; transparent
background; the same body in all five.

## Records
`generation_runs.json` (prompt, input paths and sha256, outputs, selected flag, reason) and `selected_views_review.png`
(the five selected views side by side).
