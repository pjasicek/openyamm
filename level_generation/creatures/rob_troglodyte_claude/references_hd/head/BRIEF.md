# Codex brief: per-tier head masters for the Troglodyte of Baa (rob_troglodyte_claude, R on mm9_troglodyte)

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_troglodyte_claude/references_hd/head/`
(tier A), `head/tier_b/` and `head/tier_c/`. No builds, no Meshy. Use your built-in image generation tool. Requested
by the coordinator (2026-12-11, item 15): the head texture set of each tier, painted on the base head's exact shape.

## Base (the shape authority)

The Troglodyte is a retexture of the installed MM9 troglodyte (`mm9_troglodyte_claude`). Its head is its own model,
painted with the MOUTH WIDE OPEN, from `level_generation/creatures/mm9_troglodyte_claude/references_head/`:
`01_front_clean.png`, `02_left_clean.png` (faces IMAGE LEFT), `03_back_clean.png`, `04_right_clean.png` (faces IMAGE
RIGHT), 1254 x 1254 RGBA: a broad frog-like reptile head, the jaws open with a red mouth lining, a dark throat, a red
tongue and rows of yellowed peg teeth, small eyes on top at the sides.

**That geometry stays: each new view is an EDIT of the base view of the same direction**: same canvas (1254 x 1254),
same scale, same position, every outline pixel kept (skull, jaws, gape, teeth, eyes, neck cut). Only the surfaces
change. The views are projected as paint onto the base head mesh, so paint outside the outline, or a moved outline,
paints the wrong place. The mouth stays OPEN exactly as the base shows it.

## Tiers (paint authority: the tier's accepted body masters, whose heads show the skin)

| Tier | Folder | Paint authority (body masters) | Maestro set |
|---|---|---|---|
| A, Troglodyte of Baa (730) | `head/` | `references_hd/01_front.png`, `03_left.png` | `xm1214` |
| B, Infernal Troglodyte (731) | `head/tier_b/` | `references_hd/tier_b/01_front.png`, `03_left.png` | `xm1215` |
| C, Plague Troglodyte (732) | `head/tier_c/` | `references_hd/tier_c/01_front.png`, `03_left.png` | `xm1216` |

Common to every tier: glossy wet reptile skin with fine pebbled scales, NO dark leopard spots (the base's black spots
go); the mouth lining, tongue and throat red as the base, the teeth yellowed ivory as the base; the eyes red-orange
with a dark slit pupil and a pale rim, as the body masters' heads show.

- **A**: glossy GRASS GREEN skull, cheeks and jaws, the underside of the lower jaw and the throat pale yellow-green.
- **B**: deeper FOREST GREEN skin with bright LIME GREEN stripes running across the top of the head and down the back
  of the neck (the B body master's back stripes continued), the jaw underside olive green.
- **C**: the top of the skull bright YELLOW with soft green mottles, a VIOLET-PURPLE band where the yellow meets the
  sides, the sides of the head, the jaws and the throat bright CYAN-BLUE, as the C body master.

## Deliverables per tier (1254 x 1254, true transparent background, unresized returns)

| File | Edit of base | View |
|---|---|---|
| `01_front.png` | `01_front_clean.png` | straight front |
| `02_back.png` | `03_back_clean.png` | straight behind |
| `03_left.png` | `02_left_clean.png` | 90-degree profile, facing IMAGE LEFT |
| `04_right.png` | `04_right_clean.png` | 90-degree profile, facing IMAGE RIGHT |

Generate `01_front.png` first and use it as the paint authority for the other three. At most one corrective
regeneration per view; before selecting, compare each draft's alpha with the base view (Claude's gate needs an alpha
IoU of at least 0.95; Claude then conforms the alpha to the base). Keep each return's own alpha unchanged (do NOT
threshold, key, copy or rebuild alpha). Raw returns in the tier folder's `raw/`. Write `generation_runs.json` (id,
prompt, inputs with sha256, output, selected flag, reason, alpha IoU) and a contact sheet `selected_views_review.png`
per tier.

## Prompt content

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game creature's head reference image (a reptile
head with its jaws open) with the skin colours of a game unit, as a texture reference for that SAME 3D head. Keep
every outline exactly; only the surfaces change. Orthographic, even soft neutral studio light, no cast shadows,
transparent background, no text, semi-realistic game materials with sharp fine detail.

Do NOT: close or change the mouth; change the outline; keep the base's black spots; add horns, spikes, a body or a
background.
