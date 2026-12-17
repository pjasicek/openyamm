# troll close-up review

Project `rob_troll_claude` (R route on `mm7_m461`: base mesh, rig, clips and LOD0/LOD1 geometry unchanged; new UV
layout and one Meshy paint per tier). Maestro references `xm1250` (A, 742), `xm1251` (B, 743), `xm1252` (C, 744).
All 21 sheets read; raw panels opened for heads, hands, grips at Attack contact, shoulders, hips and Dead.
Crops used for judging are in `review_work/` (`crop.py`).

| # | Severity | Tier(s) | Sheet, panel | What | Likely cause | Fix |
|---|---|---|---|---|---|---|
| 1 | **visible** | C | `c_head` all four; `c_body` front, back, right; `c_attack_strip` 1.238 s quarter; `c_motion_misc` contact right cloth | The hair crest is painted with the brown lumpy skin texture instead of the black dreadlocks of the C masters and Maestro `xm1252`. Only the strands hanging down the back are black, so from behind a black patch sits inside brown hair. From the front the crest reads as skin-coloured spikes. | paint | Put every hair-card island in C's hair region in `scripts/tier_regions.json` with a near-black ramp (as B's), then recompose C and rebuild the far LOD maps **fixed (F5, 754052f0e3d0)**: the hair ramp's master sample took the brown face skin (rows 0.05-0.22, value up to 0.45), so it mapped the hair brown; master value capped at 0.27, every hair card added to the hair region whole (`islands`), and the crest's skin-painted patches recoloured black (`scripts/paint_fixes.py c`). Proof `fix_F5/rob_troll_c_candidate_{head,body}.jpg` |
| 2 | **visible** | A | `a_head` front, quarter, right (raw `head_front.jpg`, crop `review_work/a_face.png`); `a_body` front | The nose tip is painted flat cream, the colour of the horns and claws, with a hard edge. Maestro `xm1250` has a green nose. It shows in every front view. | paint | Refill the nose in `rob_a_final_basecolor` with the surrounding green skin, or mask it into the skin region, then recompose A **fixed (F5, 754052f0e3d0)**: the tan nose paint fell into A's hair region (hue 0-48 above y 1.28) and its ramp made it cream; recoloured green by luminance-quantile matching to the skin round it (`scripts/paint_fixes.py a`), so it now joins the skin region. Proof `fix_F5/rob_troll_a_candidate_head.jpg` |
| 3 | minor | A, B, C | `*_head` right and quarter (raw `head_right.jpg`) | Besides the two forehead horns, 3 to 4 more bone spikes stick out of the hair on each side, plus one low on the neck behind the ear (A shows it as a flat pale almond, B as a white spike). Maestro has only two horns. On C, the rear spike is half painted with skin. | mesh (base m461 geometry, kept by the R route) | Paint the extra spikes as hair through the region mask and keep the two front horns, or delete those spikes from every LOD |
| 4 | minor | B | `b_head` front and quarter (raw `head_quarter.jpg`, `head_front.jpg`) | Broken pale yellow-cream blotches along the collarbones and neck, plus cream flecks at the hairline. They look like left-over paint of Maestro B's neck cord, smeared onto the skin. | paint | Mask the blotches into the skin region (or clone skin over them) in `rob_b_final_basecolor` and recompose B |
| 5 | minor | C | `c_hands` both forearms right (raw `arms_right.jpg`, crop `review_work/c_hip_patch.png`); `c_grip` Attack contact distal (crop `review_work/c_hip_rod.png`) | A blurry block of tiger-pelt paint sits on the right hip skin below the belt, with a hard vertical seam edge. At Attack contact more pelt paint spreads over the upper thigh. | paint / UV | Assign the hip and upper-thigh skin islands to the skin region in `tier_regions.json` and recompose C |
| 6 | minor | A, B, C | `*_head` back and right; `*_body` back | The hair cards carry a cracked bark or scale pattern (A a walnut-shell net, B and C a speckle), not strands. Seen from behind, the crest reads as a pine cone. | paint | Give the hair region a strand-direction texture (noise along the card length under the ramp) instead of Meshy's cell pattern |
| 7 | minor | A, B, C | `*_motion_misc` Attack 1.110 s contact right cloth; `*_attack_strip` 1.238 s right | The side flaps of the loincloth stand straight out from the hips like stiff blades during the swing. | weights (base) | Blend the flap tips' weights toward pelvis and thigh so they hang |
| 8 | minor | A, B, C | `*_motion_misc` Death end and Dead, quarter and right | The troll lies on its back with both thighs raised about 45 degrees and both feet up in the air. The mesh holds together, but the pose reads as a bug on its back. The club lies along the body. | clip (base) | Lower the legs in the last Death keys and in Dead so the heels rest on the floor |

## Checked and not reported

- **Grip (all tiers, all 16 grip panels):** the fist closes round the bone shaft at Standing, Walk2, Attack contact and
  Hit, the claws wrap the handle and nothing passes through the palm. The knob end sits below the little finger and
  the meat end points up, as in Maestro's frames; no club floats. This matches the grip fix in the README (fist_v3).
  The audit copy attaches `mm7_m461_club.glb`; the shipped `export/rob_troll_club.glb` is an unchanged copy.
- **Swing:** the club swings with the forearm (contact distal and axial: club in line with the arm). There is no
  bend at the wrist, and the club does not pass through the body at the sampled times.
- **Hands and feet:** three clawed fingers and a thumb on each hand, the base's design. No stray digits, no cuff or
  ring at the wrists. Feet sit on the floor at Standing, and the back foot lifts cleanly in Walk2.
- **White edges** along the shoulder tops and the forearm undersides (seen in arms_back, arms_left, grip contact
  sideB) are grazing light from the viewer, not paint: the club's edge lights up the same way, and the same shoulder
  tops show their normal skin from the front in the head shots.
- **README open items, not reported again:** B's bronze plates read as a thin belt band (Maestro has a wide plate
  skirt), and C's skulls are a thin, smeared band on the belt (stretched at the sides, `c_hip_patch.png`).
- **Hair hanging down the back** (all tiers) is the base's geometry; Maestro's hair is a short bob. This is part of
  the R route, which keeps the base mesh.
