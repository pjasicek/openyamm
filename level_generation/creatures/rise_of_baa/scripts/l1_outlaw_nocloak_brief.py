#!/usr/bin/env python3
"""Lane L1, 2026-12-11 (coordinator item 20): brief for the Outlaw's tier A and B body masters WITHOUT the cloak
(user approved), an R retexture of L9's no-cloak base renders in rob_outlaw_claude/references_hd/nocloak_base/.
Writes references_hd/NOCLOAK_BRIEF.md. Tier designs read from rise_of_baa/native/xm1208 and xm1209 standing_views.png.
"""
from pathlib import Path

R = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd")

TEXT = """# Codex brief: the Outlaw's tier A and B masters without the cloak (`rob_outlaw`, coordinator item 20)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md`, 2026-12-11. The user approved dropping the long
cloak from tiers A (Outlaw 736, Maestro `xm1208`) and B (Cutthroat 737, Maestro `xm1209`), as Maestro shows them.
Tier C (Master Assassin) keeps the cloaked masters and is not touched. Kind R: a NEW PAINT on an existing 3D model's
exact geometry. Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_outlaw_claude/references_hd/nocloak_a/`
and `nocloak_b/`. Do not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- `references_hd/nocloak_base/` `00_three_quarter.png` ... `04_right.png`: lane L9's renders of the installed outlaw
  base body (`mm6_thf`) with the long cloak cut off; the hood {mantle_note} are kept. {base_note}
- **The base renders are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of the
  base render of the same view: same canvas, scale and position, same pose, every outline pixel kept (hood, mask,
  shoulders, arms, hands, vest, belt, hem, legs, boots). Only the surfaces change. The masters are projected as paint
  onto that mesh, so paint outside the outline, or an outline moved, paints the wrong place.
- Where the cloak was, the base shows the body: the back, the shoulders and the upper arms (the upper back renders
  BLACK: it had no paint under the cloak). Paint them from Maestro's rear views (views 3 and 4 of the sheet), never
  as cloak.
- The base's parts and what they become (their shapes stay): the hood and its short ragged mantle round the neck
  (hood cloth); the face with a goatee (the mask covers the nose, mouth and goatee); the long green shirt sleeves
  down to the wrists (tier A: bare skin; tier B: mail); the leather wrist cuffs (dark leather cuffs in both tiers);
  the studded leather tunic over the torso with its skirt below the belt (tier A: the vest; tier B: the jerkin above
  the belt and the mail skirt below it); the belt with a pouch and a dagger sheath on the hip (brown leather, no
  blade drawn); the black leggings; the short brown ankle boots with cuffs (they stay short boots: Maestro's tall
  boots are not drawn, the leggings run down to the boot cuffs).

## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Outlaw (736) | `xm1208` | `references_hd/nocloak_a/` |
| B | Cutthroat (737) | `xm1209` | `references_hd/nocloak_b/` |

## Runs (per tier)

- **RUN 1**: ONLY `00_three_quarter.png`, an edit of the base `00_three_quarter.png`. Stop after it, with the records.
- **RUN 2** (after Claude's gate): `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`, each an edit of the
  base render of the same name, with the selected tier 00 as the paint authority.
- At most ONE corrective regeneration per view; pick the draft whose alpha is closest to its base render.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude
  conforms the outline to the base afterwards).

## Inputs

RUN 1: 1. the base `nocloak_base/00_three_quarter.png` (**the image to edit: keep every outline pixel; repaint
only**); 2. the tier's `level_generation/creatures/rise_of_baa/native/<set>/standing_views.png`: Maestro's ORIGINAL
five-view sheet, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back.
Transparent PNG: the empty area (palette index 0) is background. **Outfit, colours, skin and materials authority**
(not shape). In view 0 the figure faces the camera, so ITS right hand is on the IMAGE LEFT; views 1-3 turn its RIGHT
side toward the camera. 3. the tier's earlier cloaked master `00_three_quarter.png` (`references_hd/` for A,
`references_hd/tier_b/` for B): the accepted paint of the hood, the black mask and eyes, the vest front, the belt,
the leggings and the boots, to keep (its cloak is NOT drawn).

RUN 2: 1.-4. the base renders `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` (each the image to edit for
the same-named output); 5. the selected tier `00_three_quarter.png` (paint authority); 6. the tier's
`standing_views.png` (views 3 and 4 for the back, shoulders and upper arms).

## Deliverables per tier (transparent background, the base renders' canvas, unresized returns)

`00_three_quarter.png`, `01_front.png` (the figure's RIGHT hand on the IMAGE LEFT), `02_back.png`, `03_left.png` (its
LEFT side, facing IMAGE LEFT), `04_right.png` (its RIGHT side, facing IMAGE RIGHT). Also `generation_runs.json` in the
tier folder (id, prompt, inputs with sha256, output path, selected flag, reason, alpha IoU against the base,
superseded runs) and, after RUN 2, a `selected_views_review.png`. Raw drafts in `raw/` of the tier folder.

## Prompt content (adapt per view and tier)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game character's reference image so that its
outfit takes the colours, patterns and materials of an existing game unit (the supplied original low-resolution
sprites), as a texture reference for that SAME 3D model. Keep every outline of the base image exactly. Only the
surfaces change. Transparent background, no floor, no shadow, no text, even soft neutral studio light, semi-realistic
game materials with sharp fine detail.

Both tiers: the hood keeps its shape; the face under it COVERED by a cloth mask over the nose and mouth (only the
eyes show); no cloak, no cape, no star patterns anywhere. Bare skin (arms, hands, the strip of face round the eyes)
is ONE warm TANNED tone, the same as the face's: a sun-tanned medium brown, never pale or grey.

Tier A, Outlaw (`xm1208`): the hood dark CHARCOAL cloth{mantle_a}; the mask and a neck scarf dark NAVY-blue cloth;
the body a SLEEVELESS dark charcoal-grey LEATHER VEST, buttoned down the front with small dark buttons, smooth seamed
leather on the back (one centre seam, shaped panels), its hem flaring over the hips; a black leather belt with small
pouches; the ARMS BARE from the shoulders down: muscular, tanned (the shoulders, deltoids, upper arms and the back of
the arms are skin, as Maestro's views 3 and 4 show; the base's sleeve shapes are painted as bare arms, no cloth);
the base's wrist cuffs dark leather bracers; hands bare and tanned; leggings glossy BLACK; the short boots brown
leather with folded cuffs and small gold buckles.

Tier B pauldrons: the base has no pauldron shape, so Maestro's rounded leather pauldrons are PAINTED on the shoulder
surface (brown leather caps with a stitched rim, inside the outline), not added as shapes.

Tier B, Cutthroat (`xm1209`): the hood light ash-GREY cloth{mantle_b}; the mask and a neck wrap BLACK cloth; the
body a brown QUILTED/studded leather JERKIN with large rounded brown leather pauldrons on the shoulders, crossed by
two black leather straps in an X over the chest AND over the back (Maestro's views 3 and 4); under it a grey-blue
MAIL shirt: its sleeves to the wrists and its skirt below the belt; a white cloth wrap round each upper arm; dark
leather wrist cuffs with a pale trim; a dark leather belt; hands bare and tanned; leggings glossy PURPLE; boots
brown leather with folded cuffs.

Do NOT: change any outline of the base image; draw a cloak, cape or anything hanging from the shoulders; draw a
weapon or held object; open or close the hands differently from the base; paint skin pale, grey or greenish; keep any
of the base's old colours (green, star patterns); crop the head or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base render (overlay at the same
scale); the tier's colours and materials as the mapping, the back, shoulders and upper arms from Maestro's views 3
and 4; tanned skin matching the face; true transparent background; for RUN 2, the same paint as the selected tier 00,
and the side views facing the stated direction.
"""


def main() -> None:
    import sys
    mantle = len(sys.argv) > 1 and sys.argv[1] == "mantle"
    text = TEXT.format(
        mantle_note="and its short shoulder mantle" if mantle else "and the mask",
        base_note="The short mantle round the shoulders is part of the hood." if mantle else "",
        mantle_a=", its short shoulder mantle the same charcoal cloth" if mantle else "",
        mantle_b=", its short shoulder mantle the same grey cloth" if mantle else "",
    )
    (R / "NOCLOAK_BRIEF.md").write_text(text)
    for t in ("nocloak_a", "nocloak_b"):
        (R / t / "raw").mkdir(parents=True, exist_ok=True)
    print(R / "NOCLOAK_BRIEF.md")


main()
