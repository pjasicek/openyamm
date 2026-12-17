# ancient_vampire close-up review

Sheets judged: all 6 sheets of rob_ancient_vampire_a_installed (no prop, so no grip sheet), raw panels opened for the
head, hands, Death and Dead. Accepted departure not reported: Maestro xm1219's spiked fringed sleeves are not modelled
(README, coordinator 2026-12-11); the orange stripes painted on the sleeves stand in for them. Head, eyes, teeth,
ears, claws and the fingers are clean.

| # | Severity | Tier(s) | Sheet, panel | What | Likely cause | Fix |
|---|---|---|---|---|---|---|
| 1 | visible | A | body, front/back; feet, every panel; motion_misc, Walking and cloth | Flat near-black blotches on the robe skirt just above the hem (front left of centre, back right, both sides), read as holes or burn marks; the rest of the robe has large soft light/dark mottling | paint (Meshy shadow from the masters baked into the robe) | Lift the hem blotches to the robe value in the robe region (median fill or clone from the neighbouring cloth), then soften the mottling with the gentle grade **fixed (F5, 72a76afe). Replaced black patches with matching fabric on the robe. See fix_F5near2.** |
| 2 | minor | A | hands, L hand outer/back, R hand outer/back, both forearms right; motion_misc Walking | Small black triangular/square chips on the grey sleeves and upper arms, beside the orange stripes | paint | Fill the chips with the sleeve grey in the robe region |
| 3 | minor | A | hands, L hand outer (`raw/handL_outer.jpg`) | Blue-grey smear on the robe at the thigh | paint | Desaturate it to the robe grey |
| 4 | minor | A | head, back (`raw/head_back.jpg`) | Two small square outlines on the crown of the skull | UV (head chart seam / gutter) | Rerun `gutter_fill.py` on the head set and check the head chart padding there |
| 5 | minor | A | motion_misc, Dead right (`raw/dead_right.jpg`) | Lying on the back, the robe skirt stays a stiff raised tube with the hem a few cm off the floor, and a white ear tip pokes below the floor line by the head | clip (base Nosferatu Dead) | Lower the root/pelvis 3-5 cm in Dead and the last Death keys, or turn the head so the ear clears the floor |

AttackMelee (raise, lunge, claw at 0.333 s, recover), Walking and the cloth shots are clean: no arm through the body,
the robe follows the legs, no floor penetration while standing.
