# fire_elemental close-up review

Reviewed every panel of the head, hands, feet, body, attack_strip and motion_misc sheets of rob_a/b/c and
rob_a/b/c_body, against xm1040-1042 and `rob_fire_elemental_claude/README.md`. Accepted there: the lava-crust bodice
and skirt, B and C reusing the woman's body, the pointed feet, and MM6's cage bones and clips kept. Open items in the
README: the plume tip leaving the cage top, and the palm roll. Crops in `review_work/`.

No blocker or visible faults. In the flame tiers, the cage hides almost all of the body: the woman reads only as dark
shards and pointed feet. This is how the N route was built, not a model fault.

Death and Dead are empty in every tier, with the flames gone too. The clips keep mm6_fie1's joint transforms byte for
byte, so this matches the base's burn-out. It is not a fault.

| # | Severity | Tier(s) | Sheet, panel | What | Likely cause | Fix |
|---|---|---|---|---|---|---|
| 1 | minor | A, B, C | body front, quarter, right; attack_strip; motion_misc Walking | The pointed feet poke out of the bottom of the cage as dark spikes in every clip. The README measures 269 mm against the base's 196. | clip | Pitch the hips or knees up a few degrees in the figure keys, or scale the cage's lower shell, so the toes stay inside it. |
| 2 | minor | A, B, C | body right; motion_misc Walking; attack_strip right | Confirms the README's open item: the plume tip pokes a few centimetres out of the top of the cage. | weights | Raise the Cage5 share near the tip to 1.0, or shorten the top 10 cm of the plume. |
| 3 | minor | A, B, C body tiers | head front, quarter, right (`review_work/b_hairline.png`) | The plume sits on the head like a hat. A flat, faceted shelf overhangs the forehead, with a red flap at each temple. | mesh | Smooth and sink the plume's lower rim into the scalp, and remove the temple flaps. |
| 4 | minor | A, B, C body tiers | hands both-forearms front; body front | A swelling on the inner side of the left elbow and forearm, which the right arm does not have. | weights | Even out the elbow weights between the left upper arm and forearm (mirror them from the right). |
| 5 | minor | A, B, C body tiers | feet stand front, right; walk right | Notches at the inner ankles, and flat strips with no texture on the inner calves where the fused legs were split and closed with fans. Hidden by the cage in play. | mesh, UV | Relax the fan caps to the leg's curvature, and paint them from the neighbouring crust. |
| 6 | minor | A, C body tiers | hands L/R hand front, outer, top | The fingertips fade to plain colour with no texture (A brown, C flat blue). | paint | Carry the skin pattern down the fingers in the paint. |

Hands have five fingers, and nothing passes through the body in Attack. The hands leave the cage in the Attack flare,
as on the base.
