# Codex brief: HD master references for the Apostle, Harbinger and Ritualist of Baa (`rob_winged_priest`)

Lane L1 of `level_generation/creatures/rise_of_baa/ORCHESTRATOR.md` (kind V, a variant: an existing 3D model's body,
repainted, with a new part on its back). Procedure: `level_generation/creatures/CLAUDE_HD_MASTER_REFERENCES.md`.

Scope: image generation only. Write ONLY into `level_generation/creatures/rob_winged_priest_claude/references_hd/`
(and its `tier_b/`, `tier_c/`, `prop_wings/` subfolders). Do not edit any other file, do not run builds, do not call
Meshy.

## Base (the body shape authority)

- Installed model: `assets_source/worlds/mm6/models/mm6_cle.glb` (the original Cleric, which the user kept), sha256
  `7a88cc44…7983d`; equal to `mm6_cle_rework_codex/work/before_rework/mm6_cle.glb`, made by `mm6_cle_claude`.
- Base masters: `level_generation/creatures/mm6_cle_claude/references_hd/00_three_quarter.png` … `04_right.png`
  (sha256 00 `6a324c67`, 01 `2e6a1172`, 02 `cc1a892b`, 03 `3b09c02e`, 04 `03b161a4`).
- **The base masters are "body shape and pose: keep".** Keep the body, pose, proportions, the knee-length tunic with
  its side slits, the trousers, the short shoulder mantle with its high collar, the long cape behind, the cuffs and
  the fists exactly where they are; repaint them in the tier's colours. Treat each base master as the image to EDIT
  (repaint its surfaces and add the back part), not a fresh generation. Same canvas, scale, position and pose. The
  only shape changes allowed are the head (hair, per tier) and the new part on the back (wings), which the variant
  adds.

## Tiers (three outfits, three master sets) and the wing prop

| Tier | Monsters | Maestro set | Folder | Back part |
|---|---|---|---|---|
| A | Apostle of Baa (690, 691) | `xm1016` | `references_hd/` | four silver crescent moons |
| B | Harbinger of Baa (692, 694-696) | `xm1017` | `references_hd/tier_b/` | silver crescent with two black cloth banners on rods |
| C | Ritualist of Baa (689) | `xm1018` | `references_hd/tier_c/` | gold crescent with two starry navy banners on rods |
| prop | the tier A crescent wings alone | `xm1016` | `references_hd/prop_wings/` | — |

## Runs

- **RUN 1 (per tier)**: ONLY that tier's `00_three_quarter.png`. Stop after it, with the records.
- **RUN 2 (per tier, after Claude's gate)**: `01_front.png`, `02_back.png`, `03_left.png`, `04_right.png` with the
  selected tier 00 as input 1, each one a repaint of the base master of the same view plus the back part.
- **PROP RUN** (after tier A's 00 passed): `prop_wings/00_three_quarter.png`, then `prop_wings/01_front.png` and
  `prop_wings/02_back.png` with the prop 00 as an extra input.
- At most ONE corrective regeneration per view. Then select the better draft and stop.

## Review round 1 correction (2026-12-10)

Three reviewers (`reviews/r1.md`-`r3.md`) passed tier A and `prop_wings/` and failed tiers B and C on `02_back.png`:
the rope/gold belt runs across the back of the cape, B's shoulder mantle is lost, C's cape is split open, and the
starred forearms are drawn over banners that hide the upper arms. Also C's crescent grows out of the gold collar as
one piece, and the prop's 00 is barely turned. The first selections are kept under each folder's
`raw/selection1/`. One regeneration per listed view:

- **RUN 2c, tier B**: `tier_b/02_back.png` as an EDIT of the base Cleric's `02_back.png` (**keep every outline pixel;
  repaint only**) plus the back part: ONE unbroken BLACK cape from the collar to the hem, the short shoulder mantle
  kept (as the base), NO belt visible from behind; the crescent, rods and both banners as in tier B's other views,
  the banners hanging on the BACK side of the arms, so from behind they cover the arms where they overlap (no sleeve
  or forearm drawn over a banner).
- **RUN 2c, tier C**: `tier_c/02_back.png` the same, with the cape in Maestro's BLUE-INDIGO (not reddish purple), one
  unbroken piece (not split), the mantle kept, no belt from behind, banners covering the arms where they overlap.
  Also `tier_c/00_three_quarter.png` and `tier_c/01_front.png` as EDITS of the current ones: only open a clear visible
  GAP of background between the gold crescent and the gold collar (the crescent is a separate rigid part mounted on
  the back, not grown out of the collar); everything else unchanged. In 02 the same gap.
- **PROP RUN c**: `prop_wings/00_three_quarter.png` again, the whole part turned 35-45° (front-right three-quarter)
  so the plates' thickness and edges show; the small crescents as tall relative to the large ones as in tier A's
  masters. Then compare with the prop's 01 and 02 (unchanged).
- Keep each return's own alpha (no thresholding, no copying); Claude zeroes the RGB under alpha 0 and may fit one
  uniform scale and offset per view to the base master afterwards (`rise_of_baa/scripts/outline_fit.py`).

## Inputs

RUN 1 (tier X, set S):
1. `level_generation/creatures/rise_of_baa/native/S/standing_views.png`: Maestro's ORIGINAL five-view sheet, left to
   right view 0 front, 1 front three-quarter, 2 side, 3 rear three-quarter, 4 back. Transparent PNG: the empty area
   (palette index 0) is background. **Colours, face, emblems, materials and the back part's design authority.** In
   view 0 the priest faces the camera, so HIS right hand is on the IMAGE LEFT; views 1-3 turn his RIGHT side toward the
   camera (view 2: he faces image right).
2. `level_generation/creatures/mm6_cle_claude/references_hd/00_three_quarter.png`: **body shape and pose: keep.** The
   image to repaint in RUN 1.
3. `level_generation/creatures/rise_of_baa/native/S/stand/Ssa2.png`: native side view (the back part edge-on).
4. `level_generation/creatures/rise_of_baa/native/S/stand/Ssa4.png`: native back view (the back part from behind).

RUN 2 (tier X): 1. the selected tier 00; 2. the tier's `standing_views.png`; 3. - 6. the base masters `01_front.png`,
`02_back.png`, `03_left.png`, `04_right.png` (repaint each into the same-named output).

PROP RUN: 1. the selected tier A `00_three_quarter.png`; 2. `native/xm1016/standing_views.png`; 3. `xm1016sa2.png`;
4. `xm1016sa4.png`.

## Deliverables (transparent background, unresized returns)

Per tier, 1024 x 1536 portrait: `00_three_quarter.png`, `01_front.png` (his RIGHT hand on the IMAGE LEFT),
`02_back.png`, `03_left.png` (his LEFT side, facing IMAGE LEFT), `04_right.png` (his RIGHT side, facing IMAGE RIGHT):
the same views as the base masters of the same names, with the back part whole inside the frame (it may make the
figure smaller only if it cannot fit; say so in the records).

Prop, 1536 x 1024 landscape: `prop_wings/00_three_quarter.png` (front-right three-quarter), `01_front.png`,
`02_back.png`.

Records: `generation_runs.json` per folder (id, prompt, inputs with sha256, output path, selected flag, reason,
superseded runs) and, after RUN 2, a `selected_views_review.png` contact sheet. Raw drafts in `raw/` of the folder.

## Prompt content (adapt per view and tier)

TASK CONTEXT: FANTASY-GAME ASSET RESTORATION. Repaint an existing 3D game character's reference image so that it
takes the outfit colours, face and emblems of an existing game unit (the supplied original low-resolution sprites),
and add that unit's ornamental back piece, as a texture and modelling reference for that SAME 3D body. Keep the base
image's body, pose and garment outlines exactly. Transparent background, no floor, no shadow, no text, even soft
neutral studio light (no dark vignette, no coloured glow), semi-realistic game materials with sharp fine detail.

Mapping of the base's parts (all tiers): tunic, trousers, the short shoulder mantle and the long cape all become the
tier's ROBE cloth (one colour family, so the figure reads as a priest in a long robe and a cape of the same cloth);
the leather belt becomes a thin ROPE belt knotted at the front with two cords hanging to the knees; the gold wrist
cuffs become the robe's sleeve ends (sleeves of the tier's sleeve design); the boots become bare pale feet in brown
leather SANDALS where the boot outline allows (keep the boot outline: paint the sandal straps on it, with pale skin
between); the fists stay bare pale skin. The face takes Maestro's face paint (below). Remove the base's ankh emblem.

Tier A, Apostle (`xm1016`): robe soft PERIWINKLE / lavender blue; on the front of the tunic below the rope belt a
large round EMBLEM (a white crescent moon with a sleeping face, white stars on a blue night sky, inside a white-blue
ring), as wide as the tunic front; sleeves plain periwinkle; head BALD (the variant replaces the hair with a bald
scalp: draw a smooth bald head of the same size and position, no hair at all), chalk-white face paint, a black band
painted across both eyes, dark red lips. Back part: FOUR flat crescent moons of polished engraved SILVER with dense
floral filigree relief, mounted on the upper back (between the shoulder blades, over the cape): two LARGE crescents
behind the head, side by side and overlapping at the centre, horns pointing up and outward, their tops about one head
above the head; two SMALLER crescents lower, at shoulder height, one per side, reaching outward beyond the shoulders
with horns pointing up. All four lie in one flat plane like a fan, edge-on from the side (thin), filling the back
view.

Tier B, Harbinger (`xm1017`): robe BLACK; a large white SKULL emblem on the chest (front only); sleeves black with
small white star dots all over; rope belt dark grey; head with straight BLACK hair in a chin-length bob with a fringe
(fits the base's hair volume), a pale grey-white face with dark-shadowed eyes and dark lips. Back part: one
crescent moon of engraved SILVER fixed on the upper back between the shoulders, horns up; from it two thin silver RODS
rise diagonally up and outward to above head height; from each rod hangs a long BLACK cloth BANNER behind the arms,
reaching to about knee height, its top edge a WHITE scalloped cloud-like border; the back face of each banner bears a
large silver SUNBURST RING emblem (a flame-edged ring). The banners hang straight down like two long half-capes either
side of the body, clear of the arms.

Tier C, Ritualist (`xm1018`): robe deep INDIGO / royal violet; on the front of the tunic below the belt a large round
GOLD emblem of a sun face beside a crescent moon face; sleeves indigo covered in small gold stars; a broad GOLD
ornamental collar over the shoulders (on the mantle); rope belt gold; head covered by a tall smooth GOLD headdress
(a close-fitting gold cap/hood rising above the crown, covering the hair, sized to the base's hair volume), chalk-white
face paint with black around the eyes and dark lips. Back part: as tier B, but the crescent is ornate engraved GOLD,
the rods gold, the banners deep NAVY blue scattered with small gold stars, with a white scalloped top border.

PROP (tier A crescents alone): the same four silver crescents as tier A, on their own, without the body, in the same
arrangement and proportions as in the selected tier A 00, a small plain silver mounting plate at their common centre
(where they meet the back); front, back and front-right three-quarter views.

Do NOT: change the body, pose or garment outlines of the base image (except the head per tier and the added back
part); draw a weapon, staff or held object; open the hands; let the back part cover the face or arms in the front
views; keep the base's blue tunic, grey cape, ankh, leather belt, blue boots or brown hair; make the wings feathered or
bat-like; crop the back part, head or feet.

Checks per image (re-run before selecting): the body outline matches the same-named base master; the tier's robe
colour, emblem and face paint; the tier's head (bald / black bob / gold headdress); the back part complete and
attached at the upper back (A: four crescents, two large up high and two small at the shoulders; B and C: one
crescent, two rods, two banners with scalloped top borders, sunburst rings on B's banner backs); sandal straps; true
transparent background; canvas size as stated; for RUN 2, the same paint as the selected tier 00, and the side views
facing the stated direction.
