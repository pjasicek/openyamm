# Codex brief: HD retexture masters for the Corrupted Elf, Marksman and Sharpshooter (709-711) (`rob_corrupted_elf`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind R, a retexture: a NEW PAINT on an existing
3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_corrupted_elf_claude/references_hd/` (and its `tier_b/`) (and its `tier_c/`). Do
not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm7/models/mm7_m154.glb`, sha256 `4653dd76b8827204c590de13f1e433c3c413a37993e5d2ce81458bf48869bc84`. It equals
  `level_generation/creatures/lod_repair_claude/export/mm7_m154.glb` (sha256 match, 2026-12-10).
- Base masters: `level_generation/creatures/mm7_m154_claude/references_hd/` `00_three_quarter.png` … `04_right.png` (sha256 00 `0c7477d5`, 01 `04ca9d81`, 02 `0cb17b3d`, 03 `f50d8858`, 04 `55c3a0b1`).
  The export is the LOD repair of the `mm7_m154_claude` mesh (the Crossbowman's base too).
- The base: a dark-skinned archer: a steel helmet with two small horns over a mail coif, a gold gorget, steel pauldrons, mail sleeves, a green tunic with a white tree emblem, a brown leather strap across the chest, a belt, gold gauntlets, tall tan leather boots, a quiver of arrows on the back.
- **The base masters are "the exact body, pose and silhouette: keep; repaint only".** Each new master is an EDIT of
  the base master of the same view: same canvas (1024 x 1536 portrait), same scale, same position, same pose, every outline
  pixel kept (head, hair, collar, shoulders, sleeves, hands, belt, hem, legs, feet). Only the surfaces change. The
  masters are projected as paint onto that mesh, so paint outside the outline or an outline moved by 20 px paints the
  wrong place.

## Tiers

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Corrupted Elf (709) | `xm1049` | `references_hd/` |
| B | Corrupted Marksman (710) | `xm1050` | `references_hd/tier_b/` |
| C | Corrupted Sharpshooter (711) | `xm1051` | `references_hd/tier_c/` |

The three sets differ in outfit (A green tunic and bare head; B a crimson hood, breastplate and mail; C a dark green hood and leather coat): three master sets on the same mesh. The pointed ears belong to the head set (ORCHESTRATOR.md §5). C's ankle-long cloak lies outside the base outline: a separate part, not drawn. The bows are props; the quiver on the back stays (it is mesh).

## Runs

- **RUN 1 (per tier)**: ONLY that tier's `00_three_quarter.png`, an edit of the base `00_three_quarter.png`. Stop
  after it, with the records.
- **RUN 2 (per tier, after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`, each an
  edit of the base master of the same name, with the selected tier 00 as the paint authority.
- At most ONE corrective regeneration per view. Before selecting, compare each draft's alpha mask with the base
  master of that view at the same canvas: Claude's gate (`rise_of_baa/scripts/outline_fit.py`) needs an alpha IoU of
  at least 0.95 for 01-04 (after at most one uniform scale and offset); pick the closer draft.
- Keep each image generation return's own alpha unchanged: do NOT threshold, key, copy or rebuild alpha (Claude zeroes
  the RGB under alpha 0 afterwards).

## Inputs

RUN 1 (tier X): 1. the base `00_three_quarter.png` (**the image to edit: keep every outline pixel; repaint only**);
2. the tier's `level_generation/creatures/rise_of_baa/native/<set>/standing_views.png`: Maestro's ORIGINAL five-view
sheet, left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back. Transparent PNG: the
empty area (palette index 0) is background. **Outfit, colours, face and materials authority** (not shape: the figure
has another pose and cut and may hold a weapon). In view 0 the figure faces the camera, so ITS right hand is on the IMAGE
LEFT; views 1-3 turn its RIGHT side toward the camera.

RUN 2 (tier X): 1.-4. the base masters `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` (each the image to
edit for the same-named output: keep every outline pixel; repaint only); 5. the selected tier `00_three_quarter.png`
(paint authority); 6. the tier's `standing_views.png`.

## Deliverables per tier (transparent background, 1024 x 1536 portrait, unresized returns)

`00_three_quarter.png`, `01_front.png` (the figure's RIGHT hand on the IMAGE LEFT), `02_back.png`, `03_left.png` (its LEFT side,
facing IMAGE LEFT), `04_right.png` (its RIGHT side, facing IMAGE RIGHT): the same views as the base masters of the same
names. Also `generation_runs.json` in the tier folder (id, prompt, inputs with sha256, output path, selected flag,
reason, alpha IoU against the base, superseded runs) and, after RUN 2, a `selected_views_review.png` contact sheet.
Raw drafts in `raw/` of the tier folder.

## Prompt content (adapt per view and tier)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game character's reference image so that its
outfit takes the colours, patterns and materials of an existing game unit (the supplied original low-resolution
sprites), as a texture reference for that SAME 3D model. Keep every outline of the base image exactly: same body, same
pose, same proportions, same head, collar, sleeves, hem, legs and feet shapes. Only the surfaces change. Transparent
background, no floor, no shadow, no text, even soft neutral studio light (no dark vignette, no coloured glow),
semi-realistic game materials with sharp fine detail.

Mapping of the base's parts to the new outfit:

All tiers: an ELF with fair skin and a narrow face; the quiver on the back stays a brown leather
quiver with arrows; the chest strap brown leather. The helmet's two small horns are painted in the colour of what
covers the head (hair or hood), not as horns.

Tier A, Corrupted Elf (`xm1049`): NO helmet: the helmet and coif become his BLOND hair, combed back and tied, down to
the neck; the gorget and pauldrons a dark BROWN leather shoulder mantle with a yellow trim line; the tunic GREEN with a
bright yellow trim at the sleeve ends and hem, a brown belt with a square buckle; the mail sleeves short green sleeves
to mid upper arm, then bare skin; the gauntlets long RED-BROWN leather gloves to the elbow; legs red-brown leggings;
boots brown leather.

Tier B, Corrupted Marksman (`xm1050`): the helmet and coif a CRIMSON hood with a gold paisley pattern; the gorget and
pauldrons polished STEEL with the hood's crimson short cape over the shoulders behind; the tunic a polished steel
breastplate over a grey CHAINMAIL tunic with a pale green hem trim; the sleeves short grey mail, then bare arms;
gauntlets brown leather gloves; legs WHITE; small blue knee pads; boots tan leather with gold trim.

Tier C, Corrupted Sharpshooter (`xm1051`): the helmet and coif a DARK GREEN hood (his face shadowed under it); the
gorget and pauldrons the dark green cloak's shoulders; the tunic a dark red-brown LEATHER long coat with buckles down
the front; sleeves dark brown leather; gauntlets black gloves; legs dark green; boots dark brown.

Do NOT: change any outline of the base image (except where the mapping says so); draw a weapon, shield, staff or held
object; open or close the hands differently from the base; add capes, pouches, armour pieces or hair that the
mapping does not list; keep any of the base's old colours or emblems; paint scale, pebble or reptile texture on skin;
crop the head or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (overlay at the same
scale); the tier's colours, emblems and materials as the mapping; true transparent background; 1024 x 1536; for RUN 2,
the same paint as the selected tier 00, and the side views facing the stated direction.
