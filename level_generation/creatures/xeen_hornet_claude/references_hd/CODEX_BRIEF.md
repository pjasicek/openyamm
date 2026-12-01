# Codex brief: HD modelling references for the Hell Hornet (World of Xeen)

Scope: image generation only. Write ONLY into `level_generation/creatures/xeen_hornet_claude/references_hd/`. Do not
edit any other file, do not run builds, do not call Meshy. Use your built-in image generation tool.

This is the **Hell Hornet** of Might and Magic V: Darkside of Xeen (1993), rebuilt as a 3D creature for an MM6-8-style
first-person RPG. The original game drew it only from the FRONT, as small low-resolution sprites (Darkside image 20).
Your job is a faithful high-definition reconstruction of that creature as a 3D modelling reference, not a new design.

## Inputs (attached in this order)

1. `native/sheet_codex.png`: three ORIGINAL frames enlarged 4x with hard pixels, on flat grey (the grey is NOT part of
   the creature): hovering with the wings up (left), hovering with the wings down (middle), and attacking (right: the
   big red cone is its red proboscis thrust straight at the viewer, seen end-on in perspective; it is a thin red tube in
   the rest pose). Identity, proportion and colour authority. The creature is seen from the front only.
2. (run 2 only) the selected `references_hd/00_three_quarter.png`.

## Deliverables

Five masters in `references_hd/`, one creature each, the whole creature (wing tips, antennae and legs included) inside
the frame with at least 60 px of margin on every side, unresized returns, **1536x1024 LANDSCAPE**, true transparent
background, no floor, no ground shadow, no text:

| File | View |
|---|---|
| `00_three_quarter.png` | front three-quarter: the head toward image RIGHT and turned about 35 degrees toward the camera (we see the face and the creature's LEFT side), camera a little above |
| `01_front.png` | straight front, symmetric (like the original frames) |
| `02_back.png` | straight back |
| `03_left.png` | the creature's LEFT side: strict 90 degree profile, the head toward image LEFT |
| `04_right.png` | the creature's RIGHT side: strict 90 degree profile, the head toward image RIGHT |

Run 1: generate `00_three_quarter.png` only, check it, at most one corrective regeneration, then stop.
Run 2 (separate invocation): `01`-`04` with the selected `00` as the last input. At most one corrective regeneration per
view. Records: `references_hd/generation_runs.json` (id, view, prompt, input paths with sha256, output path, selected
flag, reason, superseded runs) and, in run 2, the contact sheet `references_hd/selected_views_review.png`.

## Prompt content (adapt per view)

TASK CONTEXT - GAME ASSET: a faithful high-definition 3D modelling reference of the Hell Hornet from the 1993 game Might
and Magic V: Darkside of Xeen, reconstructed from its original low-resolution front sprites. Not a new design. Use case:
3D creature modelling reference sheet view. Near-orthographic camera, even soft neutral studio light (no dramatic
lighting, no rim light, no strong shadows: the light is baked into the texture), painterly-realistic game materials,
sharp fine detail, a credible fully three-dimensional creature.

Identity (from the original frames): a giant flying insect, half beetle and half hornet, about 1.6 m from wing tip to
wing tip, hovering in the air.
- CHITIN: glossy, smooth dark TEAL blue-green over the head, thorax and abdomen, with lighter cyan-blue highlights on
  the top of the head.
- HEAD: a rounded, smooth teal head with a short ridge down the middle of the face; two LARGE bulging compound eyes on
  the upper sides of the head, olive-gold/yellow with a fine dark honeycomb mesh; two long, thin, BEADED teal antennae
  (a chain of small round beads) rising from the top of the head and curving out to the sides, ending in a small
  knob. Below the eyes, short dark teal mandibles and ribbed mouthparts around a thin RED proboscis (a slim red tube,
  about a head's length, hanging straight down from the mouth).
- THORAX: compact, teal, ribbed plates on the front, carrying the wings and the legs.
- ABDOMEN: a large, round, egg-shaped teal abdomen, glossy and smooth with faint ring segments, hanging down and back
  below the thorax (the body is pitched tail-down about 40 degrees, as a hovering insect hangs). No visible stinger
  needed beyond a small blunt tip.
- LEGS: SIX legs, glossy BLACK, each leg made of bulbous rounded segments (thick spindle-shaped femur and tibia, thin
  pointed tarsus), the front pair raised forward and out at the sides of the head, the middle and hind pairs hanging
  down and out below the body. Clear air gaps between the legs and the body.
- WINGS: ONE pair of large LEAF-SHAPED wings, opaque bright YELLOW-GREEN with darker green veins and a darker green
  centre, like big leaves (not transparent), attached at the top of the thorax and spread out flat to the sides,
  nearly horizontal (as in the left frame, slightly raised). The wings do not overlap the body.

Pose (identical in all five views): hovering, wings spread to the sides, legs relaxed and separated, antennae up and
out, proboscis hanging down, mouth closed.

Do NOT: draw the red cone of the attack frame (that is the proboscis in a thrust, not part of the rest pose); add a
second pair of wings, transparent wings, a big wasp stinger, extra legs, armour, weapons or a background; change the
colours (teal chitin, black legs, yellow-green wings, gold eyes, red proboscis); make it cartoonish; crop the wings, the
antennae or the legs; draw a floor, a shadow or text.

## Per-image checks

Whole insect inside the frame with margins (wing tips and antennae included); glossy teal head, thorax and round
abdomen; big gold compound eyes; beaded teal antennae; six black segmented legs; one pair of opaque yellow-green leaf
wings spread flat; thin red proboscis; transparent background; landscape 1536x1024; 01-04 identical creature and pose;
`03_left` head to image LEFT, `04_right` head to image RIGHT.

## Run 2 notes (after run 1)

Claude accepted `00_three_quarter.png` (run1-001, the first render) as the primary. In 01-04 keep exactly this creature: the same
proportions, colours, pose and number of legs and wings. Side views: strict 90 degree profiles (the wings then seen
edge-on or slightly foreshortened); front and back straight on. Keep at least 60 px of margin and no faint alpha pixels
at the canvas edges.
