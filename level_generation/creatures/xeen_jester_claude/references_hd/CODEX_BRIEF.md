# Codex brief: HD modelling references for the Mad Fool jester (World of Xeen, Clouds image 10)

Scope: image generation only. Write ONLY into `level_generation/creatures/xeen_jester_claude/references_hd/`. Do not
edit any other file, do not run builds, do not call Meshy. Use your built-in image generation tool.

This is the **Mad Fool** of Might and Magic IV: Clouds of Xeen (1992), a juggling jester, rebuilt as a 3D creature for
an MM6-8-style first-person RPG. The original game drew him only from the FRONT, as small low-resolution sprites. Your
job is a faithful high-definition reconstruction of that character as a 3D modelling reference, not a new design.

## Inputs (attached in this order)

1. `native/sheet_standing_front.png`: three ORIGINAL standing frames (front view), enlarged 4x with hard pixels. This
   is the identity, proportion and colour authority. The flat grey background and the black ground shadow are NOT part
   of the character. The red, green and blue balls are juggling balls in the air: they are NOT part of the reference
   (we model them separately), so leave them out.
2. `native/sheet_attack.png`: two ORIGINAL attack frames (hands raised and spread, mouth open). They show the hands,
   the face and the cap more clearly. The balls are again not part of the reference.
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

TASK CONTEXT - GAME ASSET: a faithful high-definition 3D modelling reference of the Mad Fool, a court jester from the
1992 game Might and Magic IV: Clouds of Xeen, reconstructed from its original low-resolution front sprite. Not a new
design. Use case: 3D character modelling reference sheet view. Near-orthographic camera, even soft neutral studio light
(no dramatic lighting, no rim light, no strong shadows: the light is baked into the texture), painterly-realistic game
materials, sharp fine detail. Neutral stance.

Identity (from the original frames): a slim, wiry adult male jester, about 1.72 m, with long thin limbs.
- FACE AND SKIN: dark brown skin. A lively, slightly manic grinning face: a wide grin with red lips and white teeth
  (one small gap between the front teeth), dark eyes, high cheekbones, raised eyebrows. Clean-shaven. No hair visible
  under the cap. Ears covered by the cap.
- CAP: a close-fitting jester's hood-cap that covers the head, the ears and the sides of the face and ends at the jaw.
  It is in the same grey-and-white diamond check as the suit (darker grey overall, silvery). THREE soft cloth points
  come off the top: one on each side that curls outward and DOWN beside the head, and one in the middle that flops
  backward over the crown. Each point ends in a small round GOLD BELL.
- SUIT: one close-fitting full-body harlequin suit (a body stocking) from neck to ankles and down the arms to the
  wrists, covered all over in a bold DIAMOND (lozenge) CHECK pattern of silver-grey, white and charcoal-black
  diamonds, about 8-10 cm per diamond, with a satin sheen. No collar ruff, no belt, no skirt, no tabard. Slightly
  padded shoulders.
- HANDS: bare, dark brown skin, long fingers, five per hand, no gloves.
- SHOES: soft tan-brown leather ankle boots with slightly pointed, slightly upturned toes and a rolled cuff at the
  ankle; flat soles.

Pose for 00-04 (identical in all five): neutral A-pose standing upright, arms straight and about 35 degrees from the
body, both hands open with the five fingers separated and visible, palms facing forward-down, a small gap between the
legs (not the original's bent juggling stance), feet flat on one level. He holds nothing.

Do NOT: draw juggling balls, any object in the hands, effects, sparks, glow or motion lines; add a cape, ruff collar,
belt, pouches, armour, gloves, a hat brim, a mask or a scepter; change the colours (dark brown skin; silver-grey,
white and charcoal diamond check on suit and cap; gold bells; tan-brown boots); give the cap more or fewer than three
points or leave off the bells; crop the hands, the cap points or the feet; draw a floor, ground shadow, background or
text.

## Per-image checks (re-run before you select a view)

Whole figure inside the frame with margins; dark brown skin on face and hands; grinning face with red lips and teeth;
grey-white diamond-check cap covering head and ears with exactly three points, two curling down at the sides and one
flopping back, each with a gold bell; the full-body grey-white-black diamond-check suit with no belt or collar; bare
brown hands with five separated fingers; tan-brown pointed ankle boots; A-pose with open hands; nothing held; no
balls; transparent background; for 01-04 the same character, pose, proportions and colours as the primary; side
views: in `03_left` the face points to image LEFT, in `04_right` to image RIGHT; the front view symmetric. Stop after
one corrective regeneration per view and record what remains.

## Records

`references_hd/generation_runs.json`: one entry per generation (id, view, prompt, input paths with sha256, output
path, selected flag, reason, superseded runs). Contact sheet `references_hd/selected_views_review.png` (the five
selected images), written in run 2.

## Run 2 notes (after run 1)

Claude accepted `00_three_quarter.png` as the primary. In 01-04 keep exactly this character: the dark brown skin and
grinning red-lipped face with the tooth gap, the close hood-cap in the silver-grey and charcoal diamond check with its
three soft points (two curling down beside the head, one flopping back over the crown) each ending in a round gold
bell, the full-body diamond-check suit with slightly puffed shoulders and no belt or collar, the bare brown hands, the
tan-brown slouched ankle boots with rolled cuffs and pointed, upturned toes. Same A-pose (arms straight about 35
degrees from the body, hands open with five separated fingers), same proportions and slim build. Side views: strict
90 degree profiles; front and back straight on. In `02_back` the third cap point and its bell hang down the back of
the head. Keep at least 60 px of margin and make sure no faint alpha pixels reach the canvas edges.
