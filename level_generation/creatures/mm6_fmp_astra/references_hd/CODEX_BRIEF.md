# Codex brief: three missing HD masters of the MM6 peasant woman with apron (PeasantF2, `fmp`)

Image generation only. Write only into `level_generation/creatures/mm6_fmp_astra/references_hd/`. No builds, no Meshy, no 3D.
Existing files there are frozen: never overwrite them.

## Attached images, in order

1. `06_head_front.png`: her accepted head, front. **Identity authority for the face, hair, cap and collar.**
2. `10b_head_right_turned.png`: her accepted head from her right, turned a little towards the camera. Surface detail.
3. `09_head_back.png`: her accepted head, back: ponytail, tie and cap.
4. `01_front.png`: her accepted body, front. Garment authority.
5. `level_generation/creatures/mm6_fmp/native/fmpstaa0.png`: the original 1998 sprite, standing front: pose authority for output 3.
6. `level_generation/creatures/mm6_fmp/native/fmpstaa2.png`: the original sprite, exact side view.

## Outputs (PNG, true transparent background, unresized returns)

| File | Size | View |
|---|---|---|
| `10_head_right.png` | 1254×1254 | **exact** right profile: camera on HER RIGHT, her nose points to the image RIGHT |
| `08_head_left.png` | 1254×1254 | **exact** left profile: camera on HER LEFT, her nose points to the image LEFT |
| `05_hero_native_pose.png` | 1024×1536 | full body, front, standing relaxed as in the sprite |

**Both profiles:** pure 90 degree side view, orthographic. Only one eye, one nostril side and one brow are visible; the far eye, far
brow and far cheek are not. Same bust crop, head size and height in the frame as image 2. Same woman as image 1: oval face, straight
nose with a level tip, full calm closed mouth, firm rounded chin, clear jaw angle below the ear, neck starting inside the jaw. Near-black
brown hair swept from the parting back over the top of the ear, gathered low at the nape by a plain dark tie into a SHORT ponytail that
ends just below the collar's top edge. Ear visible from the middle down. One thin side lock at most in front of the ear, lying flat on the
cheek. Soft flat-topped periwinkle-blue cloth cap sitting level on the crown, its band dipping to a small point over the forehead. Tan
linen blouse with a stand collar, brown woven dress straps. The two profiles are the same head: same outline mirrored, same cap height.

**05:** the same woman and the clothes of image 4. Arms hang naturally beside the skirt, elbows slightly soft, hands relaxed with a natural
curl, empty. Weight even, shoulders level and relaxed, calm friendly-neutral face, looking at the camera. Feet under the hem.

For all: even soft neutral studio light, no cast shadow, no floor, no text. Calm face: no frown, no furrows, no make-up.
Do NOT add: rolling pin or any object, jewellery, lacing, buckles, freckles or dirt, loose flying strands, a braid, other colours.

## Checks before you select an image

Nose direction as in the table; far eye invisible; nothing cropped; alpha true; five fingers per hand in 05; same person as image 1. At
most one corrective regeneration per view, then stop and say what is left. Record id, prompt, input sha256, output path and selected
flag in `generation_runs.json`, and lay the new images beside images 1 and 4 in `selected_views_review.png`.
