# gorgon close-up review

Sheets judged: all 7 sheets of rob_gorgon_a/_b/_c_installed, raw panels opened full size for the grip, head and
hands shots. Bow, arrow, mesh, skin and clips are shared by the three tiers, so mesh/prop/clip findings apply to all
three. Accepted departures not reported: B's gold bra/scale cuirass (orchestrator), C's fishnet sleeves (Maestro
xm1102 has them), C's bra covering only the front of the cups (Maestro's does the same).

Capture lane note "gorgon A: the bowstring cuts through the left wrist": **confirmed, with a correction**. At Standing,
Walking mid and Hit mid the string lies on the body side of the wrist just past the cuff, touching the skin and the
cuff (visible across the wrist from sideA, hidden behind it from sideB), not inside it. At the Attack contact (1.0 s)
it goes into the heel of the hand: in `raw/grip_Bow_L_contact_sideA.jpg` the string disappears into the back of the
hand at the wrist crease and reappears about 1.5 cm lower. Same on B and C (same bow and hand pose).

| # | Severity | Tier(s) | Sheet, panel | What | Likely cause | Fix |
|---|---|---|---|---|---|---|
| 1 | visible, **fixed (F1, export 65a13fe03dce: bow canted 10 deg about the riser, fist re-solved, arrow carried; string clearance Attack 0.06 -> 1.25 cm, Standing 1.14 -> 2.06; proof fix_F1/)** | A, B, C | grip, Attack 1.000s contact sideA (also Standing/Walking/Hit sideA) | Bowstring runs through the heel of the left hand at the Attack contact and rests on the wrist skin/cuff at Standing, Walking and Hit; at bow-at-chest distance the string visibly crosses the wrist instead of passing beside it | prop binding | Rotate the Bow socket a few degrees about the riser axis (string side away from the wrist) or move the riser 1-1.5 cm toward the fingers in `fist_solve_rob.py --place`, so the string clears the wrist by about 1 cm in every held frame; add a string-to-hand clearance check to `grip_audit_gate.py` |
| 2 | minor | A, B, C | hands, R hand top | Right hand on the belly: thumb and index tip sink into the belt (A/C the gem or orange discs show over the fingertip) | mesh (base pose) | Lift the right hand's finger curl 1-2 cm off the belt in the Standing pose, or accept as base |
| 3 | minor | A | head, quarter and right; hands, both forearms right | Tan/brown streak painted across the white bra cups where a snake lock lies over them (left cup in quarter view, right cup side in the right view) | paint | Mask the bra region and fill the streak from the surrounding white shell pattern before the ramps |
| 4 | minor | A | hands, both forearms left (`raw/arms_left.jpg`) | White blotch on the skin at the side of the chest below the arm, bra paint off the cup | paint | Repaint the blotch with skin in the region mask |
| 5 | minor | B | head, quarter and right (`raw/head_right.jpg`, `raw/head_quarter.jpg`) | Gold flecks and flame-shaped gold patches on the skin of the shoulder, side and back of the torso, not part of the bra or straps | paint | Clear gold from skin regions in the region mask (keep only bra, collar, cuffs) |
| 6 | minor | B | hands, both forearms front, R hand front, L hand front/outer; grip sideB | Gold specks on fingertips and a finger joint (read as paint, not rings) | paint | Recolour hand-region pixels above the gold threshold to skin |
| 7 | minor | C | head, right (`raw/head_right.jpg`); hands, R hand back/outer, both forearms left | Grey snake-lock colour streak down the side of the breast and dark smudges on the upper arm; orange belt discs smeared and blurred at the sides and back of the hips | paint | Fill the side-breast streak with skin; redraw the side/back belt discs from the front ones (or mask them to the scale colour) |
| 8 | minor | A, B, C | feet, Standing/Walking front; body front | Soft white haze on the upper right edge of the belly plates, same spot on every tier | paint or AO (shared spot suggests `textures/tp_ao_2k.png` or a normal fault) | Check the AO map and the normals there; if it is in the base colour, grade it down to the neighbouring plate border |
| 9 | minor | A, B, C | head, right | Several snake-lock heads end in squared, chopped-off stubs (look like cut rods from the side) | mesh (base) | Accept as base, or round the stub ends if the head locks are ever touched |

Motion: Attack draw and release, Walking, Death (bow thrown, hand opens), Dead and the tail shots are clean on all tiers;
no floor penetration seen.
