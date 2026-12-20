# Codex brief: Ysolde the moon hunter, a Might and Magic VII player portrait sheet, sheet A

Scope: image generation only, with your built-in image generation tool. Write only into
`examples/mods/bloodmoon_isle/source/portraits`. No builds, no other edits, no scripts that alter pixels.

Sheet A holds portrait slots 01-28.

## Inputs (attached in this order)

1. `template_A.png`: LAYOUT, FRAMING AND STYLE TARGET. 28 transparent portraits of an existing Might and Magic VII
   party member (not the new character) in 7 columns x 4 rows, read left to right then top to bottom. Sheet 1092x728,
   slots 156x182, each portrait window 118x158 at inset (19,12). For every slot it defines the head size and position
   inside its window, the head angle and tilt, the gaze, the expression, how much of the head is visible (partial
   heads stay partial), the tall oval cut-out with only a short neck stub and no shoulders, the bright warm
   photographic studio lighting, and the state treatment (tints, stone, closed eyes, bruises, sores, foam).
2. `identity.png`: IDENTITY. The NEW character's neutral face (transparent; view it over a solid colour).

## The new character

Ysolde, a moon hunter, a woman of about thirty: jet-black hair pulled back tight from the forehead and tied behind the
head, a few loose strands at the temples; an oval face with high cheekbones and a firm jaw; straight dark brows;
watchful grey-green eyes; a straight narrow nose; muted rose lips; fair skin with a cool tone; a thin crimson crescent
moon painted in the middle of her forehead, horns up; a faint short scratch scar on her own left cheekbone (the
viewer's right), which never mirrors; small plain silver hoop earrings. No hood, no headband.

## What to produce

One image: the new character drawn into the 28 slots of input 1, so the result can replace the template character in
the same game without looking out of place.

- Identity, hair, face proportions, eyes, brows, lips, skin tone, the crescent mark and the silver hoops come from
  input 2. Do not copy the template's face, curly hair or large gold earrings.
- Framing comes from input 1: same head size in its window (the face as large as the template's face), same horizontal
  centre, same oval cut-out and lower cut-off with only a short neck stub, same head angle, tilt and gaze direction.
  No shoulders, collar or clothing.
- Expression and state per slot: exactly the template's in the same slot, on the new face. The slots mean (slot:
  meaning): 01 neutral, mouth closed; 02 cursed, heavy lids, drained; 03 weak, tired eyes almost closed; 04 asleep,
  eyes closed, head tilted; 05 afraid, wide eyes, open mouth; 06 drunk, loose grin; 07 insane, manic grin with foam as
  in the template; 08 poisoned, sickly yellow-green skin over the whole face; 09 diseased, blotchy red skin with sores;
  10 paralyzed, fixed stare; 11 unconscious, eyes closed, bruised, head slumped; 12 petrified, the whole head, hair and
  earrings rough grey stone; 13 blink, both eyes closed; 14 subtle expression; 15 lips slightly parted; 16 lips drawn
  together; 17 eyes raised; 18 glance to the viewer's right; 19 glance to the viewer's left; 20 eyes lowered; 21
  talking, lips together; 22 talking, mouth open; 23 talking, teeth showing; 24 talking, lips in an O; 25-28 head
  turns as in the template.
- The crescent stays in the middle of her forehead and turns with the head; in the stone slot it is stone too.
- Style: the photographic Might and Magic VII party-portrait look of input 1. Fresh high-resolution rendering with real
  fine detail; no pixel-art enlargement, painterly strokes or blur.

## Transparency and layout

- Genuinely transparent RGBA background (alpha 0) outside each oval portrait. No checkerboard, painted backdrop, shadow
  or halo. Clean thin antialiased edges. Transparency can look brown or grey in a preview: check the alpha channel
  before rejecting a result for its background.
- EXACTLY 7 columns x 4 rows, 28 separate portraits in reading order, generous uniform transparent gutters so no two
  portraits touch. Landscape around 1536x1024. No text, labels, borders, rings or guide marks.

## Records

- Copy the exact generated file, unmodified, to `raw_A.png`. If the result has a wrong grid count, touching portraits,
  no real transparency or the template's face instead of the new one, do ONE corrective regeneration and keep the
  first as `raw_A_rejected.png`.
- Write `generation_A.json`: exact prompt(s), input paths with sha256, output path, sha256, size, mode, and a
  one-paragraph self-check against this brief.
