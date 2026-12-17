# crusader close-up review

Tier `rob_crusader_a_installed` (one tier). Captured from the audit copy with the bound `mm6_kni_sword` added
(`viewer/AUDIT_COPY.json`). Every panel of the seven sheets was read; raw panels opened for arms back, R hand outer,
grip at Attack contact (sideA, sideB), attack right 5/8, body quarter and Dead (quarter, right). Heights in row 2 come
from skinning the installed GLB at Dead 0 s (`../brute_goblin/review_work/pose_heights.py`, read-only).

Not reported (accepted in the README): the black plume covering the back and reading as a braid; mesh, skin,
clips, sword and LODs kept from `mm6_kni` (so the curved, serrated sword with its long two-hand grip stays, although
Maestro's xm1063 holds a straight longsword with a gold guard); the gauntlet's finger curl sitting 3.8 cm off the
handle (coordinator ruling) and the thumb over the index.

| # | Severity | Tier(s) | Sheet, panel | What | Likely cause | Fix |
|---|---|---|---|---|---|---|
| 1 | visible | A | hands, both forearms back and left/right (raw `arms_back`); body, back | The tassets (hip plates) are much paler than the rest of the armour, flat and almost without engraving. Their lower edges have a soft white glow, and the upper right rear plate has a jagged light/dark border across it. From behind they read as a washed-out band | paint (region mask) | Region 1 "cuisses" (y 0.60-0.97, gain 2.0) cuts across the tassets, which hang around y 0.85-1.05. Exclude the tasset texels from region 1, or end it at the bottom of the tassets so they take the steel gain 1.15, then rerun `tier_regions.py` and `finalize_maps.py` **fixed (F2 and F5, c494a5a0). Separated the steel plates from the bright trim on the region map. See fix_F5final.** |
| 2 | visible | A | motion_misc, Death end and Dead (quarter, right) | The corpse rests on its back plate, and the legs are held stiffly off the floor: calves 12-14 cm up, boots 12-18 cm up (pelvis 4 cm). The body reads as a rigid plank with floating legs | clip (same in the base `mm6_kni` Dead, so the MM6 Knight has it too) | Re-key Dead and the last Death frames so the thighs, calves and heels drop onto the floor (bend the knees slightly, or rotate the pelvis), then rerun the floor gate on both clips **fixed (F2 and F5, c494a5a0). Feet at 0.23 cm and prop at 0.51 cm. No elbow or hand contact.** |
| 3 | minor | A | hands, R hand back and R hand outer (raw `handR_outer`) | Inside the flared gauntlet cuff, a hard-edged black band and a dark hole show at the wrist, with a magenta speck on the inner rim | paint | Fill the inner cuff faces with the dark steel of the cuff's outside (nearest-texel), not flat black |
| 4 | minor | A | grip, Attack contact sideB (raw); hands, R hand front | Black scribble marks on the right gauntlet's back and on the cuff: they look like engraving lines turned to ink stains | paint (`grade_steel.py` engraving detail) | Clamp the engraving detail on the gauntlet charts, or blur those charts' detail layer before grading |
| 5 | minor | A | feet, Standing front and right | The greaves' bottom edge over the sabatons is a ragged, frilled ring rather than a clean rim | mesh (base) | Smooth or straighten the greave's lowest ring of vertices (mesh only; no retexture needed) |

Clean otherwise: the head (horns, visor slit glow, plume join) has no tear or graft; the sword is rigid in the fist
at Standing, Walking, the Attack contact (0.854 s) and Hit, and nothing passes through the palm; the attack swing
arcs from the wrist and the blade never bends; the feet stay on the floor in Walking.
