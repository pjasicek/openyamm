# Codex brief: HD modelling references for the Ninja (World of Xeen, Clouds image 24)

Scope: image generation only. Write ONLY into `level_generation/creatures/xeen_ninja_claude/references_hd/`. Do not
edit any other file, do not run builds, do not call Meshy. Use your built-in image generation tool.

This is the **Ninja** of Might and Magic IV: Clouds of Xeen (1992), rebuilt as a 3D creature for an MM6-8-style
first-person RPG. The original game drew him only from the FRONT, as small low-resolution sprites. Your job is a
faithful high-definition reconstruction of that character as a 3D modelling reference, not a new design.

## Inputs (attached in this order)

1. `native/sheet_standing_front.png`: two ORIGINAL standing frames (front view), enlarged 4x with hard pixels. This is
   the identity, proportion and colour authority. The flat grey background is NOT part of the character. The long
   dark grey bar sticking up over his left shoulder is the wrapped hilt of a sword worn on his back.
2. `native/sheet_attack.png`: three ORIGINAL attack frames (arms crossed, hands spread, a kick). They show the hands,
   the fingerless gloves and the legs more clearly.
3. (run 2 only) the selected `references_hd/00_three_quarter.png`.

## Deliverables

Five images in `references_hd/`, 1024x1536 portrait, the whole figure inside the frame with at least 60 px of margin
on every side, unresized returns, true transparent background, no floor, no ground shadow, no text:

| File | View |
|---|---|
| `00_three_quarter.png` | the body in A-pose, front three-quarter: the face toward image RIGHT and turned about 35 degrees toward the camera (we see the face and his LEFT side), camera at chest height, slightly above |
| `01_front.png` | straight front, symmetric A-pose |
| `02_back.png` | straight back |
| `03_left.png` | his LEFT side: strict 90 degree profile, the face toward image LEFT |
| `04_right.png` | his RIGHT side: strict 90 degree profile, the face toward image RIGHT |

Run 1: generate `00_three_quarter.png` only, check it, at most one corrective regeneration, then stop.
Run 2 (separate invocation): `01`-`04` with the selected `00` as input 3. At most one corrective regeneration per view.

## Prompt content (adapt per view)

TASK CONTEXT - GAME ASSET: a faithful high-definition 3D modelling reference of the Ninja from the 1992 game Might and
Magic IV: Clouds of Xeen, reconstructed from its original low-resolution front sprite. Not a new design. Use case: 3D
character modelling reference sheet view. Near-orthographic camera, even soft neutral studio light (no dramatic
lighting, no rim light, no strong shadows: the light is baked into the texture), painterly-realistic game materials,
sharp fine detail. Neutral stance.

Identity (from the original frames): a lean, athletic adult male warrior, about 1.78 m, wiry and agile, dressed
entirely in close-fitting ROYAL BLUE cloth (a saturated mid-to-deep blue, like the sprite; not navy-black, not purple).
- HOOD AND MASK: a close-fitting blue cloth hood covering the whole head. At the top of the hood two short stiff
  POINTED CLOTH PEAKS stand up above the temples, one on each side (the knotted corners of the hood), with the dark
  crown of the hood showing between them. The hood's brow edge dips into a shallow V over the nose. A blue cloth FACE
  MASK covers the nose, mouth and chin, with one vertical seam down the middle. Between brow and mask a narrow eye
  slit shows a band of tanned skin and two narrow, glowing YELLOW eyes. No visible hair, mouth or ears.
- TORSO: a fitted blue long-sleeved jacket with slightly padded, flared shoulders, crossed over to his left so a
  BLACK under-shirt panel shows down the centre and left of the chest. Two round emblems sewn on the chest, one on
  each breast: a small eight-pointed silver star (like a throwing star) with a yellow-gold centre.
- STRAP: a blue braided (wrapped) cloth strap runs diagonally from his RIGHT shoulder across the chest to his LEFT
  hip, and holds an EMPTY black lacquered scabbard worn diagonally across his BACK, the scabbard's open mouth just
  behind his LEFT shoulder. There is NO sword hilt in the scabbard (the sword is drawn and not shown).
- WAIST: a black cloth sash belt; a BLACK cloth apron flap hangs from the belt at the front, between the thighs,
  to mid-thigh, plus a matching shorter black flap at the back.
- LEGS: close-fitting blue trousers to the knees; from the knees down black cloth shin wraps and black split-toe
  soft boots (tabi), flat soles.
- HANDS: black fingerless gloves to the wrist; the five bare fingers of each hand are tanned skin.

Pose for 00-04 (identical in all five): neutral A-pose standing upright, arms straight and about 35 degrees from the
body, both hands open with the five fingers separated and visible, palms facing forward-down, a small gap between the
legs (not the original's crouched fighting stance), feet flat on one level. He holds nothing.

Do NOT: draw a sword, hilt, throwing stars in the hands, effects, sparks or motion lines; add a cape, robe skirt, armour
plates, metal helmet, extra belts or pouches; show the mouth, hair or ears; change the colours (royal blue hood, mask,
jacket and trousers; black under-shirt, sash, apron flap, shin wraps, boots and gloves; yellow eyes; silver-gold chest
stars); crop the hands, the hood peaks or the feet; draw a floor, ground shadow, background or text.

## Per-image checks (re-run before you select a view)

Whole figure inside the frame with margins; royal-blue hood with the two pointed peaks and the dark crown between
them; blue face mask with its centre seam; narrow eye slit with tanned skin and yellow eyes; fitted blue jacket with
the black chest panel; the two silver star emblems on the chest; the diagonal braided strap from his right shoulder to
his left hip; the empty black scabbard on his back (no hilt); black sash and black front flap; blue trousers; black
shin wraps and split-toe boots; black fingerless gloves with five bare tanned fingers each; A-pose with open hands and
separated fingers; nothing held; transparent background; for 01-04 the same character, pose, proportions and colours
as the primary; side views: in `03_left` the face points to image LEFT, in `04_right` to image RIGHT; the front view
symmetric apart from the strap and the chest panel. Stop after one corrective regeneration per view and record what
remains.

## Records

`references_hd/generation_runs.json`: one entry per generation (id, view, prompt, input paths with sha256, output
path, selected flag, reason, superseded runs). Contact sheet `references_hd/selected_views_review.png` (the five
selected images), written in run 2.

## Run 2 notes (after run 1)

Claude accepted `00_three_quarter.png` as the primary. In 01-04 keep exactly this character: the royal-blue hood with
the two pointed peaks and the black crown between them, the blue face mask, the eye slit with tanned skin and yellow
eyes, the fitted blue jacket crossed over the black chest panel, the two silver star emblems with gold centres, the
blue braided strap from his right shoulder to his left hip, the empty black scabbard on his back (its round open mouth
behind his left shoulder, no hilt), the wide black sash, the long black front flap to the knees (and a matching back
flap), the blue jacket tails over the hips, the blue trousers, the black wrapped shins and split-toe boots, the black
fingerless gloves with bare tanned fingers. Same A-pose, proportions and lean build. Side views: strict 90 degree
profiles; front and back straight on. In `02_back` the scabbard runs diagonally across the back from the left
shoulder down to the right hip and the strap and sash show. Keep at least 60 px of margin and make sure no faint
alpha pixels reach the canvas edges.
