# Codex brief: HD design views of the Hesper Pit Lord (huge Kreegan brute)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_kreegan_lords_claude/references_hd/pitlord/`. Do not edit any other file, do not run builds, do not
call Meshy. Use your built-in image generation tool.

The body already exists as a rigged 3D model: the Hesper Kreegan demon body (inputs 1-5 are its accepted HD views
in its modelling pose: maroon veined flesh, purple-black triangle-tessellated chitin, bone spikes, claws and two small
temple horns, a leather harness with a bone skull clasp). These new views are DESIGN REFERENCES for ARMOUR AND
EQUIPMENT ADD-ONS that will be modelled separately and mounted rigidly on that body. So the body's pose, anatomy,
proportions, colours and silhouette must match inputs 1-5 view for view; only the add-ons described below are new.

Attached inputs, in order:
1. `inputs/kreegan_00_three_quarter.png` - body authority, three-quarter view (same camera for 00).
2. `inputs/kreegan_01_front.png` - front view (match it for 01_front).
3. `inputs/kreegan_02_back.png` - back view (match it for 02_back).
4. `inputs/kreegan_03_left.png` - the creature's LEFT side (match it for 03_left; the face points to image-left).
5. `inputs/kreegan_04_right.png` - the creature's RIGHT side (match it for 04_right; the face points to image-right).
6. `inputs/concept_pitlord.png` - DESIGN of the add-ons (crop of the approved Hesper creature line-up painting: the Pit Lord). Copy its horns, chitin plates and bone scythe; its body pose is NOT the authority, inputs 1-5 are.

## Deliverables (5 images, true transparent background, 1024 x 1536 portrait, unresized returns)
- `00_three_quarter.png` (same camera as input 1), `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`
  (cameras as inputs 2-5). Generate 00 FIRST; then 01-04 with your selected 00 as an extra input so all five show the
  same creature and the same add-ons. Also write `generation_runs.json` (id, prompt, inputs with sha256, output path,
  selected flag, reason, superseded runs) and a `selected_views_review.png` contact sheet of 00-04. At most one
  corrective regeneration per view.

## Prompt content (adapt per view)
TASK CONTEXT - FANTASY GAME 3D MODELLING REFERENCE: the exact body, pose and proportions of inputs 1-5, now equipped
as described. ONE complete creature, full body including every horn, spike, claw, both feet and the whole tail, and
every add-on uncropped, centred, figure about 75 % of the canvas height, generous margins, near-orthographic camera
at chest height, true transparent background, no floor, no shadow, no scenery, no text. Even soft neutral studio
light (no dramatic light, no rim light, no coloured light): colours read as albedo. Sharp fine surface detail.
Pose identical to the matching input view: symmetrical A-pose, arms angled down and out as in inputs 1-5, legs apart,
feet flat, tail hanging, head level.

Add-on rules (all views): every add-on is a separate rigid piece that sits ON the body with a small visible gap or
clear overlap edge, so it can be modelled apart: plates follow the body's shape loosely, never fuse with the flesh.
Palette (Hesper hive, MM6 Hive look): near-black chitin with a dark purple cast in triangle-tessellated bevelled
plates; weathered bone (warm off-white to tan, darker at the root) for horns, spikes and blades; a FEW thin glowing
ember-orange seams; no gold, no ivory porcelain, no blue light unless stated.

Add-ons of the Pit Lord (a huge, slow, horned brute that never staggers):
- HORNS: a massive pair of bone horns mounted on the head over the small temple horns, rising from the temples, curving
  out and up like a bull's then forward (as in the concept), each about 1.3 x the head's height, ridged, darker at
  the root, joined by a chitin brow plate over the forehead (the face stays visible).
- PAULDRONS: two huge spiked chitin shoulder plates (left and right mirrored), layered triangle plates with three to
  four curved bone spikes each pointing up and back, covering shoulder and upper arm top, standing a hand's width
  above the shoulder.
- CHEST PLATE: a chitin breastplate on the upper chest only (collarbone to the bottom of the ribs, nipple to nipple
  wide), triangle-tessellated, two ember seams; the leather harness straps pass over it; the belly stays flesh.
- BRACERS: chitin forearm guards (left and right mirrored) with a row of three bone spikes along the outer edge.
- GREAVES: chitin shin guards (left and right mirrored) from below the knee to the ankle, a bone spike at the knee.
- SCYTHE: held upright in the creature's RIGHT hand (image-left in the front view), the butt on the ground beside the
  right foot and the blade high above the head: a long bone haft (wrapped in dark sinew bands where the hand grips)
  with a huge curved bone blade at the top whose inner face is a lattice of bone ribs over dark red flesh, bone
  spines along its back edge (exactly as in the concept). The haft is about 1.25 x the creature's height.

Do NOT: change the body pose, arm angle, proportions, head shape, finger or toe count; add wings, capes or long robes; crop any horn, blade, foot or the tail; light the scene dramatically.

Checks per image: two massive horns plus brow plate; two spiked pauldrons; breastplate; two bracers; two greaves; the scythe complete with the blade uncropped; the body matches inputs 1-5; correct facing for 03/04; true transparent background.
