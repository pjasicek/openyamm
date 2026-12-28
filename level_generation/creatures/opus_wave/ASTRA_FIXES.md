# What the Claude rounds fixed in Astra's MM6-MM8 creatures

One section per lead. Every rule names the log entry with cause, script, numbers and proof: `<model>_astra/CLAUDE_FIXES.md`, entry `F<n>`.

## Lead F: mm7_m470, mm7_m438, mm6_mer1, mm7_m430, mm8_m440 (December 2026)

G = ghoul mm7_m470, Z = zombie mm7_m438, M = merchant mm6_mer1, W = wight mm7_m430, O = ogre mm8_m440. `G9` is entry F9 in the ghoul's log.
State 27 December: all five installed on the user's word, committed 28 December.

### The ten faults that came back on nearly every model

1. **Clothes are paint on the skin or smooth tubes.** Edges get a band with thickness, folds start at a seam or a load, never from a sine (G1, G3, M6, Z4, W21).
2. **Limbs 10 to 25 % too thin or flat like boards.** Measure across the limb, front AND side, both sides of the body, limit 10 %, before any gear (G12, G31, Z10, M11, W14, O14, O51).
3. **The face is a mask on a column.** Enlarge the native head 40 times, list its marks, measure the outline at five heights, then model (M1, M2, Z35, W19, O36, O50).
4. **The blow is a wave or a poke.** Hand behind the shoulder in the wind-up, fastest at the hit, a path of its own after it (G8, G39, Z1, Z44, M45, W9, W31, O33).
5. **He looks past the victim.** Face at most 8 degrees off at the hit (G40, Z30, W30, O11).
6. **The corpse floats or lies on one point.** Lowest height of EVERY body part in the last frame, not one number for the whole (G82, Z54, Z79, M43, W17, W78).
7. **Hair is a slab, a tail or sausages.** One mass with uneven ends, rooted inside the skull, strands in the detailed mesh (G33, G51, M3, W20, W44).
8. **Relief lit upside down.** Bake two domes and a dent and look at them in the game before any other bake. Blender's NORMAL bake is already right: do not flip it (Z27, M48, G46).
9. **Colours judged in the viewer.** Too light by day, black in the dungeon. Set them in the game beside the sprite, by day and in the dungeon (G23, G78, Z32, M51, M85, W87, O38).
10. **One paint picture for many parts.** One part and one view per picture, at least 1,000 px per part (G21, Z23, M47).

### Shape

- Compare outlines at equal height from front, side and back; width and position are two checks (Z15, Z45, M38, W33, W55).
- Move the head joint first; never lift the shoulders to a head that sits too high (O1, W46).
- Measure on the finished body by rays, on the triangles that are drawn; no fixed ellipses (O6, O75).
- What shows in the outline is geometry, the rest is normal map; relief below the vertex spacing never goes into the mesh (Z22, M28, M63, W21).
- Skin under clothing goes on at least 8 to 10 mm inside the opening, with a ring of corners there (G49, Z20, O18, W53).
- A torn hem has air between its points: the lining ends above the cuts, or he stands on a plate (`mm7_m430_astra/review/final/merged_1.md`, 1).
- Things that hang need something that visibly holds them (G4, M25, M26).
- Hands before straps: own curl for each finger, thumb grips with its pad, claws rooted 5 mm deep (G18, G36, M24, O25).
- Look into every open end along its axis and from below; every opening ends in something dark (Z19, Z62, Z71, W47).

### Weights and cloth

- Layers that lie on each other share weights: lining with its cloth, dress with its skin, what is behind a hole with the edge of the hole (Z6, Z76, W37, W61, O54).
- A rigid plate has one weight set, and the skin below it follows the same bone (O8, O87). A stiff band gets a slow, even change (O26).
- Weight transfer by distance alone fails where two skins touch: compare normals too (O19).
- Weights shifted by eye cure one frame and break the next: solve them over all clips at once (Z56, M76).
- Test cloth with its faces against closed legs, not with joints or points alone (M15, M46).
- Short stiff skirts are solved from the leg outwards, long cloth hangs from the highest point under it (O29, M67).

### Clips

- Take trunk and arms from one whole donor. With a bare-handed donor set the weapon's direction yourself (G8, Z2, M14).
- Print the speed of hand and weapon per frame: smooth rise, one peak at the hit, no stop before it (M45, Z1, Z43).
- Print the spin of the upper arm: over 30 degrees per frame is a fault, however good the contacts are (W32, Z3).
- First and last frame equal Standing (G45, M19). Something still moves for 6 frames after an impact (G11).
- A hit moves in frame 1 and peaks by .15 s; if the weight leaves the feet he takes a step (W11, Z31, G42).
- A robe with nobody in it carries half of the gesture: compare the hem in the sprite's attack, hit and death frames before anything else (W89 to W98).
- Solve the resting pose of the corpse once and fade it in from the landing; offsets per frame fight each other (O85).
- Print the weapon's tip speed in the wind-up too: a whip across the back as fast as the blow makes it weightless (O86).
- Loose parts peak later than the body, the tip last (W10, W29).
- Contacts, floor and grip are tested between the keys, with the head turned to its limits, again after EVERY change of a clip (G9, G10, M35, M90, W27, W50).
- A thing taken or dropped: hand closed first, then it moves; it leaves with the speed of the hand (M68, Z48).

### Atlas and paint

- After the UV freeze change shape only in a last step that keeps the painted shape as a second file (Z68, G75).
- Print area and texels per part after every unwrap: a quarter of one body texture had never been seen (Z67). Linings at half scale (W3).
- Hidden or touching parts get their own paint set, in a pose in which one can look between them (M47, M49).
- Pictures get a ground colour the figure does not have; texels at the border of a set or patch are not paint (G25, W84, Z70, M87).
- Filters must know the charts; count what a filter removes (G65, G67, M88).
- Blood, mud and metal stay out of the recolour mask; look at every tier (Z29).
- No baked shadow from a part that moves against its neighbour (O43, O46).
- The inside of a sleeve is dark cloth in the colour of the look, not black: about 40 % of the outside at the rim, 10 to 15 % at the arm (W99).
- Dark wool and leather in dim rooms: `game/shaders/fs_model.sc` darkens dark texels of models more than sprites. Put the colour through that formula before tuning (M93). Not solved by paint.

### Far levels

- Reduce the calm form, bake from the rich one; torn sheets with meshoptimizer (Z50, Z5).
- A far level is a closed body with the wound painted on; thin things grow with distance (Z83).
- A cloth reduced to one layer is open from behind; count the see-through area from all sides, pictures did not show it (O91).
- Protect eyes, brows, teeth and claws before the reduction (O24).
- `check_glb.py` on every GLB before it goes to `ready/` (Z85).

### Gates that lied

- A corpse checked by its lowest point only (Z79). A distance filter that dropped "too far" results, that is the worst ones (Z77). A width measured with trim on the limb (G47).
- The sign of a distance at the edge of open cloth means nothing (W51). A gate must take its numbers from the clip script, not from a copy (M73).
- Prove each new test: push the club 50 mm into him and see that it reports (M32).
- A script with several processes without a thread limit loaded the whole PC to 140 (Z82).

## Lead E: mm8_m632, mm7_m302, mm7_m214, mm7_7m452, mm6_natf (December 2026)

K = dark dwarf mm8_m632, C = dwarf with club mm7_m302, E = elf archer mm7_m214, B = goblin with billhook mm7_7m452, N = cannibal woman mm6_natf. `C9` is entry F9 in the dwarf's log; natf's letters are kept (`N-Q9` is entry Q9).
Only what is not already in lead F's section. Many of its ten faults came back here too: masks for faces (E1, B13, N-F5), sausages for hair and fleece (K10, C10, C13, B29), limbs off by 10 % and more (K16, C17, E3, B11, B46), sleepy blows (K1, C2, B1).

### What three outside reviewers still found on "finished" models

Every one of these had passed all gates. Look for them before a review.

1. **An elbow or wrist that flips in one or two frames** (K48, B22). Contacts and gait gates do not see it: `opus_wave/forearm_turn.py`, over about 20 degrees per 1/60 s needs a look.
2. **A second blow on the way back.** The weapon rises through the victim's place during the recovery (B52). Plot the tip over the whole clip, not only to the hit.
3. **A closed fist that turns or slides on the shaft** (B53, K57). Measure the finger base in the weapon's own frame.
4. **A bow that does not bend while the string grows** (E49), a string through the fingers (E49), an arrow that flips in the hand (E50).
5. **The sole stays level and the ankle folds** (C55, B55); a standing foot slides in the fall (E51); the calf sinks into the thigh in the run (N-Q9). Legs carried over from an accepted model cured the gaits of C and N in one step.
6. **The hem folds up to the belt on the raised thigh** (B51, C60, K61). The upper rows follow the pelvis, the thigh moves only the lower ones.
7. **Skin through bracers and straps in a twist** (B47, E48). Same weights as the skin below, covered skin inset.
8. **The second half of a native clip is missing** (N-Q11, C58): compare every native frame of Hit and Death, not the first ones.
9. **A dark stain between the legs by day**, from normals, colour and occlusion together (E45). Take the maps away one at a time to find the source.
10. **Muscles modelled through cloth** (B44, B50). Softer paint alone is not enough at 5 m: shape and normal map too.

### Far levels: holes

`see_through.py` on LOD1 to LOD3 belongs to the gates; `check_glb.py` and the level board show nothing. Open levels had 1,100 to 17,300 rays, closed ones 0 to 440 (K62, C62, E54).

- Do not drop hidden faces before the reduction: closed pieces open and small ones starve (K62). Weld cloth and lining into one piece first; the free edge of the lining ends about 5 mm under the skin and moves with it (E54).
- Every piece gets its own share of triangles; open tubes get dark lids; what is still seen from behind gets a front-facing copy on the same corners and bones (K62, C62).
- The test cannot find air between two closed parts whose faces all point outward, such as the bands of a drawn bow (E55).
- Clothing never covers less on a far level: count skin where LOD0 has cloth (E54, B59).

### Paint

- Weave and normal map run in one direction across UV edges; a Z of broken weave on the seat was visible at 1 m (E52).
- One round of about 30 to 60 single-view pictures replaced a whole texture that the user had rejected (B39 to B45). Skin, hide, knit and boots each had their own pictures.
- Fur locks need strands painted along each lock and shaded roots, else they read as folded paper (N-Q2, N-Q16).

### Process

- One review pass, then High and Medium findings together with the far levels in one round; further passes found mostly Low points and cost hours.
- Give the reviewers a frozen `ready/`, let the worker go on in another folder, and start the merged list from the newest file, not from the reviewed one.
