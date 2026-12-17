# Codex brief: MM6 woman 5 (girle), a Might and Magic VI player portrait sheet, sheet B

Scope: image generation only, with your built-in image generation tool. Write only into
`level_generation/ui/mm6_heather_pc_20261217/girle`. No builds, no other edits, no scripts that alter pixels.

Sheet B holds portrait slots 29-56.

## Inputs (attached in this order)

1. `template_B.png`: LAYOUT, FRAMING AND STYLE TARGET. 28 transparent portraits of an existing Might and
   Magic VI party member (not the new character) in 7 columns x 4 rows, read left to right then top to bottom.
   Sheet 1092x728, slots 156x182, each portrait window 118x158 at inset (19,12). For every slot it defines the head
   size and position inside its window, the head angle and tilt, the gaze, the expression, how much of the head is
   visible (partial heads stay partial), the tall oval cut-out with only a short neck stub and no shoulders, the
   bright warm photographic studio lighting, and the state treatment (tints, stone, closed eyes, bruises, sores).
2. `identity.png`: IDENTITY. The NEW character's neutral face (transparent; view it over a solid colour).
3. `raw_A.png`: the ACCEPTED sheet A of this same character (transparent; view it over a solid colour). It is the
   identity master for this sheet: the same hair (volume, length, waves, colour, parting; not bigger, curlier or
   more orange, not glossier or neater), skin tone, face shape, earrings, lighting and rendering as sheet A, and the same head size: a
   frontal head in this sheet fills its window exactly as much as a frontal head in sheet A.

## The new character

A woman in her early twenties: long, thick, tousled wavy hair with flyaway strands, darker brown at the roots and crown turning golden caramel and honey toward the ends, swept back from the forehead, parted slightly on her own right (viewer's left), the fuller mass falling on the viewer's right; a longish oval face with a defined jaw and chin, strong straight dark-brown brows, deep-set warm brown eyes under slightly heavy lids, a strong straight nose, full lips in a deep natural red, light skin with a warm golden tan and a few faint freckles; a calm, serious look; small simple gold drop earrings; no headband, no circlet, no necklace.

## What to produce

One image: the new character drawn into the 28 slots of input 1, so the result can replace the template character
in the same game without looking out of place.

- Identity, hair (length, waves, colour, streaks, side parting), face proportions, eyes, brows, lips, skin tone and
  the small gold drop earrings come from input 2 and the sheet A identity master. Do not copy the template's face, blonde hair,
  headband or large earrings: the new character wears no headband.
- Framing comes from input 1: same head size in its window (the face as large as the template's face), same
  horizontal centre, same oval cut-out and lower cut-off with only a short neck stub, same head angle, tilt and gaze
  direction, same partial/low position for ducking slots. Her long hair falls down both sides of the face and is
  cut by the oval edge as the template's hair is; it never widens the head beyond the template's head with its hair.
  No shoulders, collar or clothing.
- Expression and state per slot, adjusted to the template's head angle (slot: meaning):
  - 29 (portrait 1): head shake: head turned far to the other side
  - 30 (portrait 2): nod: head tipped back, looking down along the nose at the viewer
  - 31 (portrait 3): nod: chin down, eyes looking up at the viewer from under the brows
  - 32 (portrait 4): nod: head tipped back, looking up
  - 33 (portrait 5): nod: head bowed, eyes looking down
  - 34 (portrait 6): dodge: head pulled back, surprised wide eyes, mouth open
  - 35 (portrait 7): dodge: head thrown back, mouth wide open crying out
  - 36 (portrait 8): dodge: ducking: only the top of the head and the eyes visible at the bottom of the window
  - 37 (portrait 9): hit, minor: head knocked to one side, wincing, hair tossed
  - 38 (portrait 10): hit, moderate: head knocked back and twisted, eyes half closed, mouth open
  - 39 (portrait 11): hit, major: head thrown far back, eyes closed, mouth open in pain
  - 40 (portrait 12): warm closed-mouth smile
  - 41 (portrait 13): smile showing teeth
  - 42 (portrait 14): frown: brows drawn together, mouth turned down
  - 43 (portrait 15): wince: brows knitted, eyes narrowed
  - 44 (portrait 16): worried: brows raised in the middle, lips parted
  - 45 (portrait 17): smile showing teeth, eyebrows raised a little
  - 46 (portrait 18): lopsided sceptical grimace, one corner of the mouth pulled
  - 47 (portrait 19): near tears: brows raised in the middle, mouth turned down and trembling
  - 48 (portrait 20): smug closed-mouth smile
  - 49 (portrait 21): excited: eyes wide, mouth wide open in a joyful shout
  - 50 (portrait 22): delighted: wide open laughing smile with teeth
  - 51 (portrait 23): annoyed: frowning, eyes narrowed
  - 52 (portrait 24): stern: brows lowered, lips pressed
  - 53 (portrait 25): disgust: nose wrinkled, upper lip raised, teeth showing
  - 54 (portrait 26): enraged: face flushed red, brows drawn hard together, nose wrinkled, lips pressed
  - 55 (portrait 27): laughing out loud: head tipped back, eyes squeezed, mouth wide open
  - 56 (portrait 28): shout: head tipped back, mouth wide open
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

- Copy the exact generated file, unmodified, to `raw_B.png`. If the result has a wrong grid count,
  touching portraits, no real transparency or the template's face instead of the new one, do ONE corrective
  regeneration and keep the first as `raw_B_rejected.png`.
- Write `generation_B.json`: exact prompt(s), input paths with sha256, output path, sha256, size, mode,
  and a one-paragraph self-check against this brief.
