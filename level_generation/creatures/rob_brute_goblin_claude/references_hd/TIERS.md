# rob_brute_goblin tiers (lane L1, 2026-12-10)

- A: Brute Goblin (796), Maestro `xm1073`, folder `references_hd/`
- B: Raider Goblin (797), Maestro `xm1074`, folder `references_hd/tier_b/`

A and B differ in outfit (B a bronze helmet, bronze pauldrons and crossed chest straps): two master sets on the same mesh. The spiked flail is a prop: not drawn.

Read from each tier's `standing_views.png` beside the base masters (`rise_of_baa/work_l1/brute_goblin.png`-style sheets, l1_family_sheet.py).


## Open for lane L7 (coordinator, 2026-12-10)

Left as they are until L7 starts after the R pilot:
- Tier B feet disagree: 01/02 paint bare feet on the boot geometry, 03/04 (the corrective run) paint boots and spikes.
- The 00 views of tiers A and B no longer match their 01-04: 00 has bare feet and no spikes (the first mapping), 01-04 boots and spikes (the corrective mapping that keeps the base geometry).
- Conformed views (alpha = base alpha, conform_to_base.py, outline_fit.json): A 04 (the pauldron front rim and spikes dropped), B 03/04 (hair behind the back, pauldron front spikes dropped).
