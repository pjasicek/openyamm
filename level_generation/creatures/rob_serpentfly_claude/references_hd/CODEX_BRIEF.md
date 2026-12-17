# Codex brief: HD repaint masters for the Serpentfly, Venom and Plague Serpentfly (724-726) (`rob_serpentfly`)

Lane M2 of `level_generation/creatures/rise_of_baa/lanes/T2R_PLAN_20261212.md` (kind R, a retexture: a NEW PAINT on an
existing 3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_serpentfly_claude/references_hd/` (and its `tier_c/`). Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm9/models/mm9_dfly.glb`, sha256 `90e40e65e8c14e51bb92f7c6a3acaea6ca7c48b7507c222138cb4add100f6a69`. It equals
  `level_generation/creatures/mm9_dfly_claude/export/mm9_dfly.glb` (sha256 match, 2026-12-12).
- Base masters: `level_generation/creatures/mm9_dfly_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `2374fc96`, 01 `33f0b023`, 02 `6dcdffbb`, 03 `2b105074`, 04 `343e144a`).
  The installed model is the `mm9_dfly_claude` export (the user chose this base on 2026-12-10).
- The base masters show: a flying serpent hanging in an S curve under four dragonfly wings: blue-scaled back, pink-magenta belly scutes, a snake head with big glossy black eyes and a pink mouth with small teeth, a spike-tipped tail, and four purple-pink wings with dark oval spots.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1536 x 1024 landscape), same scale, same position, same pose, every outline
  pixel kept (head, ears, horns, wings and every wing tip, legs, toes, claws, tail). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place. Where Maestro's creature has a part the base lacks (or lacks one the base has), the base's outline
  wins: paint the base's parts, never add or remove a shape.

## Tiers

| Tier | Monster | Maestro set | Masters |
|---|---|---|---|
| A | Serpentfly (724) | `xm1028` | `references_hd/` |
| B | Venom Serpentfly (725) | `xm1029` | ramps on tier A's paint |
| C | Plague Serpentfly (726) | `xm1030` | `references_hd/tier_c/` |

- **A, Serpentfly (`xm1028`)**: masters. Leaf-green serpent, pale veined wings.
- **B, Venom Serpentfly (`xm1029`)**: colour only against A (dark crimson body, red head and spines, the same pale
  wings): ramps on A's paint.
- **C, Plague Serpentfly (`xm1030`)**: masters. Pattern differs: the body shades from green at the head to blue and
  violet at the tail (a gradient along the length, not a luminance ramp), and the wings are cyan with a broad dark
  teal band across each. A ramp on A's paint cannot make either.

Maestro's back spines are a part the base lacks: painted as a row of small scale points along the dorsal line, no
new geometry.

## Runs

- **RUN 1 (per mastered tier)**: ONLY that tier's `00_three_quarter.png`, an edit of the base `00_three_quarter.png`.
  Stop after it, with the records.
- **RUN 2 (per mastered tier, after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`,
  each an edit of the base master of the same name, with the selected tier 00 as the paint authority.
- At most ONE corrective regeneration per view. Before selecting, compare each draft's alpha mask with the base
  master of that view at the same canvas: Claude's gate (`rise_of_baa/scripts/outline_fit.py`) needs an alpha IoU of
  at least 0.95 (after at most one uniform scale and offset); pick the closer draft that has the tier's paint.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards).

## Inputs

RUN 1: 1. the base `00_three_quarter.png` (**the image to edit: keep every outline pixel; repaint only**); 2. the
tier's `level_generation/creatures/rise_of_baa/native/<set>/standing_views.png`: Maestro's ORIGINAL five-view sheet,
left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back. Transparent PNG: the empty
area (palette index 0) is background. **Colours, patterns, markings and materials authority** (not shape: his
creature has another pose and sometimes other parts).

RUN 2: 1.-4. the base masters `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` (each the image to edit for
the same-named output: keep every outline pixel; repaint only); 5. the selected tier `00_three_quarter.png` (paint
authority); 6. the tier's `standing_views.png`.

## Deliverables per mastered tier (transparent background, 1536 x 1024 landscape, unresized returns)

`00_three_quarter.png`, `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`: the same views as the base
masters of the same names, each facing exactly the way its base master faces. Also `generation_runs.json` in the tier
folder (id, prompt, inputs with sha256, output path, selected flag, reason, alpha IoU against the base, superseded
runs) and, after RUN 2, a `selected_views_review.png` contact sheet. Raw drafts in `raw/` of the tier folder.

## Prompt content (adapt per view and tier)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game creature's reference image so that its
skin, fur, feathers or scales take the colours, patterns and materials of an existing game monster (the supplied
original low-resolution sprites), as a texture reference for that SAME 3D model. Keep every outline of the base
image exactly: same body, same pose, same proportions, same head, wings, legs, claws and tail shapes. Only the
surfaces change. Transparent background, no floor, no shadow, no text, even soft neutral studio light (no dark
vignette, no coloured glow, no rim light), semi-realistic game materials with sharp fine detail.

Mapping for tier A, Serpentfly (724) (`xm1028`), folder `references_hd/`:

- Scales of the back and sides: LEAF-GREEN to olive-green serpent scales, finely mottled, darker along the
  spine; a row of small pale yellow-green scale points painted along the dorsal line (the spines Maestro draws).
- Belly scutes (the base's pink-magenta belly): pale yellow-green, with darker segment lines.
- Head: green like the back, darker brows; the big round eyes glossy dark green-black; the mouth inside red-pink, the
  teeth ivory.
- Tail spike: dark olive-green, pale tip.
- Wings (all four): clear PALE PINK-WHITE dragonfly membranes with a fine dense network of thin pink-grey veins
  (dragonfly venation), a thin darker leading-edge vein; NO dark spots, no purple.

Mapping for tier C, Plague Serpentfly (726) (`xm1030`), folder `references_hd/tier_c/`:

- Scales: a GRADIENT along the body: bright green at the head and neck, turning to deep BLUE around the middle
  of the S and to dark VIOLET-purple at the tail end; finely mottled serpent scales throughout.
- Belly scutes: green at the front, blue-green further down, darker segment lines.
- A row of small ORANGE-RED scale points painted along the dorsal line.
- Head: violet-purple with green on the jaw; big eyes glossy black with a violet sheen; mouth pink-red, teeth ivory.
- Tail spike: violet, pale tip.
- Wings (all four): bright CYAN-TURQUOISE membranes with fine dark veins, each crossed by one BROAD DARK TEAL band
  across its middle, pale icy tips; no spots, no purple.

Do NOT: change any outline of the base image; add or remove a horn, spike, ear, claw, toe, wing, head or tail;
keep any of the base's old colours or patterns where the mapping gives new ones; draw glow, sparks, haze or
particles outside the figure; draw a floor, shadow or background; crop any wing tip, claw or the tail.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, patterns and materials as the mapping and Maestro's sheet; counts of heads, legs, toes,
claws, wings and spikes as the base master; true transparent background; 1536 x 1024 landscape; for RUN 2, the same paint as the
selected tier 00, and each side view facing the way its base master faces.
