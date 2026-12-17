# Codex brief: MM6 woman 5 (girle), a Might and Magic VI player portrait sheet, sheet A

Scope: image generation only, with your built-in image generation tool. Write only into
`level_generation/ui/mm6_heather_pc_20261217/girle`. No builds, no other edits, no scripts that alter pixels.

Sheet A holds portrait slots 01-28.

## Inputs (attached in this order)

1. `template_A.png`: LAYOUT, FRAMING AND STYLE TARGET. 28 transparent portraits of an existing Might and
   Magic VI party member (not the new character) in 7 columns x 4 rows, read left to right then top to bottom.
   Sheet 1092x728, slots 156x182, each portrait window 118x158 at inset (19,12). For every slot it defines the head
   size and position inside its window, the head angle and tilt, the gaze, the expression, how much of the head is
   visible (partial heads stay partial), the tall oval cut-out with only a short neck stub and no shoulders, the
   bright warm photographic studio lighting, and the state treatment (tints, stone, closed eyes, bruises, sores).
2. `identity.png`: IDENTITY. The NEW character's neutral face (transparent; view it over a solid colour).

## The new character

A woman in her early twenties: long, thick, tousled wavy hair with flyaway strands, darker brown at the roots and crown turning golden caramel and honey toward the ends, swept back from the forehead, parted slightly on her own right (viewer's left), the fuller mass falling on the viewer's right; a longish oval face with a defined jaw and chin, strong straight dark-brown brows, deep-set warm brown eyes under slightly heavy lids, a strong straight nose, full lips in a deep natural red, light skin with a warm golden tan and a few faint freckles; a calm, serious look; small simple gold drop earrings; no headband, no circlet, no necklace.

## What to produce

One image: the new character drawn into the 28 slots of input 1, so the result can replace the template character
in the same game without looking out of place.

- Identity, hair (length, waves, colour, streaks, side parting), face proportions, eyes, brows, lips, skin tone and
  the small gold drop earrings come from input 2. Do not copy the template's face, blonde hair,
  headband or large earrings: the new character wears no headband.
- Framing comes from input 1: same head size in its window (the face as large as the template's face), same
  horizontal centre, same oval cut-out and lower cut-off with only a short neck stub, same head angle, tilt and gaze
  direction, same partial/low position for ducking slots. Her long hair falls down both sides of the face and is
  cut by the oval edge as the template's hair is; it never widens the head beyond the template's head with its hair.
  No shoulders, collar or clothing.
- Expression and state per slot, adjusted to the template's head angle (slot: meaning):
  - 01 (portrait 1): neutral, mouth closed
  - 02 (portrait 2): broad happy smile showing the upper teeth
  - 03 (portrait 3): tired: eyelids a little lowered, lips together
  - 04 (portrait 4): asleep: eyes closed, head tilted far over to the viewer's left and down, lips slightly parted
  - 05 (portrait 5): fear: eyes wide, mouth open in a round O
  - 06 (portrait 6): drunk: dazed half-lidded eyes, loose crooked open smile, a little drool at the mouth corner
  - 07 (portrait 7): insane: staring wide eyes, wide open-mouthed manic grin with teeth
  - 08 (portrait 8): poisoned: sickly yellow-green skin over the whole face, dazed eyes, mouth hanging open
  - 09 (portrait 9): diseased: blotchy reddened skin with sores and pustules, glassy eyes, lips parted
  - 10 (portrait 10): paralyzed: blank fixed stare straight ahead, lips slightly parted
  - 11 (portrait 11): unconscious: eyes closed, a purple bruise around one eye, head tilted over to the viewer's left
  - 12 (portrait 12): petrified: the whole head, hair and earrings turned to rough grey stone, eyes blank
  - 13 (portrait 13): blink: eyes closed, face relaxed
  - 14 (portrait 14): eyes open, the faintest smile (not a wink)
  - 15 (portrait 15): lips slightly parted, eyes open
  - 16 (portrait 16): lips pressed together, slight displeasure
  - 17 (portrait 17): eyes rolled up, looking up, head level
  - 18 (portrait 18): eyes glancing to the side, head nearly frontal, as in the template
  - 19 (portrait 19): eyes glancing to the other side, head nearly frontal, as in the template
  - 20 (portrait 20): eyes nearly closed, looking down
  - 21 (portrait 21): talking: mouth closed, slight smile
  - 22 (portrait 22): talking: mouth open, teeth showing
  - 23 (portrait 23): talking: mouth open wider, teeth showing
  - 24 (portrait 24): talking: lips rounded in an O
  - 25 (portrait 25): head shake: head turned far to one side, as in the template
  - 26 (portrait 26): head shake: head turned half way
  - 27 (portrait 27): head shake: head turned slightly
  - 28 (portrait 28): head shake: head turned half way to the other side
- Her own features never mirror: the side parting stays on her own right (viewer's left), the larger mass of hair
  on the viewer's right in frontal slots; in turned or tilted slots the hair follows the head naturally.
- Poisoned, diseased, stone and enraged slots treat the whole head as the template's state does: sickly
  yellow-green skin, blotchy sores, grey stone (hair and earrings too), flushed red. Every other slot keeps the
  identity's colours exactly.
- Injury slots: bruising and a pained or dazed expression as in the template; no open wounds.
- Style: the photographic Might and Magic VI party-portrait look of input 1 (warm even studio light, natural
  saturated skin, crisp hair strands). Fresh high-resolution rendering with real fine detail; no pixel-art
  enlargement, painterly strokes or blur.

## Transparency and layout

- Genuinely transparent RGBA background (alpha 0) outside each oval portrait. No checkerboard, painted backdrop,
  shadow or halo. Clean thin antialiased edges. Transparency can look brown or grey in a preview: check the
  alpha channel before rejecting a result for its background.
- EXACTLY 7 columns x 4 rows, 28 separate portraits in reading order, generous uniform transparent gutters so
  no two portraits touch. Landscape around 1536x1024. No text, labels, borders, rings or guide marks.

## Records

- Copy the exact generated file, unmodified, to `raw_A.png`. If the result has a wrong grid count,
  touching portraits, no real transparency or the template's face instead of the new one, do ONE corrective
  regeneration and keep the first as `raw_A_rejected.png`.
- Write `generation_A.json`: exact prompt(s), input paths with sha256, output path, sha256, size, mode,
  and a one-paragraph self-check against this brief.
