# rob_spider tiers (lane L1, 2026-12-10)

Tier A, Dread Spider (`xm1202`): these masters. Tiers B (Wolf Spider, `xm1203`: plain glossy black with a red mark under the abdomen) and C (Black Widow, `xm1204`: black with a shaggy hairy abdomen) have the same body and differ in pattern and surface: later edits of tier A's selected masters into `tier_b/` and `tier_c/`. The coordinator's call: Maestro's long arched legs make this an N (MM6's `mm6_spi1` has short legs). Lane L8 holds the project lease; L1 writes only `references_hd/`.

Read from each tier's `standing_views.png` (`rise_of_baa/work_l1/b3/spider.png`).

## Gate notes (lane L1, batch 3, 2026-12-10)

- Tiers B and C, RUN 1: Codex redrew the legs in its own layout (IoU against tier A's 00: B 0.92, C 0.85), and
  the one correction (run1c) drew the same layout again (B 0.89, C 0.88). An elastic conform cannot move thin legs.
- **Coordinator's decision (2026-12-10), for the modelling lane (L3):**
  - **B, Wolf Spider (xm1203): a colour ramp of tier A, with no masters.** Legs plain glossy black (no cream
    segments or bands), cephalothorax dark grey-black, abdomen smooth matte charcoal, slightly lighter on top, with a
    small dull red mark on its underside near the rear. No spots or stripes. tier_b/00_three_quarter.png (B's RUN 1
    draft) is a colour reference only, never a Meshy input.
  - **C, Black Widow (xm1204): a ramp of tier A plus the hairy abdomen as a region texture.** Legs and cephalothorax
    black, as B. The abdomen region takes the shaggy grey-black hair from tier_c/00_three_quarter.png (its abdomen
    lies where tier A's does; its legs do not), projected onto the abdomen region only. Hair stays inside the
    abdomen outline.
  - No more Codex runs for the spider; no RUN 2 for B or C.
- Drafts kept: B's correction in tier_b/raw/run1c_selection/, C's RUN 1 in tier_c/raw/selection1/.
- Tier A after reviews r1-r3 (2026-12-11, coordinator): 03_left had NINE legs; it is now 04_right mirrored (the old
  view in raw/rejected_9legs/). 02_back's abdomen was the inverse design (purple with cream rosettes); its two
  colours were swapped inside the abdomen outline (`l1_spider_fix.py`, shading kept as a brightness offset, the
  original in raw/pre_swap/), so every view has the cream ground with purple blotches. No other change: the
  reviewers' beaded-thorax note on 04 (and so 03) stays.
