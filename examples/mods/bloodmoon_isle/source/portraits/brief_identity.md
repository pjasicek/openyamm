# Codex brief: Ysolde the moon hunter, identity master (Might and Magic VII player portrait)

Scope: image generation only, with your built-in image generation tool. Write only into
`examples/mods/bloodmoon_isle/source/portraits`. No builds, no other edits, no scripts that alter pixels.

## Inputs (attached in this order)

1. `template_01_x4.png`: FRAMING AND STYLE TARGET. The resting portrait (frame 01) of an existing Might and Magic VII
   party member, enlarged four times (472x632). It defines the head size and position inside the window, the tall
   oval cut-out with only a short neck stub and no shoulders, the frontal head angle, the gaze at the viewer and the
   bright warm photographic studio lighting of the game's party portraits. It is NOT the new character's face.
2. `doll_head.png`: the head of the paperdoll the new character wears on the character screen (low resolution,
   enlarged). Her hair colour and skin tone should agree with it; her face is her own.

## The new character

Ysolde, a moon hunter of Bloodmoon Isle, a woman of about thirty: jet-black hair pulled back tight from the forehead
and tied behind the head, a few loose strands at the temples, the hairline and head width as compact as the template's;
an oval face with high cheekbones and a firm jaw; straight dark brows; watchful grey-green eyes; a straight narrow nose;
lips of a natural muted rose; fair skin with a cool tone and a light weathering of someone who lives outdoors; a thin
crimson crescent moon painted in the middle of her forehead, its horns pointing up; small plain silver hoop earrings.
A calm, alert, serious look. No hood, no headband, no necklace, no other face paint.

## What to produce

One portrait of the new character in exactly the framing of input 1: the same canvas proportion, the same head size and
position, the same oval cut-out and neck stub, the same frontal angle and gaze, neutral expression with the mouth
closed. Style: the photographic Might and Magic VII party-portrait look of input 1 (warm even studio light, natural
saturated skin, crisp hair strands). Fresh high-resolution rendering with real fine detail; no pixel-art enlargement,
painterly strokes or blur.

- Genuinely transparent RGBA background (alpha 0) outside the oval. No checkerboard, painted backdrop, shadow or halo.
  Clean thin antialiased edge. Transparency can look brown or grey in a preview: check the alpha channel before
  rejecting a result for its background.
- About 472x632, portrait orientation. No text, labels, borders or rings.

## Records

- Copy the exact generated file, unmodified, to `identity.png`. If the result has no real transparency, a backdrop,
  shoulders or the template's face, do ONE corrective regeneration and keep the first as `identity_rejected.png`.
- Write `generation_identity.json`: exact prompt(s), input paths with sha256, output path, sha256, size, mode, and a
  one-paragraph self-check against this brief.
