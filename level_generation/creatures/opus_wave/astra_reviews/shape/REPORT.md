# Astra review — shape and look

## 1. Verdict

The goblin soldier and sorcerer are the strongest of the four entering textures, already competitive with the previous batch in their painted previews. The biggest remaining weaknesses are the women's staring eyes, mechanically pointed hair, and the loss of carefully sculpted forms during reduction. I would hold the dwarven soldier for a grip repair and the ragged human for a shoulder paint repair.

Judged 22 December 2026, 19:34–19:48 CET, including the new vampire head and second ragged human paint.

## 2. Ranked tips

### 1. Fit the fingers to the actual weapon

The dwarf's little finger almost disappears into the axe.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m190_opus/review/stopa_attack_hand_r.png

I measured 98 of 286 right-hand vertices inside the actual axe at rest. Across all 49 attack frames, 21 vertices remain within 8 mm of its axis. The central shaft radius at its vertices is approximately 19.8 mm. The README assumes 16 mm. The collision test excludes this hand.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m190_opus/scripts/gate.py:21–37

Import the axe at its socket before posing. Fit each proximal joint around its own cross-section, curl the middle and distal joints until the pads touch, then lay the thumb across the first two fingers. Preserve knuckles and rounded tips through reduction. Measure signed penetration against the shaft separately from other collisions.

**Cost now** — one grip revision, approximately 60–120 triangles available within his 11,717.

### 2. Build the expression into the face loops

The revised vampire has gained a proper mouth and chin. Her exposed eye circles and tight lower lids still give her a startled expression. The dark elf woman has the same problem even on the detailed head.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m464_opus/review/look2/1_head.png

My reproducible Blender method is in these functions.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m342_astra/scripts/portrait.py:4–189

1. Measure frontal widths and profile depths at identical heights. Generate half a face as transverse vertex rows, concentrating columns around the nostrils. Leave eye and mouth openings.
2. Place 13 upper-lid points including both corners and 11 returning lower-lid points. Build a convex corneal cap inside. Let the upper lid cover part of the iris.
3. Bridge six expanding loops around the rim, advancing the lid thickness, recessing the crease and blending outward into cheek and brow. Taper thickness at both corners.
4. Give both lips one shared closure line. Build four paired rows outward, projecting the central pads, making two peaks beside the philtrum and returning into the surrounding skin.
5. Mirror, weld and smooth the surrounding planes with the rims and mouth fixed. Preview subdued whites, pupils, brows and lip colour immediately.
6. Protect those loops during reduction. Compare identical front, three-quarter, profile and slightly elevated views.

**Cost now** — targeted redistribution of 150–300 triangles per troublesome face. Next batch, build these loops directly in the game mesh.

### 3. Repair the ragged human's projection coverage

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m620_opus/review/v2_close.png

The angular shoulder patch survives version two. I found it in the projected colour before AO. Approximately 70% of sampled forward-facing skin texels at lateral position 220–230 mm and height 1380–1460 mm fall below the projection's 0.35 confidence threshold.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m620_opus/scripts/project_paint.py:58–82

Extend chest and arm views across the deltoid, match their median colour in the overlap, blend using visibility and distance along the arm, then inspect the confidence map before filling unseen areas. The current nearest-sample fill can reproduce large angular patches.

**Cost now** — one projection and composition pass, zero triangles, UVs unchanged.

### 4. Group hair before reducing it

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m428_opus/review/low_head.png

The elf has 1,693 hair triangles, including 498 for the fringe. The regular succession of pointed ends dominates her face despite variations in their lengths.

Design three or four overlapping masses. Give the widest locks two or three bottom vertices, interrupt the fringe above one eyebrow, curve the side locks away from the cheeks and retain only a few pointed ends. Bake the smaller strands. Check the head turned against the shoulders.

**Cost now** — roughly neutral. Her 108 eyelet triangles are available if the rings are baked onto the bodice.

### 5. Script cloth from its supports and preserve its cross-section

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m342_astra/scripts/skirt.py:7–85

1. Define elliptical rows at waist, hips, knees and hem, with changing centre, radii and slit width.
2. Cut irregular radial grooves into those rows. On m342 I used twelve folds growing from 9 to 42 mm deep, varying phase down the garment and fading at the slit.
3. Lift the hem unevenly with the folds. Sample extra vertices where curvature changes fastest.
4. Turn the slit and hem inward, bridge to the slip and add a coarse lining.
5. For sleeves and tunics, run shorter ridge-and-valley pairs from elbow, belt and armpit tension points. Stagger their endings.
6. Retain crest and trough columns on the game mesh. Bake small wrinkles and weave.

The cleric's repeated nested chest folds and the elf woman's narrow, nearly straight skirt opening would benefit.

**Cost now** — redistribute 100–200 triangles. Next batch, generate detailed and reduced surfaces from the same curves.

### 6. Judge the armed silhouette at 96 and 200 pixels

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m246_opus/review/c_Standing.png

The soldier's sword practically disappears from the front. It is excellent in profile. Angle the resting forearm and weapon outward together until the blade clears the arm, preserve the wrist alignment and retest the attack transition.

The installed pirate demonstrates what survives distance. Scarf, sash, cuffs and boots remain legible after the shirt weave disappears.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m412_opus/review/ingame/p7_tiers/03-mid.png

**Cost now** — zero triangles, one pose revision.

### 7. Spend the last triangles deliberately

Most current rigs are already around 11,700–12,000. The dwarf woman has 11,984 and the cleric 11,970. The male elf's apparent 12,230 includes a separate 286-triangle dagger.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m424_opus/scripts/rig_mesh.py:44–47

Bake flush studs, embroidery, eyelets and minor braid grooves first. Preserve fingertips, eyelids, projecting armour rims, garment openings and silhouette breaks. Count the final exported body including linings.

**Cost now** — one reduction pass where needed. Next batch, reserve roughly 500 triangles for late corrections.

## 3. Per character

| Character | Most important remaining work |
|---|---|
| **246 goblin soldier** | Excellent bronze edges and turquoise scales in the new paint. Preserve dark plate separations across tiers and expose the sword. |
| **274 sorcerer** | Gold borders and beard now work beautifully. Retain the shared brow/hair/beard dye and prevent the white tier losing its strand shadows in game. |
| **620 ragged human** | Repair shoulder coverage. Keep vest-only dye and recover some readable skin or lining inside the black tears. |
| **Lizardman** | Excellent blue scales and membranes. Brighten the tiny amber eyes, separate pale feathers from the checked apron, and check the upright neck against the hunched sprite. |
| **442 goblin woman** | Keep the substantial build and sleeves. Expose the ear tips and recover the forceful brow and lip volume. |
| **170 Moon cleric** | Strong gaunt face and claws. Break up the repeated chest folds and retain the radial collar and tassels. |
| **424 dark elf man** | Strong jaw and excellent ivory lapels. Soften the two blade-like nape locks. |
| **428 dark elf woman** | Fix the stare and fringe first. Widen the visible underskirt toward the hem. |
| **312 dwarf woman** | Keep the broad cheeks, bun and scissors. Vary the paired corkscrews and soften the segmented sleeve puffs. |
| **464 vampire** | Improved substantially. Relax the lower lids, soften the under-eye planes and group the fringe. |
| **Lich** | Good skeletal hands and crown. Restore the copper-red bat clearly in paint while retaining the deliberate dark torso gash. |
| **190 dwarven soldier** | Repair the grip before UV freeze. Separate the beard masses and moustache through paint. |
| **Archer woman** | Preserve the rounded bob, quiver and thigh boots. Recover the fuller detailed-mesh lips and interrupt the pointed bangs. |
| **412 pirate** | Keep installed appearance. Close-up cloth and face are convincing. The narrow blade remains his weakest distant feature. |

## 4. What works and must stay

The pirate's separate garment projections, fitted cuffs and material grading work. The sorcerer's new painted beard demonstrates how much relief and colour can recover. Keep m406 as the armour and material reference.

For women's faces and dresses, compare m342 at both stages. Its lid and mouth construction already reads in clay, and the broad underskirt opening survives the finished material.

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m342_astra/review/s2c/head_clay.png

/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m342_astra/review/s6/ladder_000.png

## 5. Where I disagree

I would drop the universal narrow-jaw, small-chin prescription. The older dwarf and goblin woman need their distinctive facial breadth. Eyelid construction, cheek transitions and mouth depth matter more.

I would also build a provisional game mesh alongside the detailed sculpture. Discovering that reduction destroys the expression after finishing the sculpture wastes time.

I reviewed saved pictures, geometry and maps without running Blender, bakes or the game. The agents are still revising these assets, and only the pirate's installed appearance was judged from existing in-game captures.