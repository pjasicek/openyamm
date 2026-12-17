# Codex brief: per-tier head masters for the Outlaw of Baa (rob_outlaw_claude, R on the mm6_thf rebuild)

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_outlaw_claude/references_hd/head/` (tier
A), `head/tier_b/` and `head/tier_c/`. No builds, no Meshy. Use your built-in image generation tool. Requested by the
coordinator (2026-12-11, item 15): the 1K head texture set of each tier, painted on the base head's exact shape.

## Base (the shape authority)

The Outlaw is a retexture of the installed MM6 thief rebuild (`mm6_thf`). Its head set was made from
`level_generation/creatures/mm6_thf_rebuild_claude/references_head/`: `00_front.png`, `02_left.png` (faces IMAGE
LEFT), `03_back.png`, `04_right.png` (faces IMAGE RIGHT), 1254 x 1254 RGBA. The head there is a man's face with dark
brown hair and a moustache inside a deep pointed HOOD that falls to the shoulders; the back view shows the hood's
back and a little neck below it.

**That geometry stays: each new view is an EDIT of the base view of the same direction**: same canvas (1254 x 1254),
same scale, same position, every outline pixel kept (the hood's point, sides, opening and lower edge, the neck). Only
the surfaces change. The views are projected as paint onto the base head mesh, so paint outside the outline, or a
moved outline, paints the wrong place.

## Tiers (paint authority: the tier's accepted body masters, whose heads already show the look)

| Tier | Folder | Paint authority (body masters) | Maestro set |
|---|---|---|---|
| A, Outlaw (736) | `head/` | `references_hd/01_front.png`, `03_left.png` | `xm1208` |
| B, Cutthroat (737) | `head/tier_b/` | `references_hd/tier_b/01_front.png`, `03_left.png` | `xm1209` |
| C, Master Assassin (738) | `head/tier_c/` | `references_hd/tier_c/01_front.png`, `03_left.png` | `xm1210` |

Common to every tier: a **black cloth face mask** covers the nose, mouth, moustache and chin up to just under the eyes
(soft matte cloth with folds, a clean upper edge across the bridge of the nose, wrapping round under the jaw to the
hood); the moustache is hidden by the mask. Only the eyes, brows, forehead and the dark brown fringe of hair show in
the hood opening: stern narrowed grey-green eyes, natural light skin. Any neck the base shows below the hood is
wrapped in the same black cloth.

- **A**: the hood plain CHARCOAL grey wool (soft felted cloth, no stains, no pattern).
- **B**: the hood light warm GREY-TAUPE cloth with a fine woven diamond texture, as the B body master's hood.
- **C**: the hood BLACK wool, the mask black, the eyes in deeper shadow.

## Deliverables per tier (1254 x 1254, true transparent background, unresized returns)

| File | Edit of base | View |
|---|---|---|
| `01_front.png` | `00_front.png` | straight front |
| `02_back.png` | `03_back.png` | straight behind |
| `03_left.png` | `02_left.png` | 90-degree profile, facing IMAGE LEFT |
| `04_right.png` | `04_right.png` | 90-degree profile, facing IMAGE RIGHT |

Generate `01_front.png` first and use it as the paint authority for the other three. At most one corrective
regeneration per view; before selecting, compare each draft's alpha with the base view (Claude's gate needs an alpha
IoU of at least 0.95; Claude then conforms the alpha to the base). Keep each return's own alpha unchanged (do NOT
threshold, key, copy or rebuild alpha). Raw returns in the tier folder's `raw/`. Write `generation_runs.json` (id,
prompt, inputs with sha256, output, selected flag, reason, alpha IoU) and a contact sheet `selected_views_review.png`
per tier.

## Prompt content

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game character's head reference image (a face
inside a hood) with the colours and materials of a game unit, as a texture reference for that SAME 3D head. Keep every
outline exactly; only the surfaces change. Orthographic, even soft neutral studio light, no cast shadows, transparent
background, no text, semi-realistic game materials with sharp fine detail.

Do NOT: change the outline (no wider hood, no scarf ends, no collar); leave the moustache or mouth visible; add green
cloth, stains or patches from the base; add a body, shoulders or a background.
