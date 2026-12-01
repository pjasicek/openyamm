# Codex brief: HD modelling references for the Giant (World of Xeen, Darkside image 22)

Scope: image generation only. Write ONLY into `level_generation/creatures/xeen_giant_claude/references_hd/`. Do not
edit any other file, do not run builds, do not call Meshy. Use your built-in image generation tool.

This is the **Giant** of Might and Magic V: Darkside of Xeen (1993), rebuilt as a 3D creature for an MM6-8-style
first-person RPG. The original game drew it only from the FRONT, as small low-resolution sprites. Your job is a
faithful high-definition reconstruction of that creature as a 3D modelling reference, not a new design.

## Inputs (attached in this order)

1. `native/sheet_standing_front.png`: two ORIGINAL standing frames (front view), enlarged 4x with hard pixels. This is
   the identity, proportion and colour authority. The flat grey background is NOT part of the creature. The two
   bloody iron hooks in its fists are separate weapons: do NOT draw them.
2. `native/sheet_attack.png`: three ORIGINAL attack frames (the red splashes are blood: do NOT draw them). They show
   the face, the arm bands and the hands more clearly.
3. (run 2 only) the selected `references_hd/00_three_quarter.png`.

## Deliverables

Five images in `references_hd/`, 1024x1536 portrait, the whole figure inside the frame with at least 60 px of margin
on every side, unresized returns, true transparent background, no floor, no ground shadow, no text:

| File | View |
|---|---|
| `00_three_quarter.png` | the body in A-pose, front three-quarter: the face toward image RIGHT and turned about 35 degrees toward the camera (we see the face and its LEFT side), camera at chest height, slightly above |
| `01_front.png` | straight front, symmetric A-pose |
| `02_back.png` | straight back |
| `03_left.png` | its LEFT side: strict 90 degree profile, the face toward image LEFT |
| `04_right.png` | its RIGHT side: strict 90 degree profile, the face toward image RIGHT |

Run 1: generate `00_three_quarter.png` only, check it, at most one corrective regeneration, then stop.
Run 2 (separate invocation): `01`-`04` with the selected `00` as input 3. At most one corrective regeneration per view.

## Prompt content (adapt per view)

TASK CONTEXT - GAME ASSET: a faithful high-definition 3D modelling reference of the Giant from the 1993 game Might and
Magic V: Darkside of Xeen, reconstructed from its original low-resolution front sprite. Not a new design. Use case: 3D
character modelling reference sheet view. Near-orthographic camera, even soft neutral studio light (no dramatic
lighting, no rim light, no strong shadows: the light is baked into the texture), painterly-realistic game materials,
sharp fine detail, a slightly cartoonish fantasy brute as in the original.

Identity (from the original frames): a huge, brutish, fat male giant (an over-sized ogre-like brute), two eyes,
barrel body. SKIN: warm saturated ORANGE all over (orange like a ripe apricot, darker burnt-orange in the creases),
the same orange on head, arms, belly, legs and feet. HEAD: large, round and completely BALD on top; low heavy brow
with thick BLACK bristly eyebrows that sweep up and out like horns of hair; small fierce RED eyes; a broad flat nose;
a wide evil GRIN showing big square off-white teeth with dark gaps; pointed ears with a small black tuft of bristly
hair growing from each ear tip. BEARD: a big bushy JET-BLACK beard growing from the jaw and chin that spreads down
over the upper chest and onto the tops of the shoulders like a shaggy bib (no hair on the bald scalp). BODY: short
thick neck, massive rounded shoulders, heavy arms, big pot BELLY hanging over the waistband with a visible navel, bare
torso (no shirt, no vest). ARM BANDS: one plain dark-grey iron band round each UPPER arm, just below the shoulder.
HANDS: very big hands, each wrapped in DARK BROWN leather (fingerless wraps over the palm, the back of the hand and the
wrist); the five thick fingers stick out bare orange; dark short nails. TROUSERS: baggy MAGENTA-PURPLE cloth trousers,
very full over the hips and thighs, ending in ragged, torn hems just below the knees (calves bare); a dark
brown-black rope or cloth belt at the waist with short torn purple cloth flaps hanging over it at the hips. FEET:
bare, big flat orange feet with five thick toes and dark toenails.

Proportions: about 2.0 m as drawn in the reference (a giant scaled down to a man's height): head large for the body,
shoulders very broad, arms long and heavy, legs shorter and thick. Heavy, fat and strong, not muscular-lean.

Pose for 00-04 (identical in all five): neutral A-pose standing upright (NOT the original's wide crouched fighting
stance), arms straight and about 35 degrees from the body, clear of the belly, both hands open with the fingers
separated and visible, palms facing forward-down, a small gap between the legs, feet flat on one level. It holds
nothing.

Do NOT: draw the iron hooks, any weapon, blood or splashes; add a shirt, vest, armour, cape, necklace, belt buckle,
helmet, hair on the scalp or extra jewellery; make the skin brown, red or human-pink (it is ORANGE); make the trousers
blue or red (they are magenta-purple); give it one eye or horns; crop the hands, the head or the feet; draw a floor,
ground shadow, background or text.

## Per-image checks (re-run before you select a view)

Whole figure inside the frame with margins; orange skin everywhere; bald head with the black upswept eyebrows and the
black ear tufts; red eyes; grinning square teeth; the big black beard covering the upper chest; bare pot belly with a
navel; grey iron upper-arm bands on both arms; brown leather hand wraps with five bare orange fingers each; baggy
magenta-purple trousers with ragged hems below the knees; bare orange feet with five toes; A-pose with open hands and
separated fingers; nothing held; transparent background; for 01-04 the same creature, pose, proportions and colours as
the primary; side views: in `03_left` the face points to image LEFT, in `04_right` to image RIGHT; the front view
symmetric. Stop after one corrective regeneration per view and record what remains.

## Records

`references_hd/generation_runs.json`: one entry per generation (id, view, prompt, input paths with sha256, output
path, selected flag, reason, superseded runs). Contact sheet `references_hd/selected_views_review.png` (the five
selected images), written in run 2.

## Run 2 notes (after run 1)

Claude accepted `00_three_quarter.png` as the primary. In 01-04 keep exactly this creature: the same bald orange
head with the black upswept bristly eyebrows and the black tufts on the ear tips, red eyes, the wide grin with big
uneven off-white teeth, the huge curly jet-black beard from the jaw down over the upper chest, the bare orange torso
with the pot belly and navel, the plain grey iron bands on both upper arms, the dark brown leather wraps over the
wrists and hands with the five bare orange fingers and dark nails, the baggy magenta-purple trousers with the zig-zag
torn flaps over the twisted dark rope belt and the torn hems below the knees, the bare orange feet with five toes and
dark nails. Same A-pose, proportions and fat, heavy build. Side views: strict 90 degree profiles; front and back
straight on. In `02_back` the bald back of the head, the beard's edge showing at both sides of the neck, the bare
back, the rope belt and the trousers' seat. Keep at least 60 px of margin, and make the background FULLY transparent:
no glow, halo or semi-transparent colour around the figure (run 1's primary has a faint orange halo; do not copy it).
