# Codex brief: HD masters for the MM7 Warlock woman (m426: Fire / Water / Air Warlock)

Scope: image generation only. Write ONLY into `level_generation/creatures/mm7_m426_astra/references_hd/`. No builds, no Meshy, no
edits elsewhere, no commits. Use your built-in image generation tool. The images are the modelling target and texture source of a
hand-built 3D game character.

## Inputs (attached in this order)
1. `review/inputs/native_standing.png`: the ORIGINAL game sprite enlarged, five views (front, three-quarter, side, three-quarter
   back, back). **Identity authority**: hair shape, costume, jewellery, colours. Grey background and wand are not part of the figure.
2. `mm7_m426_claude/references_hd/00_three_quarter.png`: an earlier HD painting. Use it for pose, camera, body proportions, skin and
   cloth quality. Its faults, which you must correct, are listed below.
3. `mm7_m426_claude/references_head/01_front.png`: an earlier painting of her face. Keep this woman's features; correct the hair.
4. Run B only: the accepted `00_three_quarter.png`, authority for body, costume and hair.
5. Run B only: the accepted `06_head_front.png`, authority for the face.

## Faults of the earlier paintings to correct
- **Hair:** there a wide frizzy mane. In the sprite it is sleek: lifted off the high forehead in a soft full wave, swept back over the top
  of the ears, then falling in ONE compact, smooth, heavy mass down the back, ending in a rounded point just below the shoulder blades
  (about the elbow line). From the front it is hardly wider than the head and lies BEHIND the shoulders. Broad soft locks with a gentle wave, no frizz, no flyaway strands,
  nothing in front of the shoulders. Deep copper red.
- **Armband:** only ONE, on HER LEFT upper arm: two gold rims with a red-orange inlay between them. Her right upper arm is bare.
  Both wrists wear a plain broad gold cuff.
- **Throat:** no loose rings. A thin gold chain lies flat on the collarbones from cloak edge to cloak edge; in its middle a small flat bow knot
  of the same chain lies on the breastbone, and from it a short chain runs down to the bodice's keyhole opening. All of it touches the skin.
- **Belt:** a narrow band of small rectangular gold links, level round the waist with only a very slight dip in front, no deep V.
- **Hands:** BOTH open. No fist.
- **Face:** calm and proud, not angry: level relaxed brows, no furrow between them, smooth forehead.

## The woman
About 35, tall, strong and queenly, 1.77 m, about 7.5 heads tall, athletic, with a full bust, defined waist, realistic proportions. Pale warm
skin; grey-green eyes; straight nose; high cheekbones; firm but feminine jaw with a full cheek line; closed level mouth with muted red lips. Small gold drop
earrings close to the lobes.
- **Bodice (tier colour, here RED):** strapless, deep crimson, fitted like a corset, softly ribbed cloth; gold piping along the upper edge and round a tear-shaped keyhole
  opening at the breastbone. Below the bust two thin gold cords cross over the front and circle the waist. Decent: fully covered as in the sprite.
- **Skirt (tier colour):** lighter coral red, plain smooth cloth, close over the hips, falling in long uneven soft folds to just above the ankles,
  wider at the hem, narrow gold hem band. No slit, no dark patches, no tears.
- **Cloak:** deep blue, a separate heavy layer standing clear of the skirt, with pale lilac-silver border on the front edges and hem. A low soft roll of the same
  border lies over the back of the shoulders and behind the neck; it leaves arms and the fronts of the shoulders free. Long vertical folds at the back, hem at ankle height.
- **Feet:** bare, natural, five toes, flat on the ground.

## Pictures
Run A: `00_three_quarter.png` (1024 x 1536), then `06_head_front.png` (1254 x 1254).
Run B (only after the lead accepted run A): `07`, `08`, `09`, `10` from `06`; then `01`–`04` from `00`.
| File | View |
|---|---|
| `00_three_quarter` | she faces image RIGHT; the camera is in front and to HER RIGHT (her bare right upper arm is nearer, the armband arm is farther) |
| `01_front`, `02_back` | pure front, pure back. Front: armband on the image RIGHT. Back: armband on the image LEFT |
| `03_left` | camera on HER LEFT, pure profile, nose to image LEFT, armband arm nearer |
| `04_right` | camera on HER RIGHT, pure profile, nose to image RIGHT, bare upper arm nearer |
| `06_head_front` | front, eye level |
| `07_head_three_quarter` | faces image RIGHT, about 40 degrees |
| `08_head_left` | pure profile, nose to image LEFT |
| `09_head_back` | back, hair complete |
| `10_head_right` | pure profile, nose to image RIGHT |

**Body views:** A-pose, the same in all: arms straight, about 40 degrees from the body and clear of cloak and skirt, hands open, palms toward the thighs,
five clearly separated relaxed fingers; feet hip-width apart, toes forward; head level. Near-orthographic camera at chest height, whole figure with margins,
nothing cropped. In the side views the cloak hangs behind her and the skirt's front and back outline is visible.
**Head views:** head, neck and bare shoulders, cut straight below the collarbones; no cloak, no chain, no clothes; hair hangs behind the shoulders and is cut by the same line; ears and earrings
visible; head with hair about 75 % of the frame height.
All: genuinely transparent background, no floor, no shadow, no text; even soft neutral studio light; realistic, finely detailed game-character quality.

Do NOT add: wand, staff, crown, runes, glow, gloves, shoes, straps, sleeves, extra jewellery, lace, patterns on the skirt.

## Checks before you select an image
Sprite identity; hair sleek and behind the shoulders; one armband on the correct arm; no loose ring; five fingers per visible hand; calm brows; left and right as in the
table; real alpha; nothing cropped; run B: the same woman, costume, pose and proportions as `00` and the face of `06`. At most ONE corrective regeneration per
view. Keep rejected returns in `raw/`. Write `generation_runs.json` (id, prompt, input sha256, output, selected, reason) and `selected_views_review.png` (all
selected views on mid grey). Then stop.

## Lead's gate on run A (both accepted), and extra points for run B
`00_three_quarter.png` (body, costume, proportions, hair fall) and `06_head_front.png` (face, hair front) are the authorities now. Copy them, do not redesign.
- `02`, `09`: the hair is one smooth heavy mass with broad gentle locks, narrow at the top, rounded point at the elbow line (below the shoulder blades); no curls, no frizz. In `02` the cloak's
  long flutes are visible below it and the lilac border runs along both front edges and the hem. The armband shows on the image LEFT arm only.
- `01`: armband on the image RIGHT arm only; both cloak edges visible beside the skirt; nothing of the hair in front of the shoulders.
- `03`, `04`: pure profiles, not three-quarter: one eye, one ear, nose on the outline. The arm hangs in the same A-pose, so it is seen foreshortened. The bust, back of the hair, cloak and heel outlines are clear.
- `07`–`10`: the same hair volume above the forehead as `06`; hair swept over the top of the ear, the rest of the ear and the earring visible.
- Same feet height, same head height and same scale in `01`–`04` (within 2 %).
