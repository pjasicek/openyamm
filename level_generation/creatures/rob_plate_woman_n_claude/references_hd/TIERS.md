# rob_plate_woman_n tiers (lane L1, 2026-12-11, coordinator item 19)

- A: Veteran of Baa (718), Maestro `xm1055`, folder `references_hd/`
- B: Zealot of Baa (719), Maestro `xm1056`, folder `references_hd/tier_b/`
- C: Executioner of Baa (723), Maestro `xm1057`, folder `references_hd/tier_c/`

One body for all three (the coordinator's order): Maestro's three women share one slim figure, and the armour on the
torso, arms and legs is close-fitting, so it is paint on one mesh. Tier A's `00_three_quarter.png` is the Meshy model
input. Tiers B and C are EDITS of tier A's selected masters: the same body, pose and limbs; they differ in outfit
(their own masters, not colour ramps alone) in these places, which are separate parts on the mesh:

| Part | A Veteran | B Zealot | C Executioner |
|---|---|---|---|
| Helmet | open silver kettle helm, gold brim trim | none | closed silver helm, gold visor band (mouth and chin show) |
| Hair | long straight blond, under the helm | long straight grey-silver, bareheaded | hidden (none needed) |
| Pauldrons | large rounded silver, spiral engraving | very large scalloped blue plates | very large spiked silver, gold flames |
| Hip armour | short flared tasset skirt | none (long thigh tassets, low belt) | gold mail skirt and hip tassets |
| Sword (prop) | curved sabre | wavy flamberge, gold guard | long straight sword |

The hair is one long straight shape in A and B, so one hair part can carry both (blond and grey-silver paint). The
helmets, the three pauldron shapes, the hip armour and the swords are separate parts per tier. The swords are drawn in
the masters (the coordinator's order) as Maestro holds them, in the right hand, blade up, angled outward so the mesh
can separate them. Tier C's closed helm hides the face; A's and B's faces are on the 1K head views in `head/`,
`tier_b/head/` and `tier_c/head/` (front, left, back and right per tier, from the selected body masters).

Read from each tier's `standing_views.png` and `attack_front.png` in `rise_of_baa/native/xm1055`-`xm1057`.
