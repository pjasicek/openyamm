# Codex brief: HD modelling references for the Evil Archer (World of Xeen, Clouds image 43)

Scope: image generation only. Write ONLY into `level_generation/creatures/xeen_archer_claude/references_hd/`. Do not
edit any other file, do not run builds, do not call Meshy. Use your built-in image generation tool.

This is the **Evil Archer** of Might and Magic IV: Clouds of Xeen (1992), rebuilt as a 3D creature for an MM6-8-style
first-person RPG. The original game drew him only from the FRONT, as small low-resolution sprites. Your job is a
faithful high-definition reconstruction of that character as a 3D modelling reference, not a new design.

## Inputs (attached in this order)

1. `native/sheet_standing_front.png`: three ORIGINAL standing frames (front and slight three-quarter view), enlarged
   4x with hard pixels. This is the identity, proportion and colour authority. The flat grey background is NOT part
   of the character. He holds a longbow and an arrow across his body: in the reference images you draw he holds
   NOTHING (the bow is modelled separately).
2. `native/sheet_attack.png`: three ORIGINAL attack frames (drawing the bow). They show his face, short hair and bare
   arms more clearly.
3. (run 2 only) the selected `references_hd/00_three_quarter.png`.

## Deliverables

Five body images plus one prop sheet in `references_hd/`. Body images 1024x1536 portrait, the whole figure inside the
frame with at least 60 px of margin on every side, unresized returns, true transparent background, no floor, no
ground shadow, no text:

| File | View |
|---|---|
| `00_three_quarter.png` | the body in A-pose, front three-quarter: the face toward image RIGHT and turned about 35 degrees toward the camera (we see the face and his LEFT side), camera at chest height, slightly above |
| `01_front.png` | straight front, symmetric A-pose |
| `02_back.png` | straight back (the quiver on his back is fully visible) |
| `03_left.png` | his LEFT side: strict 90 degree profile, the face toward image LEFT |
| `04_right.png` | his RIGHT side: strict 90 degree profile, the face toward image RIGHT |
| `bow.png` (run 2) | prop sheet, 1024x1536, plain BLACK background: one plain wooden LONGBOW standing vertical, strung, its string a straight vertical line on image LEFT and the bow's belly curving to the right, the top tip about 30 px from the top edge and the bottom tip about 30 px from the bottom edge; to the right of it ONE arrow, vertical, point UP. Flat even light, no glow, no halo, no shadow |

Run 1: generate `00_three_quarter.png` only, check it, at most one corrective regeneration, then stop.
Run 2 (separate invocation): `01`-`04` and `bow.png` with the selected `00` as input 3. At most one corrective
regeneration per view.

## Prompt content (adapt per view)

TASK CONTEXT - GAME ASSET: a faithful high-definition 3D modelling reference of the Evil Archer from the 1992 game
Might and Magic IV: Clouds of Xeen, reconstructed from its original low-resolution front sprite. Not a new design.
Use case: 3D character modelling reference sheet view. Near-orthographic camera, even soft neutral studio light (no
dramatic lighting, no rim light, no strong shadows: the light is baked into the texture), painterly-realistic game
materials, sharp fine detail.

Identity (from the original frames): an adult MAN, about 1.80 m, lean and wiry woodsman's build, warm medium-brown
tanned skin. HEAD: short, dark-brown, slightly curly cropped hair; clean-shaven; a hard, sullen face (a bandit
archer), dark eyes, strong brows; ears visible.
SHOULDER CAPE: a short tan-brown suede LEATHER capelet (mantle) covering both shoulders and the upper chest and upper
back, with a small standing collar round the neck; its lower hem, at mid-chest height, is cut in square DAGS
(a row of small rectangular notches) all the way round. It ends at the top of the upper arm: the arms come out from
under it.
TUNIC: under the capelet a darker brown, mottled, worn leather jerkin (sleeveless) down to the upper thigh, with a
narrow TEAL-cyan trim band along its bottom hem; a plain dark-brown leather belt with a small iron buckle at the
waist.
ARMS: BARE brown arms from under the capelet to the hands; a short brown leather bracer on each forearm just above the
wrist; bare hands, five fingers each.
LEGS: close-fitting BLACK short breeches from the tunic hem to just above the knee; bare brown lower legs.
BOOTS: soft brown leather ankle boots with a wide turned-down cuff at the top, low heels.
QUIVER (add this; the sprite hides his back): a cylindrical brown leather quiver on his BACK, worn diagonally, its
open top behind his LEFT shoulder showing about eight arrows with WHITE feather fletching; held by a narrow dark
leather strap that runs from over his LEFT shoulder diagonally across the chest to under his RIGHT arm (the strap is
visible on the front over the tunic, under the capelet's hem).

Pose for 00-04 (identical in all five): neutral A-pose standing, arms straight and about 35 degrees from the body,
both hands open with the fingers separated and visible, palms facing forward-down, a small gap between the legs (not
the original's stance), feet flat on one level. He holds NOTHING.

Do NOT: draw the bow or an arrow in his hands in the body views; add a hood, cloak, long cape, hat, helmet, armour
plates, metal, sleeves, gloves, a beard, tattoos or extra straps and pouches; change the colours (tan capelet, darker
brown jerkin, teal hem trim, black breeches, brown boots, brown skin); crop the hands, the head or the boots; draw a
floor, ground shadow, background or text.

## Per-image checks (re-run before you select a view)

Whole figure inside the frame with margins; adult man with short dark curly hair, no beard; tan leather capelet with
the square-dagged hem at mid-chest and a small collar; darker brown sleeveless jerkin with the teal hem trim; belt;
bare arms with brown forearm bracers; five fingers on each open hand; black short breeches, bare lower legs, brown
cuffed ankle boots; quiver on the back with white-fletched arrows over the LEFT shoulder and its strap across the chest;
A-pose with open hands; nothing held; transparent background; for 01-04 the same character, pose, proportions and
colours as the primary; side views: in `03_left` the face points to image LEFT, in `04_right` to image RIGHT (the
quiver's arrow tops are on his left shoulder side in every view); the front view symmetric apart from the strap.
`bow.png`: one longbow, string straight on image LEFT, tips near the top and bottom edges, one arrow point up on the
right, black background, no glow. Stop after one corrective regeneration per view and record what remains.

## Records

`references_hd/generation_runs.json`: one entry per generation (id, view, prompt, input paths with sha256, output
path, selected flag, reason, superseded runs). Contact sheet `references_hd/selected_views_review.png` (the five
selected body images), written in run 2.

## Run 2 notes (after run 1)

Claude accepted `00_three_quarter.png` as the primary (its alpha was hardened to 0/255 afterwards; the raw return is
`00_three_quarter_raw.png`). In 01-04 keep exactly this character: the short dark curly hair, clean-shaven hard face,
the tan suede capelet with the standing collar and the square-dagged hem, the darker mottled brown sleeveless jerkin
with the teal hem band, the brown belt with the iron buckle, the diagonal dark strap from his LEFT shoulder to under his
RIGHT arm, the brown quiver on his back with white-fletched arrows over his LEFT shoulder, bare muscular arms with the
brown forearm bracers, open hands, black short breeches to just above the knee, bare lower legs, tan cuffed ankle boots.
Same A-pose, proportions and build. Side views: strict 90 degree profiles; front and back straight on. In `02_back`
the quiver lies diagonally across the back (top behind his LEFT shoulder, bottom near his RIGHT hip) and the capelet's
dagged hem runs round the back. Keep at least 60 px of margin and make sure no faint alpha pixels reach the canvas
edges (no soft haze or glow in the transparent area). Then `bow.png` as in the deliverables table.
