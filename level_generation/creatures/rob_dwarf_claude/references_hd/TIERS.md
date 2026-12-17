# rob_dwarf tiers (lane L1, 2026-12-10)

- A: Dwarf Brute (715), Maestro `xm1031`, folder `references_hd/`
- B: Dwarf Raider (716), Maestro `xm1032`, folder `references_hd/tier_b/`
- C: Dwarf Warleader (717), Maestro `xm1033`, folder `references_hd/tier_c/`

The three sets differ in outfit (A horned steel helm and leather; B a dark horned helm, bare chest and tartan kilt; C bareheaded, white hair, red-and-gold padded armour and a mail skirt): three master sets on the same mesh. C has no helmet: the helmet dome becomes white hair and the horns and spike are not drawn (removed from the mesh for C or hidden; the outline's one allowed change). The hammers and axes are props.

Read from each tier's `standing_views.png` beside the base masters (`rise_of_baa/work_l1/dwarf.png`-style sheets, l1_family_sheet.py).

## Gate notes (lane L1, batch 3, 2026-12-10)

- Tier C has no helmet: Maestro's white-haired dwarf. The fit over the whole figure scaled the body up by 1.02-1.05.
  It was redone on the rows below the horns (--kind v --v-from 0.2), and the body was conformed below that band
  (`l1_dwarf_c_fit.sh`). Body IoU is 0.97-0.98; with the head band, 0.94-0.95.
