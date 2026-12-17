# Codex brief: per-tier head masters for the Soldier of Baa (rob_soldier_claude, R on the mm6_gua mesh)

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_soldier_claude/references_hd/head/` (tier
A), `head/tier_b/` and `head/tier_c/`. No builds, no Meshy. Use your built-in image generation tool. Requested by the
coordinator (2026-12-11): the 1K head texture set of each tier, painted on the base head's exact shape.

## Base (the shape authority)

The Soldier is a retexture of the installed MM6 guard (`mm6_gua`). Its head set was made from
`level_generation/creatures/mm6_gua_rebuild_claude/references_head/`: `00_front.png`, `02_left.png` (faces IMAGE
LEFT), `03_back.png`, `04_right.png` (faces IMAGE RIGHT), 1254 x 1254 RGBA. The head there is a rounded segmented
helmet with a riveted brim band and a nose guard, over a mail hood (coif) that covers the face below the eyes and
falls to a flat cut at the neck; only the eyes and the bridge of the nose are open.

**That geometry stays: each new view is an EDIT of the base view of the same direction**: same canvas (1254 x 1254),
same scale, same position, every outline pixel kept (dome, brim, nose guard, the coif's sides and bottom cut, the eye
opening). Only the surfaces change. The views are projected as paint onto the base head mesh, so paint outside the
outline, or a moved outline, paints the wrong place.

## Tiers (paint authority: the tier's accepted body masters, whose heads already show the look)

| Tier | Folder | Paint authority (body masters) | Maestro set |
|---|---|---|---|
| A, Soldier of Baa (703) | `head/` | `references_hd/01_front.png`, `00_three_quarter.png` | `xm1205` |
| B, Guard of Baa (704) | `head/tier_b/` | `references_hd/tier_b/01_front.png`, `00_three_quarter.png` | `xm1206` |
| C, Lieutenant of Baa (705) | `head/tier_c/` | `references_hd/tier_c/01_front.png`, `00_three_quarter.png` | `xm1207` |

- **A**: a plain polished STEEL cap (the dome and brim: bright steel, a few steel rivets on the brim, the nose guard
  steel) over a QUILTED padded coif of grey-white linen (the base's mail hood painted as diamond-quilted cloth with
  stitched seams). The face is as open as the base shape allows: the eyes and the bridge of the nose, natural skin,
  brown eyes.
- **B**: its own helmet look painted on the dome: bright STEEL with raised riveted bands (front-to-back and side
  bands, steel rivets), a riveted brim and a steel nose guard; the coif bright STEEL MAIL (fine round rings, silver
  grey). Eyes and the bridge of the nose open as A.
- **C**: the closed BLACK VISOR look: the dome and brim blackened steel with dark iron rivets and the nose guard
  black; the coif painted as overlapping BLACK STEEL lames (narrow horizontal plates with dark rivets) so the lower
  face reads as a closed visor; the eye opening in deep shadow (the eyes barely visible, a dark slit look).

## Deliverables per tier (1254 x 1254, true transparent background, unresized returns)

| File | Edit of base | View |
|---|---|---|
| `01_front.png` | `00_front.png` | straight front |
| `02_back.png` | `03_back.png` | straight behind |
| `03_left.png` | `02_left.png` | 90-degree profile, facing IMAGE LEFT |
| `04_right.png` | `04_right.png` | 90-degree profile, facing IMAGE RIGHT |

Generate `01_front.png` first and use it as the paint authority for the other three. At most one corrective
regeneration per view; before selecting, compare each draft's alpha with the base view (Claude's gate needs an alpha
IoU of at least 0.95). Keep each return's own alpha unchanged (do NOT threshold, key, copy or rebuild alpha). Raw
returns in the tier folder's `raw/`. Write `generation_runs.json` (id, prompt, inputs with sha256, output, selected
flag, reason, alpha IoU) and a contact sheet `selected_views_review.png` per tier.

## Prompt content

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game character's head reference image (a helmet
over a hood) with the colours and materials of a game unit, as a texture reference for that SAME 3D head. Keep every
outline exactly; only the surfaces change. Orthographic, even soft neutral studio light, no cast shadows, transparent
background, no text, semi-realistic game materials with sharp fine detail.

Do NOT: change the outline (no new crest, plume, visor shape, cheek plates or brim width); open more of the face than
the base; keep the base's copper mail, bronze bands or bronze rivets; add a body, shoulders or a background.
