# Codex brief: HD design references for the Beholder Bat (World of Xeen)

Scope: image generation only. Write ONLY into `level_generation/creatures/xeen_beholderbat_claude/references_hd/`. Do
not edit any other file, do not run builds, do not call Meshy. Use your built-in image generation tool.

This is the **Beholder Bat** of Might and Magic V: Darkside of Xeen (1993), Darkside picture 18, rebuilt as a 3D
creature for an MM6-8-style first-person RPG. The original game drew it only from the FRONT. The 3D model is built by
hand in Blender (no Meshy), so these images are DESIGN references for the parts the sprite never shows: the creature
seen from the three-quarter front and from the back. Faithful reconstruction, not a new design.

## Inputs (attached in this order)

1. `native/sheet_front_wings.png`: two ORIGINAL idle frames (front view, enlarged 4x with hard pixels). **The shape
   authority.** The flat grey background is NOT part of the creature.
2. `native/sheet_front_wingsdown.png`: two ORIGINAL frames with the wings swept down (the downstroke).
3. `native/sheet_attack.png`: two ORIGINAL attack frames. Left: the pupil glows orange and shoots a yellow fire beam
   (ignore the beam and the fire splash, they are effects). Right: wings folded down around the eye (pain/death).

## Deliverables

Two images in `references_hd/`, one creature each, the whole creature with both wing tips inside the frame with at
least 80 px of margin on every side, unresized returns, **1536x1024 LANDSCAPE**, true transparent background, no
floor, no ground shadow, no text:

| File | View |
|---|---|
| `00_three_quarter.png` | front three-quarter: the big eye faces image RIGHT and is turned about 35 degrees toward the camera (we see the big eye's iris clearly, the small top eye, and the creature's LEFT side: how the red cap wraps around the eyeball and where the left wing roots), camera a little above the eye |
| `02_back.png` | straight back: the back of the eyeball and the back of the red cap toward the camera, both wings spread, wing bones seen from behind |

Generate `00_three_quarter.png` first, check it, at most one corrective regeneration. Then generate `02_back.png` with
the selected `00` as an extra input, at most one corrective regeneration. Then stop.

## Prompt content (adapt per view)

TASK CONTEXT - GAME ASSET: a faithful high-definition 3D modelling reference of the Beholder Bat from the 1993 game
Might and Magic V: Darkside of Xeen, reconstructed from its original low-resolution front sprites. Not a new design.
Near-orthographic camera, even soft neutral studio light (no dramatic light, no rim light, no strong shadows),
painterly-realistic dark-fantasy game materials, sharp fine detail, a credible fully three-dimensional creature.

Identity (from the original frames): a flying creature whose body is ONE BIG EYEBALL. THE EYEBALL: a large glossy
sphere with a YELLOW sclera (lemon yellow, not white), thin red blood veins creeping over it from the cap, a large
BLUE iris with darker radial fibres and a dark blue rim, a round black pupil, and a small white wet highlight. It
looks straight ahead. THE CAP: on top of the eyeball sits a fleshy, dark RED muscular cap, like a hood or a clenched
claw: it covers the top third of the eyeball and sends two thick red bands down both sides of the eyeball, gripping
it like a horseshoe (the bands end about halfway down the eyeball's sides); red root-like veins run from the cap's
front edge into the yellow sclera. THE SMALL EYE: on the top front of the cap, a small almond-shaped eye with
red-pink eyelids, a white sclera and a blue iris, looking forward. THE WINGS: two large BAT WINGS rooted at the top
sides of the cap (a short curled red shoulder joint each), each wing about twice as long as the eyeball is wide,
spread wide to the sides and slightly raised: RED wing bones (an arm bone and four long finger bones fanning out),
a red leading edge, and BLACK leathery membranes stretched between the finger bones, the trailing edge scalloped
between the finger tips. No legs, no feet, no tail, no mouth, no teeth.

Colours: yellow sclera, blue iris, black pupil, dark red cap and wing bones, black wing membranes.

Pose: hovering, level, wings spread wide as in the original idle frames.

Do NOT: add legs, feet, claws, a tail, a mouth, teeth, horns, eyestalks, extra eyes (exactly one big eye and one
small eye), fur, armour, jewellery or any object; add fire, beams, smoke or sparks; make the sclera white; make the
membranes red; crop a wing; draw a floor, a ground shadow, a background or text.

## Per-image checks (re-run before you select a view)

- exactly one big eye (yellow sclera, blue iris) and one small eye on the cap's top front;
- the red cap with two side bands gripping the eyeball;
- two bat wings with red bones and black membranes, four finger bones each, both tips inside the frame;
- 1536x1024, transparent background, nothing cropped, no text.

## Records

Write `generation_runs.json` (per run: id, prompt, input sha256, output path, selected flag, reason, superseded runs)
and a `selected_views_review.png` contact sheet of the selected images.
