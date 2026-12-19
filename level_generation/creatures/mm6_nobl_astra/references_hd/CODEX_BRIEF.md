# Codex brief: HD masters of the MM6 swordsman with cape (mm6_nobl_astra)

Scope: **image generation only**, with your built-in image tool. Write only into `level_generation/creatures/mm6_nobl_astra/references_hd/`.
No builds, no Meshy, no other file. These pictures are 3D modelling and texturing references for an existing game character: a faithful
high-definition reconstruction, not a new design.

Inputs:
- `inputs/native_tier_a.png`: the ORIGINAL sprite (front, front three-quarter from his right, his right side, back three-quarter, back) in the colours
  to use. **It decides the design.** He holds his sword there; the masters show no sword in the hand.
- `inputs/native_heads.png`, `inputs/native_lower.png`: enlarged details of the same sprite in another colour tier (blue cape, violet tunic). Use them for shapes.
- `inputs/old_01_front.png`, `inputs/old_02_back.png`: earlier HD masters. Body proportions, cape, tunic, gauntlets, greaves and materials are accepted.
The grey ground is not part of the character.

## What changes against the earlier masters (from the sprite)

1. **Face.** A dignified, calm, lean man of about 55-60: long oval face, high forehead, hollow cheeks with a few soft age lines, straight narrow nose,
   **light grey, level, thin eyebrows**, pale blue-green eyes, level closed mouth. The old master's scowl, furrowed brow, black thick eyebrows and heavy
   square jaw are WRONG: no frown, no anger, no vertical lines between the brows.
2. **Moustache:** full silver-grey, its ends drooping just past the corners of the mouth. Chin and cheeks clean-shaven.
3. **Hair:** silver-grey, middle parting, combed back and down in smooth heavy strands that frame the face and **cover the ears completely**, ending at the
   collar, rounded at the back like a long bob. Calm outline, no loose flying strands.
4. **Neck:** the charcoal undershirt has a high closed standing collar right up to under the chin; almost no bare neck shows.
5. **Scabbard.** An EMPTY sword scabbard hangs at his LEFT hip from the second belt: slim, dark brown leather, wide gold throat plate at the top just below the
   hip, gold tip (chape). It slants down and backwards behind his left leg; its gold tip ends behind him at mid calf height, so from the front the tip is seen
   between the lower legs. It hangs in front of the cape (between leg and cape), so from behind the cape hides it.
6. **Belts.** Upper belt: narrow brown leather with an oval gold buckle and one round dark gem. Second belt: a wider sword belt of **dark slate-grey leather with two
   thin gold lines along its edges** and a buckle of the same leather outlined in gold, slung diagonally from his right waist down to his left hip. Under it hangs a
   small flat gold U-shaped fitting, over the tunic's front panel on his left side. (The old master had a plain brown second belt.)
7. **Clasp:** one flat gold plate across the chest, wide at the top, tapering to the bottom, with one small round dark gem at each upper end.
8. **Capelet cord:** a thick twisted cord of white and black strands along the whole lower edge of the capelet.
9. **Standing collar:** red with gold embroidery and a gold edge, open at the front, high at the back.

Everything else stays as in the old masters: olive green wool capelet and long cape to mid calf with deep uneven folds, burgundy sleeveless tunic with a long
rounded front panel to just above the knee and open sides, thin gold chain in a V with a small round pendant, charcoal sleeves and trousers, dark brown leather gauntlets
with flared cuffs, silver greaves with gold edges rising to a point over the knee and a slim red drop-shaped inlay, brown leather boots behind them, steel instep plates
with gold edges, brown shoes with sole and heel.

## Pose and camera

A-pose: arms about 35 degrees from vertical, hands open and relaxed (fingers together, slightly curled, not spread), five fingers, legs slightly apart, feet pointing
nearly forward, air between arms, hands, cape edge and body. Upright, symmetrical, head level, looking straight ahead. Near-orthographic camera at chest height, soft even
studio light, transparent background, no floor, shadow or text. Nothing cropped. **No sword in the hand.** The cape hangs straight down and stays behind the body.

## Files

Body 1024 x 1536 portrait, head 1254 x 1254:

| File | View |
|---|---|
| `01_front.png` | straight front (PRIMARY body) |
| `06_head_front.png` | bust, straight front (PRIMARY head) |
| `00_three_quarter.png` | front three-quarter, his RIGHT side turned to the camera, nose to the image right |
| `02_back.png` | straight back |
| `03_left.png` | PURE side view of his LEFT side: **nose points to the image LEFT**; the cape hangs on the image RIGHT; scabbard visible in front of the cape |
| `04_right.png` | PURE side view of his RIGHT side: **nose points to the image RIGHT**; the cape hangs on the image LEFT |
| `07_head_three_quarter.png` | bust, 45 degrees, his right cheek to the camera, nose to the image right |
| `08_head_left.png` | bust, PURE profile, **nose points to the image LEFT**, one eye visible |
| `09_head_back.png` | bust, straight back |
| `10_head_right.png` | bust, PURE profile, **nose points to the image RIGHT** |

Pure side view means: the two feet and the two arms nearly overlap and the chest is seen edge-on.
Busts: head, hair, both collars, clasp and the top of the capelet, all five at the same scale and height in the frame.

Checks before you select a picture: same man, same clothes as the primaries; nose direction as in the table; five fingers; nothing cropped; true alpha; canvas
size. At most one corrective regeneration per view, then stop. Records: append each run to the JSON file named in your task (id, prompt, inputs, output, selected, reason).
