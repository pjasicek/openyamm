# Codex brief: head views v8, `rob_plate_woman_n` tiers A, B, C (paint over the model's own head renders)

Lane L1, 2026-12-11 (orchestrator item 2; the witch's item-18 route). Scope: image generation only. Write ONLY into
`level_generation/creatures/rob_plate_woman_n_claude/references_hd/head_v8/<tier>/` (`a`, `b` or `c`; your message
names the tier). No builds, no Meshy. Use your built-in image generation tool.

## Why

The model's head (`head_v8/<tier>/base_views/`, orthographic renders of the v7 model, 1254 x 1254, rest pose, cut at
the neck) wears paint projected from earlier head masters that did not fit this head's geometry. The faces read badly:
a pouty mouth, a dark shadow under the nose like a moustache, a jagged chin line, pale bands of hair-coloured paint
beside the cheeks, smeared cheeks. These new views are painted directly ON the model's renders, so that they can be
projected back onto the same mesh with the same cameras.

## Inputs (attach, in order)

1. `<tier>/base_views/grey_01_front.png`, 2. `grey_02_back.png`, 3. `grey_03_left.png` (she faces IMAGE LEFT),
   4. `grey_04_right.png` (she faces IMAGE RIGHT): the images to EDIT, one per deliverable of the same name. The flat
   grey 128 is background, not part of her.
5. The tier's earlier head master `01_front.png` (`../head/` for A, `../tier_b/head/` for B, `../tier_c/head/` for C):
   the face, skin, hair and helmet LOOK authority (materials, colours, rendering quality). Its outline and framing do
   NOT apply.
6. The same folder's `03_left.png`: the same, for the profiles.
7. Maestro's original frames `level_generation/creatures/rise_of_baa/native/xm1055/standing_views.png` (A),
   `xm1056` (B), `xm1057` (C): identity only.

## Deliverables per tier (in `head_v8/<tier>/`)

`01_front.png`, `02_back.png`, `03_left.png`, `04_right.png`: each an EDIT of the input of the same name, on the same
flat grey 128 background (no transparency: Claude cuts the alpha from the render), same canvas, scale and position.

**Keep every outline pixel and every feature's position**: the head, helmet, hair and neck silhouette exactly as the
render; the eyes, eyebrows, nose, mouth, chin, ears and helmet edges exactly where the render has them (they lie on
the mesh's geometry). Do not move, resize, turn or re-frame anything. Keep the parts below the neck (mail, collar,
pauldron pieces) as rendered, only cleaner.

Only the surfaces change, finely detailed, even soft studio light, no cast shadows:

- **Face (A and B): a natural, attractive adult woman's face**, calm and firm. A relaxed, closed mouth with natural
  lips (no pout, no pursed or pushed-forward lips, not swollen). Clean skin under the nose and on the upper lip (NO
  dark shadow under the nose, nothing like a moustache), clean even skin over the cheeks and jaw, a smooth clean chin
  and jaw line (no jagged edge, no stubble, no seam). Small soft nostrils. Natural brows. Skin continuous up to the
  hairline: NO pale or hair-coloured bands beside the cheeks; where the render shows a pale band between the cheek
  and the hair, paint it as cheek skin (or as hair if the hair's outline is there).
- **A (Veteran of Baa, xm1055)**: light warm skin; long straight dark-BLOND hair from under the helm; the open SILVER
  kettle helm (rounded skull, brim, thin gold trim at the brim) as input 5 shows it, on the render's helm shape.
- **B (Zealot of Baa, xm1056)**: bareheaded; long straight hair, GREY at the crown fading to light ash-grey at the
  ends, parted in the centre, as input 5; light warm skin.
- **C (Executioner of Baa, xm1057)**: the closed silver helm with gold bands and the gold ear discs, as input 5, on the
  render's helm shape. Under the visor only the lower face shows: clean natural closed lips and a smooth rounded chin
  and jaw of warm brown skin, as input 5: NO lumps, NO dark moustache-like shadow over the lips, no seams. The visor
  slit stays dark.

Back view: hair (A, B) or helm (C) only, clean strands, the same colours.

## Process

Make `01_front.png` first, then the other three with it as an extra input (the paint authority). At most one corrective
regeneration per view. Keep raw returns in `<tier>/raw/` named `v8_<tier>_<view>_<n>.png`. Write
`<tier>/generation_runs.json` (id, prompt, input sha256, output, selected, reason) and `<tier>/selected_views_review.png`
(the four selected views beside their inputs), then stop.

## Checks before selecting a view

- Overlay it on its input: the silhouette and every feature (eyes, nose tip, mouth, chin, ears, helmet edges) at the
  same pixels. Profiles: she faces the stated side, one eye.
- No pout, no dark upper-lip shadow, no jagged chin line, no pale bands beside the cheeks.
- The same woman in all four views; the tier's colours.
