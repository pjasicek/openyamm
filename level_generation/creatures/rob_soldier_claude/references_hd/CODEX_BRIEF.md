# Codex brief: HD master references for the Soldier, Guard and Lieutenant of Baa (`rob_soldier`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind R, a retexture: a NEW PAINT on an existing
3D model's exact geometry). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_soldier_claude/references_hd/`
(and its `tier_b/`, `tier_c/` subfolders). Do not edit any other file, do not run builds, do not call Meshy.

## Base (the shape authority)

- Installed model: `assets_source/worlds/mm6/models/mm6_gua.glb`, sha256 `658c2531…aed1b5`. It equals
  `level_generation/creatures/lod_repair_claude/export/mm6_gua.glb` (the LOD repair of the MM9-rig rebuild,
  `mm6_gua_rebuild_claude`; LOD0 unchanged from the rebuild's export `53b2ead2…`).
- Base masters: `level_generation/creatures/mm6_gua_rebuild_claude/references_hd/00_three_quarter.png` … `04_right.png`
  (byte-identical copies of `mm6_gua_claude/references_hd/`; sha256 00 `ca52537c`, 01 `9f50dd88`, 02 `88903f49`,
  03 `7ce6b998`, 04 `718bb268`).
- **These base masters are "the exact body, pose and silhouette: keep; repaint only".** The new masters are
  projected as paint onto that mesh, so every outline must stay where it is in the base master of the same view:
  head and helmet size and shape, the mail hood (coif) that covers the chin and mouth, the shoulder line, the short
  sleeves' ends, the belt height, the tunic hem at mid-thigh and its front slit, the straight trousers, the shoes,
  the fists. Treat each base master as the image to EDIT (repaint its surfaces), not a fresh generation. Same canvas,
  same scale, same position, same pose.

## Tiers (three outfits, three master sets on the same base geometry)

| Tier | Monster | Maestro set | Folder |
|---|---|---|---|
| A | Soldier of Baa (703) | `xm1205` | `references_hd/` |
| B | Guard of Baa (704) | `xm1206` | `references_hd/tier_b/` |
| C | Lieutenant of Baa (705) | `xm1207` | `references_hd/tier_c/` |

Each run names its tier. The weapons (A spear, B and C glaive) are separate props: **draw no weapon**; the fists stay
empty as in the base masters.

## Runs

- **RUN 1 (per tier)**: generate ONLY `00_three_quarter.png` of that tier. Stop after it, with the records.
- **RUN 2 (per tier, after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` of that tier,
  with the selected tier `00_three_quarter.png` as input 1, each one a repaint of the base master of the same view.
- At most ONE corrective regeneration per view. Then select the better draft and stop.

## Review round 1 correction (2026-12-10): tiers A and B, views 01-04 once more, as EDITS of the base

Three reviewers (`reviews/r1.md`-`r3.md`) passed tier C and failed A and B: their outlines are off the `mm6_gua`
base, so the retexture would paint in the wrong places (A front: trousers 20-35 px wider, boots 24 px below the base
feet, hem flared ~25 px, forearms 15-20 px high and thinner; A sides: hem flare ~24 px, boot fronts 20-30 px off;
B front: fists ~35 px high, upper arms out ~27 px, a sash tail to the hem; B pauldrons 19-36 px past the shoulders;
B right view missing the far leg). The first selections are kept in `raw/selection1/` and `tier_b/raw/selection1/`.
`00_three_quarter.png` of each tier stays.

- **RUN 2c (per tier)**: regenerate `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`, each as an EDIT of
  the same-named base master. Inputs per view: 1 the base master of that view from
  `mm6_gua_rebuild_claude/references_hd/`: **keep every outline pixel: body, arms, fists, legs, feet, helmet and
  hood exactly; repaint only**; 2 Maestro's tier sheet; 3 the tier's current master of that view (raw/selection1),
  for the paint design only (its outline is the fault).
- Paint the tier's outfit INSIDE the base outline: straight trouser legs inside the base legs; boot leather painted
  inside the base's lower legs and shoes (no flared cuffs, no taller or lower boots past the base outline); a compact
  sash knot at the belt with NO tail hanging below it; tier B's pauldrons painted only on the base's shoulder caps
  (no plates sticking out past the shoulders); tier B's vest buttons as Maestro's (a vertical row of small silver
  buttons); the fists stay where the base's fists are; both legs visible in the side views where the base shows them.
- Claude's gate now measures each view's alpha mask against the base master at the same canvas
  (`rise_of_baa/scripts/outline_fit.py`): IoU at least 0.95 per view, else the view is not selected. Codex: compare
  each draft's alpha with the base master's before selecting; pick the closer draft.
- These count as this set's one regeneration per view. Keep each return's own alpha (no thresholding, no copying of
  the base alpha); Claude zeroes the RGB under alpha 0 afterwards.

## Inputs

RUN 1 (tier X):
1. `level_generation/creatures/rise_of_baa/native/<tier set>/standing_views.png`: Maestro's ORIGINAL five-view sheet,
   left to right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back. Transparent PNG: the
   empty area (palette index 0) is background. **Outfit, colours, emblem, face and materials authority** (not shape:
   his figure holds a polearm and has a different cut of clothes). In view 0 the soldier faces the camera, so HIS
   right hand is on the IMAGE LEFT; views 1-3 turn his RIGHT side toward the camera.
2. - 6. the five base masters `mm6_gua_rebuild_claude/references_hd/00_three_quarter.png`, `01_front.png`,
   `02_back.png`, `03_left.png`, `04_right.png`: **the exact body, pose and silhouette: keep; repaint only.** Input 2
   (`00_three_quarter.png`) is the one to repaint in RUN 1.

RUN 2 (tier X): 1. the selected tier `00_three_quarter.png`; 2. the tier's `standing_views.png`; 3. - 6. the base
masters `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` (repaint each into the same-named output).

## Deliverables per tier (transparent background, 1024 x 1536 portrait, unresized returns)

`00_three_quarter.png`, `01_front.png` (his RIGHT hand on the IMAGE LEFT), `02_back.png`, `03_left.png` (his LEFT side,
facing IMAGE LEFT), `04_right.png` (his RIGHT side, facing IMAGE RIGHT): the same views as the base masters of the same
names. Also `generation_runs.json` in the tier folder (id, prompt, inputs with sha256, output path, selected flag,
reason, superseded runs) and, after RUN 2, a `selected_views_review.png` contact sheet. Raw drafts in `raw/` of the
tier folder.

## Prompt content (adapt per view and tier)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game character's reference image so that its
outfit takes the colours, patterns and materials of an existing game unit (the supplied original low-resolution
sprites), as a texture reference for that SAME 3D model. Keep every outline of the base image exactly: same body,
same pose, same proportions, same helmet shape, same mail hood shape, same tunic length, same trousers and shoes
shapes. Only the surfaces change. Transparent background, no floor, no shadow, no text, even soft neutral studio
light (no dark vignette, no coloured glow), semi-realistic game materials with sharp fine detail.

Mapping of the base's parts to the new outfit (all tiers): the helmet keeps its shape and becomes the tier's helmet
metal (no brass bands unless stated); the mail hood keeps its exact shape (it still covers chin and mouth) and becomes
the tier's neck guard material; the body of the tunic down to the belt becomes the tier's vest or armour; the belt
becomes a broad RED cloth SASH knotted at the front; the tunic skirt below the sash becomes the tier's breeches
colour with its stripe; the short mail sleeves become the tier's shoulder material; the blue cloth sleeves and the
bare forearms become the tier's long striped sleeves down to the wrist, ending in a narrow cuff (the hands stay bare
skin, fists); the trousers become the tier's breeches colour with a vertical ORANGE-YELLOW stripe down the outer side
of each leg; from the knee down, the lower legs and shoes become tall DARK RED-BROWN leather BOOTS with a turned-down
cuff below the knee (tiers A and B) or brown leather boots (tier C). The face (eyes, nose, visible cheeks): a young
man with a short dark beard shadow, as in Maestro's frames.

Tier A, Soldier of Baa (`xm1205`): helmet plain polished bright steel; neck guard light grey quilted padded cloth;
torso a light-grey quilted padded VEST (gambeson) with a royal-blue rampant GRIFFIN emblem on the chest (front only;
the back is plain grey); shoulders grey padded cloth; sleeves royal blue with thin white vertical pinstripes; red
sash; breeches royal blue with an orange-yellow side stripe; dark red-brown tall boots.

Tier B, Guard of Baa (`xm1206`): helmet polished steel; neck guard polished steel mail in silver-grey; torso a
royal-blue padded DOUBLET with a white rampant GRIFFIN emblem on the chest and a vertical row of small silver buttons
(the back plain blue with thin white seams); shoulders small polished SILVER-WHITE pauldrons; sleeves royal blue with
thin white pinstripes; red sash; breeches royal blue with an orange-yellow side stripe; dark red-brown tall boots.

Tier C, Lieutenant of Baa (`xm1207`): helmet dark gunmetal blackened steel with a slight sheen; neck guard dark
blackened steel mail; torso a dark gunmetal blackened STEEL BREASTPLATE and backplate with riveted plate edges and a
faint engraved pattern; shoulders dark steel plates; sleeves bright RED with thin white pinstripes; red sash; breeches
bright RED with an orange-yellow side stripe; brown leather boots.

Do NOT: change any outline of the base image; draw a weapon, shield or held object; open the hands; add a cape, tabard
skirt, belt pouches or extra armour pieces not listed; remove the mail-hood shape or the helmet's nasal bar (paint
them in the tier's metal); keep the old copper mail, teal trousers, blue rolled sleeves or brown belt; crop the head
or feet.

Checks per image (re-run before selecting): the silhouette matches the same-named base master (same helmet, hood,
hem, sleeves, feet; overlay them mentally at the same scale); the tier's colours and emblem (griffin on the chest for
A and B only, breastplate for C); red sash; side stripes on both legs; tall boots; fists empty; true transparent
background; 1024 x 1536; for RUN 2, the same paint as the selected tier 00, and the side views facing the stated
direction.
