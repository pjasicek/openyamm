# Codex brief: HD design views of the Hesper Ossuary Tyrant (a Pit Lord in bone armour, boss)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_kreegan_lords_claude/references_hd/tyrant/`. Do not edit any other file, do not run builds, do not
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
6. `inputs/concept_pitlord.png` - DESIGN of the Pit Lord (horns, scythe, proportions of the add-ons); the Tyrant replaces its chitin plates with BONE armour. Its body pose is NOT the authority.
7. `inputs/style_d07_ossuary.png` - STYLE ONLY: the Ossuary of the Eaten (a fossil leviathan full of the bones of eaten races): its bone throne and skull niches show the bone material and mood.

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

Add-ons of the Ossuary Tyrant (boss: a Pit Lord who has armoured himself in the bones of eaten races):
- SKULL HELM: the huge skull of an eaten giant beast worn as a helm over the head, its upper jaw and eye sockets
  framing the demon's face (the face with its glowing ember eyes stays visible inside), two great curved horns rising
  from the skull's temples (bull-like then forward, like the Pit Lord's), a row of smaller teeth along the brow.
- BONE PAULDRONS: left and right mirrored: each a stack of shoulder blades and a small skull, bound with dark sinew,
  with three long rib spikes pointing up and back.
- RIBCAGE CUIRASS: a ribcage of a large eaten creature strapped over the chest and upper belly as armour (the ribs
  wrap from a breastbone down the middle round to the sides), the demon's flesh visible between the ribs, the leather
  harness straps over it.
- BONE BRACERS and BONE GREAVES: left and right mirrored: long bones and vertebrae bound along the forearms and
  shins with sinew.
- SCYTHE: as the Pit Lord's (concept), held upright in the creature's RIGHT hand, but bone-white and larger, its
  haft built of fused vertebrae.
Bone here: aged ivory to tan, cracked, darker in recesses, some ember-orange glow inside the skull helm's eye
sockets only. No chitin plates on the add-ons (the body's own chitin stays).

Do NOT: change the body pose, arm angle, proportions, head shape, finger or toe count; add wings, capes or long robes; crop any horn, blade, foot or the tail; light the scene dramatically.

Checks per image: skull helm with two great horns and the face visible; two bone pauldrons; ribcage cuirass; two bone bracers; two bone greaves; the vertebra scythe uncropped; the body matches inputs 1-5; correct facing for 03/04; true transparent background.
