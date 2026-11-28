# Codex brief: HD design views of the Hesper Sin-Harvester (Kreegan noble-priest, final boss of the Hall of Sins)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_kreegan_lords_claude/references_hd/harvester/`. Do not edit any other file, do not run builds, do not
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
6. `inputs/concept_harvester.png` - DESIGN (crop of the approved Sanctum painting showing the Sin-Harvester): his horn crown, chitin mantle, four arms and two curved blades. Its pose is NOT the authority, inputs 1-5 are.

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

Add-ons of the Sin-Harvester (a Kreegan noble-priest who harvests implants from living champions):
- HORN CROWN: a tall crown of chitin plates rising to a central point over the head with a pair of long curved bone
  horns sweeping out and up from it (as in the concept), mounted over the small temple horns.
- MANTLE: a high-collared chitin mantle over both shoulders: big angular triangle-tessellated plates rising as a
  pointed collar behind the head, covering the shoulders and the upper back, ending at mid-back, with a short
  triangular chest piece in front; dark purple-black with thin ember seams. (No long robe: legs and tail stay free.)
- SECOND PAIR OF ARMS: a second, slightly smaller pair of demon arms grows from the sides of the ribcage just under
  the upper arms (same maroon flesh, chitin forearm plates and bone claws as the main arms), angled down and forward.
  The main (upper) arms keep the A-pose of the inputs with their claws open (spell-casting hands).
- SURGICAL BLADES: each LOWER hand holds a long curved surgical blade: a sickle-like bone blade (about the length of
  the forearm) set in a hilt of ANCIENT technology (smooth silver-grey alloy with thin cold-blue light lines and a
  small cold-blue glowing core), the blade pointing forward and down.
- On the belt line: a short row of small bone hooks and Ancient steel scalpels hanging from the harness (small).

Do NOT: change the body pose, arm angle, proportions, head shape, finger or toe count; add wings, capes or long robes; crop any horn, blade, foot or the tail; light the scene dramatically.

Checks per image: horn crown with two long horns; high-collared mantle ending at mid-back; four arms (the lower pair from the ribcage sides); two surgical blades with silver-grey Ancient hilts and cold-blue light; the body otherwise matches inputs 1-5; correct facing for 03/04; true transparent background.
