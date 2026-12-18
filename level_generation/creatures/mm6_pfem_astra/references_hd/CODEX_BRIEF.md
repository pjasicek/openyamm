# Codex brief: HD reference views for the MM6 New Sorpigal peasant woman (pfem), Astra project

Scope: image generation only. Write ONLY into `level_generation/creatures/mm6_pfem_astra/references_hd/`.
Do not edit any other file, do not run builds, do not call Meshy or Blender.

Use your built-in image generation tool. Return images unresized. Stop after at most one corrective regeneration
per view.

## Attached inputs (in order)
1. `inputs/native_5view_standing.png` — ORIGINAL MM6 sprites, nearest-neighbour enlarged: front, front
   three-quarter, profile, rear three-quarter, back. Magenta is
   background, not part of her. Design, proportion and palette AUTHORITY.
2. `inputs/native_tiers_front.png` — the same front sprite in the three dress colour tiers (green, brown, teal).
   We model the GREEN tier; the others only show which parts change colour (bodice and the hem bands).
3. `inputs/native_front.png` — front sprite enlarged, for the face, hair band and hands.
4. `inputs/native_three_quarter.png` — three-quarter sprite enlarged.
(Run B adds the selected `00_three_quarter.png` as input 1.)

## Character identity (from the sprites)
A young adult village woman of a medieval-fantasy farming town, mid-twenties, slim, natural proportions
(head about 1/7.5 of height), kind, calm, pleasant natural face: soft oval face, warm light-olive / lightly tanned
skin, hazel-brown eyes, natural brows, small straight nose, natural closed lips, no make-up look. Chestnut-auburn
hair parted in the middle, smoothly pulled back over the ears, gathered at the nape into ONE braid / low ponytail
that hangs down between the shoulder blades to mid-back; a few soft loose strands at the temples. A THIN WHITE CLOTH
BAND (headband / circlet) across the upper forehead at the hairline, tied behind.

Clothing:
- White linen chemise: square low neckline at the collarbones, SHORT PUFFED SLEEVES ending above the elbow with a
  gathered cuff; bare forearms and hands.
- Dark sage/forest GREEN fitted bodice (vest) over the chemise, square neck matching the chemise, front with a
  subtle vertical seam / lacing, ending at the natural waist; at the back the bodice is green with the white chemise
  showing at the shoulders.
- Narrow BROWN leather belt at the waist with a small brass/brown square buckle at the front centre.
- Long, full, gathered SKIRT reaching the ankles: cream / off-white linen with soft vertical folds, flaring into a
  bell; near the hem TWO GREEN BANDS (a broad lower band at the very hem and a narrower one above it) separated by a
  cream stripe; the hem slightly scalloped by the folds. No apron unless the sprite shows one: it does not.
- Dark brown leather shoes with an ankle strap (simple Mary-Jane style), visible below the hem.
- No jewellery except the head band. No cape, no shawl, no bag, no tools, no weapons.

Look: painterly-realistic semi-realistic game character concept (like a high-quality modern fantasy RPG NPC
turnaround), crisp and HIGH-DEFINITION, clear readable fabric (linen weave, leather grain), clean forms that a 3D
artist can model from. Even soft neutral studio light from the front, no dramatic shadows, no rim-light colour
cast (the light gets baked into textures).

## Deliverables (transparent background, 1024 x 1536 portrait, whole figure head to shoes with generous margins,
## near-orthographic camera at chest height, no floor, no cast shadow, no text, no scenery)

Run A (now):
- `00_three_quarter.png` — front three-quarter view: she faces toward camera-LEFT by about 35–45 degrees (we see
  the front and her RIGHT side), MODELLING POSE: A-pose, arms straight-ish and hanging about 35 degrees away from the
  body so a clear gap shows between arms and torso/skirt, elbows very slightly bent, hands open and relaxed, palms
  facing the thighs, FIVE separated fingers on each hand, thumb clearly visible. Feet slightly apart, toes forward,
  both shoes visible under the hem. Head level, looking ahead, neutral pleasant expression.
- `05_hero_native_pose.png` — the same woman in her ORIGINAL in-game pose: standing relaxed, hands lightly clasped in
  front at the waist/belt, front three-quarter view like sprite 2. This is a presentation render of "how she should
  look", not a modelling view.

Run B (later, separate run, `00` attached as input 1): `01_front.png`, `02_back.png`, `03_left.png`,
`04_right.png` in the SAME A-pose, and `06_head_front.png`, `07_head_three_quarter.png`, `08_head_profile.png`,
`09_head_back.png` (1254 x 1254, head and neck to the collarbones only, same face, same hair and band, braid
visible in profile/back). Left/right: `03_left.png` = camera on HER LEFT, so her nose
points to IMAGE-LEFT; `04_right.png` = camera on HER RIGHT, her nose points to IMAGE-RIGHT.

## Do NOT
Add armour, apron, cloak, jewellery, weapons, baskets; change colours (green bodice, white chemise, cream skirt with
green hem bands, brown belt and shoes, chestnut hair, white band); make her glamorous, sexualised, heavily made-up or
cartoon/anime; enlarge eyes; long nails; extra or merged fingers; crop the shoes, hands or head; add a floor or
shadow; background other than transparent.

## Checks before selecting each image
Whole figure inside the frame with margin; transparent background; five fingers per hand, separated; puffed short
sleeves with bare forearms; square neckline; belt with buckle; two green bands at the hem; braid at the nape; white
forehead band; shoes visible; arms clear of the body (00–04); same proportions as the primary.

## Records
`generation_runs.json` (id, prompt, inputs with sha256, output path, selected flag, reason, superseded runs) and
`selected_views_review.png`, a contact sheet of the selected views next to the native front sprite.
