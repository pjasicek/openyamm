#!/usr/bin/env python3
"""Lane L1 batch 3: append the gate notes (what Claude changed after Codex, what remains) to each family's TIERS.md.
Idempotent: a family's block is replaced when it is already there.

    l1_b3_tier_notes.py
"""
from pathlib import Path

C = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures")
HEAD = "## Gate notes (lane L1, batch 3, 2026-12-10)"

NOTES = {
    "fallen_angel": """- 00: Codex's draft and its one correction stayed off the base pose (fitted IoU 0.81). Per the coordinator it was
  conformed to the base 00 (uniform fit, then `l1_angel_conform.sh`: elastic warp and texture copy), keeping the hair
  and the robe as drawn. Remains: about 1,300 px behind the right arm (x 802-846, y 377-439) are a texture-copy
  placeholder (a slight feather smear).
- 03 and 04 were drawn about 30 px off the base; uniform fit only (raw/prefit/). After it, the wings, arms and torso
  sit on the base outline. The remaining difference is the V change: the robe in place of the kilt and greaves, and
  the hair in place of the helmet crest. Full-outline IoU: 01 0.884, 02 0.874, 03 0.837, 04 0.804; the gate is not
  applicable to the robe and hair.""",
    "eye": """- A's 00 was an edit of C's 00 without stalks: the first draft was a front view. Its 01-04 are edits of C's 01-04
  without stalks; no fit (the tentacles differ from the base by design).
- The head-band IoU (rows 0-0.42) against C is 0.67-0.76. Most of the difference is the stalks that A lacks.""",
    "water_spirit": """- The first 00 drafts redrew and moved the body, shortened the tail and drew a tiny fluke (IoU 0.77-0.80). The one
  correction kept the pose but drew it about 3 % larger and shifted. Each tier's 00 was then fitted (rows below 0.35,
  raw/prefit/) and conformed to the gorgon's 00 (`l1_ws_conform.sh`). Kept as drawn: the band above 0.47 (head,
  fins, shoulders, arms) and the fluke. The lower-band IoU is now 0.89 for A, 0.86 for B and 0.84 for C; the rest is
  the fluke.
- A: a small step where the tail meets the fluke (about x 320, y 860).
- The first selections are in raw/selection1/.
- RUN 2 (01-04) was likewise drawn off the gorgon's outline (lower band 0.70-0.94). Each view was fitted and conformed
  the same way (`l1_ws_conform_views.sh`), keeping each view's fluke as drawn. Lower-band IoU after: A 0.90/0.96/
  0.92/0.94, B 0.88/0.80/0.77/0.80, C 0.89/0.82/0.84/0.85 (01/02/03/04). The rest is the fluke in place of the
  rattle.
- Remaining: A's fluke is drawn smaller in 03/04 than in 00. In C's 04 the strip under the tail is a texture-copy
  fill with a step where it meets the fluke. Each view has a small step where the conformed tail meets the kept
  fluke.""",
    "fire_elemental": """- RUN 2 got only the back: the image filter refused 01, 03 and 04 of the bare figure on both attempts each. RUN 2b
  gave the figure a fitted cover of cooled-lava CRUST plates (a bodice from the collarbones to the waist, a short
  skirt over the hips) and made all five views. This is a design change from Maestro's bare figure for the
  coordinator to confirm. The earlier 00 and 02 are in raw/selection1/.
- Tiers B and C paint the same crust: B as molten rock, C as blue stone with lightning cracks.""",
    "spider": """- Tiers B and C, RUN 1: Codex redrew the legs in its own layout (IoU against tier A's 00: B 0.92, C 0.85), and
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
  reviewers' beaded-thorax note on 04 (and so 03) stays.""",
    "dwarf": """- Tier C has no helmet: Maestro's white-haired dwarf. The fit over the whole figure scaled the body up by 1.02-1.05.
  It was redone on the rows below the horns (--kind v --v-from 0.2), and the body was conformed below that band
  (`l1_dwarf_c_fit.sh`). Body IoU is 0.97-0.98; with the head band, 0.94-0.95.""",
    "druid": """- Tier B 03: Codex returned the figure over a haze of low alpha across the whole canvas. `l1_dehaze.py` cleared
  alpha below 64 farther than 6 px from the figure. The original is in raw/prehaze/.""",
}


def main() -> None:
    for fam, text in NOTES.items():
        p = C / f"rob_{fam}_claude/references_hd/TIERS.md"
        body = p.read_text() if p.exists() else f"# rob_{fam} tiers\n"
        if HEAD in body:
            body = body[: body.index(HEAD)].rstrip() + "\n"
        p.write_text(body.rstrip() + "\n\n" + HEAD + "\n\n" + text + "\n")
        print(p)


main()
