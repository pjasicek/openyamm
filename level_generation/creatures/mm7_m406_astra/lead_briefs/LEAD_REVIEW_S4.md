# Lead review of stages 3b and 4 (2026-12-19)

Do this as **stage 4b, maps only**: no geometry, UV, weight, clip or LOD-cut changes; then re-export, rerun the private candidate runs and stop with `review/STAGE4B_REPORT.md`. No install:
the lead installs after this round.

## Accepted, keep it

In the game (`ingame/s4review/01-close.png`, the lead's 2× crop `review/inputs/cmp_s4_left.png`, `s4review_look`), compared with the old model:
- Body, arms, armholes, face and beard, coif and shirt mail, tabard cloth and the three dyes (red now reads as red), the white half, belt, helmet, sword grip. Face and mail at game distance.
- The far-level counts 4,998 / 2,020 / 1,202 and their faces, the clips, the binding values, the hem.

## Faults

1. **The plate steel is flat light-grey plastic in the game** (greaves, cuisses, sabatons, vambraces, gauntlet plates and finger scales: `s4review/01-close.png`, `cmp_s4_left.png` right half).
   Removing the cell pattern also removed all the variation. The steel is now one even light grey with no reflection, rim or darkening, and it reads as painted plastic beside the old model's
   steel (left half). The **helmet** in the same shot reads as metal: take it as the reference for material and spread.
   - Give the plates the helmet's metallic and roughness range and a base colour with **broad, low-frequency variation**: soft 3-10 cm light and dark areas, darker steel towards plate edges
     and gaps and in the recesses behind the knee cops, light rolled rims, a few long faint scratches and a little grey-brown grime in the lowest folds of the sabatons. Keep the fine-scale
     gate of stage 3b (no cells), and add a mid-scale one: base colour standard deviation on each plate chart at 8-16 % of its mean, at a 2-6 cm blur.
   - **Game gate** (`luma.py` crop `greave` and your interior greave boxes, all three tiers): Y 95-115, sd 10-18; the cuisse and vambrace the same within 10 %. Show a 2× crop of the legs
     and arms beside the old model and beside your stage 4 candidate.
2. **The knee cops are flat bright yellow** (Y 144-160, `cmp_s4_left.png`). They read as plastic. Brass in the morning light: a darker body (base colour value about 25-30 % lower than now),
   broad highlights from the dome, a dark ring in the rim's hollow, a lighter worn edge, and the studs and side wings the same. **Game gate:** knee Y 105-130, sd 15 or more, saturation
   0.55-0.70, hue 36-44°. The helmet rivets use the same brass.
3. Keep every other region's game values within 3 % of your stage 4 candidate (`ingame/s4review/surface.json`), and check LOD2 and LOD3: their area-averaged maps must take the new steel and
   brass means (within 3 %).

Report the table: old / stage 4 / stage 4b / target, for greave, cuisse, vambrace and knee per tier, plus the 2× crops.
