# Codex brief: HD reference views of the Hesper Kreegan ground body (hellworld look, 2026-11-23)

Scope: image generation only. Write ONLY into `level_generation/creatures/hh_kreegan_claude/references_hd/`.
Do not edit any other file, do not run builds, do not call Meshy.

The 3D model already exists: the MM6 walking Demon body (inputs 1-5 are HD views of exactly that mesh in its
modelling pose) plus two horns. These views are for a Meshy RETEXTURE of that existing mesh in a NEW material and
colour scheme, so the pose, proportions, anatomy and silhouette must match inputs 1-5 exactly, view for view. Only
the surface materials and colours change, plus the two horns described below.

Attached inputs, in order:
1. `inputs/demon_00_three_quarter.png` - pose/anatomy authority, three-quarter view.
2. `inputs/demon_01_front.png` - front view of the same mesh (match it for 01_front).
3. `inputs/demon_02_back.png` - back view (match it for 02_back).
4. `inputs/demon_03_left.png` - creature's left side (match it for 03_left).
5. `inputs/demon_04_right.png` - creature's right side (match it for 04_right).
6. `inputs/style_s01_brute.png` - STYLE ONLY (materials and palette): Kreegan concept painting crop. Not the shape.
7. `inputs/style_s01_hound.png` - STYLE ONLY (materials and palette). Not the shape.

## Deliverables (5 images, transparent background, 1024 x 1536 portrait, unresized returns)
- `00_three_quarter.png` - same camera as input 1.
- `01_front.png` - camera straight in front, as input 2.
- `02_back.png` - camera straight behind, as input 3.
- `03_left.png` - the creature's LEFT side, as input 4 (nose points to image-left).
- `04_right.png` - the creature's RIGHT side, as input 5 (nose points to image-right).
Generate 00 first, then 01-04 using your selected 00 as an extra input so all five show the same creature. Also write
`generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded runs) and a
`selected_views_review.png` contact sheet of 00-04. At most one corrective regeneration per view.

## Prompt content (adapt per view)
TASK CONTEXT - FANTASY GAME 3D TEXTURING REFERENCE: the exact same creature, pose and proportions as the supplied
views (inputs 1-5), re-materialised as a Kreegan hive demon of a burning hellworld. ONE complete creature, full body
including every spike, every claw, both feet and the whole tail, centred, about 70 % of the canvas height, generous
margins, near-orthographic camera at chest height, transparent background, no floor, no shadow, no scenery, no text.
Even soft neutral studio light (no dramatic light, no rim light, no coloured light): the colours must read as albedo.
Sharp fine surface detail everywhere.

Materials and colours (style from inputs 6-7, MM6 Hive look):
- Skin: dark red-maroon veined flesh (deep crimson to dark wine), wet-looking but matte, with fine darker veins and
  muscle striation. The pale belly scutes become darker plated flesh: segmented maroon-brown plates.
- Chitin: near-black chitin with a dark purple cast (very dark aubergine), in triangle-tessellated plates with thin
  bevelled edges, covering the top of the head and brow, the shoulders and upper back, the outer forearms, the
  shins and the outer thighs, and running in segments along the spine and the top of the tail. Plates read clearly
  as plates on top of the flesh.
- Bone: every shoulder spike, forearm spike, finger claw, toe claw and tooth is weathered bone (warm off-white to
  tan, darker at the root). TWO horns rise from the temples, curving up and outward with the tips turning inward,
  bone coloured, about as long as the head is tall (they are part of the 3D model; paint them as bone).
- Ember seams: thin glowing ember-orange cracks in a FEW places only, between chitin plates on the chest, the
  shoulders and along the forearms (no more than about 3 % of the visible surface). Eyes glowing ember-orange.
- Harness: the existing chest-and-shoulder harness straps become black-brown cured leather with bone rivets, the
  skull clasp at the chest stays a small bone skull.

Pose (identical to the matching input view): symmetrical A-pose, arms angled down and out as in inputs 1-5, hands
curled loosely with claws visible, legs apart, feet flat, tail hanging as in the inputs. Head level, looking forward.

Do NOT: change the pose, arm angle, proportions, head shape, ear shape, finger or toe count; add armour, weapons,
belt, trousers, cloth, wings, extra limbs, jewellery, blood splatter; use ivory-white porcelain, gold, or blue light;
make the glow cover large areas; crop any claw, spike, horn, foot or the tail.

Checks per image: whole figure inside the frame; silhouette and pose match the corresponding input view; three bone
shoulder spikes per side and the forearm spike rows; two bone horns; harness with the bone skull (front) and straps on
the back (back); tail present; correct facing for 03/04; ember glow small and only in seams and eyes; transparent
background.
