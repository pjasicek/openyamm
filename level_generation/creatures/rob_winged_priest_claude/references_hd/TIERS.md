# rob_winged_priest tiers (lane L1, 2026-12-10)

| Tier | Rows (MonList) | Maestro set | Robe and head | Back part |
|---|---|---|---|---|
| A | 690, 691 Apostle of Baa (Apostle A) | `xm1016` | periwinkle robe, moon-face emblem on the skirt, bald, white face with a black eye band | four flat silver crescents |
| B | 692, 695 Harbinger of Baa (Harbinger B); 694 Apostle of Baa (Harbinger A); 696 Prophet of Baa (Harbinger C) | `xm1017` | black robe, white skull on the chest, star-dotted sleeves, black bob hair, pale face | one silver crescent, two rods, two black banners with a white scalloped top and silver sunburst rings |
| C | 689 Ritualist of Baa (Ritualist B) | `xm1018` | indigo robe, gold sun-and-moon emblem, gold-starred sleeves, gold collar, tall gold headdress | one gold crescent, two rods, two navy star banners |

**Correction to MODELS_3D.md and the orchestrator brief:** the Ritualist row (689) does have its own sprite set,
`xm1018` (MonList "Ritualist B"); it is the Harbinger's cut in indigo and gold, not the Apostle's look. And the back
parts are not one shared crescent prop: the Apostle has four crescents; the Harbinger and Ritualist have one crescent
carrying two cloth banners. I generated all three tiers (`references_hd/`, `tier_b/`, `tier_c/`) so the orchestrator
can choose; dropping tier C costs nothing.

Tier decision: all three differ in outfit (emblems, sleeves, head), so each is its own paint on the shared mesh.
Geometry that differs per tier, for L5:
- head: A bald (the base Cleric's hair removed), B hair (the base hair fits), C a gold headdress over the hair: either
  per-tier head parts in their own regions that the other tiers hide, or B and C share the hair mesh and A gets a bald
  scalp part;
- back: A the four-crescent attachment (rigid, `prop_wings/` masters); B and C a crescent-and-banner part, one mesh
  for both with per-tier paint. The banners hang like cloth: a rigid attachment with a slight sway or a two-bone cloth
  strip; L5's call. No prop master set was asked for it; I can make one in batch 2.

Masters keep the base's cape and short mantle (painted in the robe cloth) and the boots' outline (painted as
sandals). Maestro's priests wear an ankle-length robe without a cape; the base's knee-length tunic over trousers reads
close enough once both are the same cloth.

## Coordinator decisions, review round 2 (2026-12-10)

- Banner length comes from the prop masters (`prop_banner_crescent/`, knee height as in Maestro), not from the body
  views. The body views no longer carry the back part: tiers B and C 00/01/02 are band-warped onto the base Cleric
  (`raw/band_warp/`) and conformed with the crescent, rods, banners and sun rings masked (`raw/conform_part_mask_*`).
- The crescent's FRONT face is embossed (as Maestro view 0, tier A and the B/C body 00/01 views); its back face is
  plain. The rods and the mounting block sit on the BACK face only: in `prop_banner_crescent/01_front.png` and
  `tier_c/01_front.png` the rods and the block are hidden where the crescent is in front of them (an edit by
  `l1_prop_hide_rods.py`, sources in `raw/prerodmask/`, record `rod_mask.json`); they still show above the crescent
  and across its open bowl. (Round 2; the block part is superseded by the next item.)
- Settled (coordinator, review round 3): nothing is repainted. L5 builds the prop with the embossed master face
  forward and the rods and the mounting block on the plain face, so `01_front.png` keeps the block as drawn (the
  rod-mask repaint beside it was put back from `raw/prerodmask/`, `l1_restore_box.py`). The thin finial-to-valance
  chains are cut in every prop view (`l1_chain_cut.py`, `chain_cut_*.json`, sources in `raw/prechain/`); L5 attaches
  the banners to the rods. L5 scales the rigid crescent to about 0.75 of the rod-tip span (horns rising beside the
  head, as Maestro's front view); the masters stay as drawn.
- Review round 3 (last fix pass, edits only): 03/04 of B and C band-warped and conformed like 00-02 with the back part
  masked (`l1_winged_bc_r4.sh`), C 03's far foot drawn from its near foot (`l1_far_foot.py`); 02 of B and C rebuilt
  on the base Cleric's folds (`l1_winged_r4_02.py`: starred sleeves to the wrist, the base fists, plain cape, C's
  mantle gold to the mantle edge); 00 right arm of B and C rebuilt the same way; B 00 silver flecks refilled
  (`l1_fleck_fill.py`). Before/after crops in `fixes_round3/`.
- Tier C cloth: robe, sleeves and cape in 00, 01, 03, 04 graded to the back view's indigo (hue 244, Maestro ~RGB
  33,26,81; `l1_grade_indigo.py`, `tier_c/grade_indigo.json`, sources in `tier_c/raw/pregrade/`).
