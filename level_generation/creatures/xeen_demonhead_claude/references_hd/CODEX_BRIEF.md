# Codex brief: HD modelling references for the Demon head (World of Xeen)

Scope: image generation only. Write ONLY into `level_generation/creatures/xeen_demonhead_claude/references_hd/`. Do
not edit any other file, do not run builds, do not call Meshy. Use your built-in image generation tool.

This is the **Demon / Devil** of Might and Magic IV: Clouds of Xeen (1992), rebuilt as ONE 3D creature for an
MM6-8-style first-person RPG. The original game drew it only from the FRONT, as small low-resolution sprites, in two
colourings (the black Demon and the red Devil). Our 3D model is one shape that is later recoloured per tier, so the
references show ONE neutral design that both sprites can be painted onto. Your job is a faithful high-definition
reconstruction as a 3D modelling reference, not a new design.

## Inputs (attached in this order)

1. `native/sheet_devil_front.png`: two ORIGINAL idle frames of the Devil (Xeen image 70), front view, enlarged 4x with
   hard pixels. **The shape authority**: a floating horned demon HEAD with no body. The flat grey background is NOT
   part of the creature. Left frame mouth nearly shut, right frame mouth open showing the fangs.
2. `native/sheet_demon_front.png`: two ORIGINAL frames of the Demon (Xeen image 64), front view, enlarged 4x. Take
   from it ONLY: the big, blocky, crowded teeth of the grin, the black-and-red veined skin, and the ragged root-like
   tendrils hanging under the jaw. The flat grey background is NOT part of the creature. Ignore the blood splashes.
3. `native/sheet_devil_attack.png`: two ORIGINAL attack frames of the Devil (the green circles are a spell effect;
   ignore them). Use it ONLY to understand how wide the mouth opens.
4. (run 2 only) the selected `references_hd/00_three_quarter.png`.

## Deliverables

Five masters in `references_hd/`, one head each, the whole head with horns, spikes and tendrils inside the frame with
at least 80 px of margin on every side, unresized returns, **1536x1024 LANDSCAPE**, true transparent background, no
floor, no ground shadow, no text:

| File | View |
|---|---|
| `00_three_quarter.png` | front three-quarter: the face toward image RIGHT and turned about 35 degrees toward the camera (we see the whole face, both eyes, the open mouth and the head's LEFT side with its horn root, cheek spikes and jaw hinge), camera a little above eye level |
| `01_front.png` | straight front: the face toward the camera, symmetric (the view of the original sprites) |
| `02_back.png` | straight back (the back of the skull toward the camera; horns and spikes seen from behind) |
| `03_left.png` | the head's LEFT side: strict 90 degree profile, the face toward image LEFT |
| `04_right.png` | the head's RIGHT side: strict 90 degree profile, the face toward image RIGHT |

Run 1: generate `00_three_quarter.png` only, check it, at most one corrective regeneration, then stop.
Run 2 (separate invocation): `01`-`04` with the selected `00` as input 4. At most one corrective regeneration per view.

## Prompt content (adapt per view)

TASK CONTEXT - GAME ASSET: a faithful high-definition 3D modelling reference of the Devil / Demon from the 1992 game
Might and Magic IV: Clouds of Xeen, reconstructed from its original low-resolution front sprites. Not a new design.
Use case: 3D creature modelling reference sheet view. Near-orthographic camera, even soft neutral studio light (no
dramatic lighting, no rim light, no coloured reflections, no strong shadows: the light is baked into the texture),
painterly-realistic dark-fantasy game materials, sharp fine detail, a credible fully three-dimensional object.

Identity (from the original frames): a huge disembodied DEMON HEAD, about 1 m wide across the cheeks, with NO body,
no neck and no shoulders: the head alone floats in the air. SHAPE: a broad, low, menacing demon face, wider than tall,
with a heavy armoured-looking brow, the face tapering to a POINTED CHIN. On top of the forehead, in the middle, a
round red bulb-like crest (a small dome) with a second smaller bulb just below it between the eyes. EYES: two
narrow, slanted, angry eyes that GLOW yellow-white, set under the brow ridges. HORNS: two large horns rising from the
top corners of the head, sweeping OUTWARD and UP and curling back inward at the tips (like a bull's or ram's horns
seen from the front), smooth with faint lengthwise grain, plain brown-grey horn material. CHEEK SPIKES: on EACH side
of the face, THREE long curved spikes (claw- or tentacle-like, thick at the root and pointed) grow out of the cheeks
and jaw and curve outward and backward, the upper one roughly level with the eyes, the lower two along the jaw; they
are glossy dark red. SKIN: black, hard, leathery-plated skin with a network of thin glowing-RED VEINS / cracks over
the whole face (as in both sprites). MOUTH: a WIDE mouth across the lower face, held clearly OPEN, a dark red-black
gullet inside, and a mouth FULL OF TEETH: a crowded upper row and lower row of LARGE, thick, blocky, slightly uneven
fangs and molar-like teeth (about 8-10 per row visible from the front, the outer ones longer like canines), ivory-tan
in colour, each tooth clearly separated from its neighbours and from the other row. The LOWER JAW is a separate
hinged part (its hinge under the cheek spikes). TENDRILS: a short fringe of ragged black root-like tendrils with red
veins hangs below the jaw and chin (shorter than the face height).

Colours here are NEUTRAL reference colours (we recolour later): black skin with red veins, brown-grey horns,
ivory-tan teeth, dark red spikes, glowing yellow eyes, red crest.

Pose (identical in all five views): the head upright and level, as if looking straight ahead. The MOUTH OPEN: the lower
jaw dropped so that a clear DARK GAP (about one tooth height, or a little more) separates the upper and the lower
tooth row along the whole mouth. Both tooth rows fully visible.

Do NOT: add a body, neck, shoulders, wings, arms, hands, a crown, a helmet, armour pieces, jewellery, weapons or any
object; add fire, flames, smoke, sparks, blood splashes, drool or any effect; add more or fewer than two horns or
three spikes per side; make it a cyclops or put an eye inside the mouth; close the mouth; tilt the head; make it a
cartoon or a mask (it is a living head with depth); crop any part; draw a floor, a ground shadow, a background or
text.

## Per-image checks (re-run before you select a view)

Whole head with both horns, all six cheek spikes and the tendrils inside the frame with margins; black red-veined
skin; two slanted glowing eyes; red crest bulbs on the forehead; two horns curling outward and up; three curved red
spikes per side; a wide open mouth with crowded large separated teeth in both rows and a dark gap between the rows;
a separate lower jaw with a pointed chin; short tendrils under the jaw; no body, no neck, no effects; transparent
background; landscape 1536x1024; for 01-04 the same head, pose, jaw opening, proportions and colours as the primary;
side views: in `03_left` the face points to image LEFT, in `04_right` to image RIGHT; the front view symmetric. Stop
after one corrective regeneration per view and record what remains.

## Records

`references_hd/generation_runs.json`: one entry per generation (id, view, prompt, input paths with sha256, output
path, selected flag, reason, superseded runs). Contact sheet `references_hd/selected_views_review.png` (the five
selected views), written in run 2.

## Run 2 notes (after run 1)

Claude accepted `00_three_quarter.png` (the corrected second render) as the primary: black red-veined head, two brown
horns curling up and in, red crest bulb with a small one below, slanted glowing yellow eyes, three red curved spikes
per side, a wide open mouth with crowded large ivory-tan teeth (canines longer) and a dark gap, short veined tendrils
under the chin, clean alpha. In 01-04 keep exactly this head: same proportions, materials, colours, the SAME open jaw.
Draw the head a little SMALLER in the frame than the primary: keep at least 80 px between the horn tips (and every
other part) and every edge. Side views: strict 90 degree profiles at eye height showing the horn curve, the three
spikes on the near side, the open jaw with its hinge and the tendrils; the front view straight on and symmetric, like
the original sprites; in `02_back` show the back of the skull, both horns and the spikes from behind (no face).
