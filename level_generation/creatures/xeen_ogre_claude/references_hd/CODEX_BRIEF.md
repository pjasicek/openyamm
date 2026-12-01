# Codex brief: HD modelling references for the Ogre (World of Xeen, Clouds of Xeen image 32)

Scope: image generation only. Write ONLY into `level_generation/creatures/xeen_ogre_claude/references_hd/`. Do not
edit any other file, do not run builds, do not call Meshy. Use your built-in image generation tool.

This is the **Ogre** of Might and Magic IV: Clouds of Xeen (1992), rebuilt as a 3D creature for an MM6-8-style
first-person RPG. The original game drew it only from the FRONT, as small low-resolution sprites. Your job is a
faithful high-definition reconstruction of that creature as a 3D modelling reference, not a new design.

## Inputs (attached in this order)

1. `native/sheet_standing_front.png`: two ORIGINAL standing frames (front view), enlarged 4x with hard pixels. This is
   the identity, proportion and colour authority. The flat grey background is NOT part of the creature.
2. `native/sheet_attack.png`: three ORIGINAL attack frames (flexing, roaring with a huge fanged mouth, lunging and
   spitting). The blue specks in the third frame are spit: do NOT draw them. They show the arms, hands and fingers
   more clearly. The model's mouth must be CLOSED in a grin as in input 1, not the roar.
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

TASK CONTEXT - GAME ASSET: a faithful high-definition 3D modelling reference of the Ogre from the 1992 game Might and
Magic IV: Clouds of Xeen, reconstructed from its original low-resolution front sprite. Not a new design. Use case: 3D
character modelling reference sheet view. Near-orthographic camera, even soft neutral studio light (no dramatic
lighting, no rim light, no strong shadows: the light is baked into the texture), painterly-realistic game materials,
sharp fine detail, a grotesque, slightly comical fantasy brute as in the original.

Identity (from the original frames): a squat, goblin-like brute with a HUGE head on a small round body and long thin
limbs. SKIN: warm medium BROWN (tan-brown like milk chocolate / tanned leather, lighter tan on the face highlights,
darker brown in the creases), the same brown on head, arms, legs and feet, with a few small pale warts and darker
mottling on the arms and legs. HEAD: enormous, wider than the shoulders' tops, a broad rounded rhomboid / onion
shape, completely BALD and smooth on top with a few small pale bumps; NO visible neck (the head sits straight on the
shoulders, its jaw resting on the top of the vest); low heavy brow ridge with short dark eyebrows set in a scowl;
small narrow GREY-BLUE eyes; a short broad flat nose with flared nostrils; a very WIDE evil GRIN from cheek to cheek
with thick RED lips, showing a row of off-white teeth with dark gaps and two short lower fangs; a broad jutting chin;
small ears low on the sides of the head. VEST: a shaggy, coarse, BLACK-and-charcoal-grey FUR tunic covering the
whole round torso from the base of the head to the hips like a sack, with short cap sleeves over the tops of the
shoulders; the fur is curly and dense; it ends in a rough hem at the upper thighs (it hides any belt or trousers).
ARMS: long and fairly thin, wiry muscles and veins, brown skin, longer than a human's (the hands hang to mid-thigh).
HANDS: large hands, four long knobbly fingers and a thumb on each, with pointed YELLOW claw-like nails. LEGS: thin,
bony, slightly bowed legs with knobbly knees, bare brown skin from the vest's hem down. FEET: very LONG, FLAT,
FROG-LIKE feet, splayed, each with THREE long webless toes ending in big pointed YELLOW claws (no other toes).

Proportions: about 1.8 m tall as drawn: head about a quarter of the height and very wide; round barrel torso hidden by
the fur; legs about as long as the torso; feet about 40 cm long. Not muscular-heroic: gangly limbs, big head, pot
body.

Pose for 00-04 (identical in all five): neutral A-pose standing upright (NOT the original's crouched, bow-legged
fighting stance), arms straight and about 35 degrees from the body, clear of the fur vest, both hands open with the
fingers separated and visible, palms facing forward-down, a gap between the legs, the three-toed feet flat on one
level and pointing forward. Mouth closed in the wide grin. It holds nothing.

Do NOT: draw a weapon, club, sword, armour, helmet, horns, belt, trousers, shoes, jewellery, blood, spit or splashes;
draw a neck; add hair on the scalp; make the skin green, grey, orange or human-pink (it is BROWN); make the fur brown
or white (it is BLACK/charcoal); give the feet five toes or the hands claws longer than the nails; open the mouth into
the roar; crop the hands, the head or the feet; draw a floor, ground shadow, background or text.

## Per-image checks (re-run before you select a view)

Whole figure inside the frame with margins; brown skin everywhere; the huge bald head with no neck, grey-blue eyes,
red-lipped wide grin with teeth and two lower fangs; black shaggy fur tunic from the head to the upper thighs with cap
sleeves; long thin brown arms with five-digit hands (four fingers and a thumb) and yellow nails; thin bare bowed legs;
long flat frog-like feet with exactly THREE toes each and yellow claws; A-pose with open hands and separated fingers;
nothing held; transparent background; for 01-04 the same creature, pose, proportions and colours as the primary; side
views: in `03_left` the face points to image LEFT, in `04_right` to image RIGHT; the front view symmetric. Stop after
one corrective regeneration per view and record what remains.

## Records

`references_hd/generation_runs.json`: one entry per generation (id, view, prompt, input paths with sha256, output
path, selected flag, reason, superseded runs). Contact sheet `references_hd/selected_views_review.png` (the five
selected images), written in run 2.

## Run 2 notes (after run 1)

Claude accepted `00_three_quarter.png` as the primary. In 01-04 keep exactly this creature: the same huge bald,
lumpy, warty brown head with no neck, the scowling brow, grey-blue eyes, the broad flat nose, the wide grin with thick
red lips, the uneven off-white teeth and the two short lower fangs, the shaggy black-and-grey curly fur tunic with
cap sleeves ending at the upper thighs, the long thin warty brown arms with the big four-fingered hands plus thumb
and the pointed yellow nails, the thin bare knobbly legs, and the long flat frog-like feet with exactly THREE toes each
and big pointed yellow claws. Same pose (arms straight, slightly away from the body, hands open with separated
fingers), proportions and colours. Side views: strict 90 degree profiles; front and back straight on. In `02_back`
the bald back of the head sitting straight on the fur, the fur tunic's back, the backs of the arms and legs and the
heels of the three-toed feet. Keep at least 60 px of margin, and make the background FULLY transparent: no glow, halo,
vignette or semi-transparent colour around the figure (run 1's primary has a faint orange and yellow halo; do not copy
it).
