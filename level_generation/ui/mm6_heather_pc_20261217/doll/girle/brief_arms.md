# Codex brief: doll arms for a new MM6 player character (girle), poses B and C

Scope: image generation only, with your built-in image generation tool. Write only into
`level_generation/ui/mm6_heather_pc_20261217/doll/girle/`. No builds, no other edits, no scripts that alter pixels.

A paperdoll for the game's character screen. Its arm pictures for holding weapons are still the old doll's: they
must become this woman's own arms, in exactly the same pose and outline. A script cuts the arms out of your images
by the outline of the old arm pieces, so the arms must stay pixel-exact in place.

## Inputs (attached in this order)

1. `input_arms_b.png` (1024x1536, transparent): POSE B. The finished new body, with the old doll's arm pieces
   pasted in: the right arm (viewer's left) bent forward with a closed fist (it will hold a sword), and the other
   arm hanging with its hand as it holds a two-handed weapon.
2. `input_arms_c.png` (1024x1536, transparent): POSE C. The same body; the right fist as in pose B and the other
   hand closed for a shield.
3. `pose_a.png`: the same woman with her own arms hanging: the look of her bare arms, hands, skin tone and lighting.

## What to produce

Two images, `pose_b.png` from input 1 and `pose_c.png` from input 2:

- Repaint ONLY the old arm pieces as this woman's bare arms and hands (input 3's skin tone, shading and lighting),
  keeping each piece's outline, position, size, angle and finger arrangement exactly: the fist stays a fist of the
  same size in the same place, the fingers wrap the same way (a weapon grip passes through the fist later), the
  open or closed hand keeps its outline. No bracelets, gloves or sleeves.
- Everything else stays exactly as in the input: the body, head, hair, outfit, legs, position and size on the
  canvas. Where an arm piece meets the body, blend the skin so the join does not show.
- No weapon, no shield, nothing new outside the input's outline.
- Genuinely transparent RGBA background (alpha 0) outside the figure, as in the inputs. Transparency can look brown
  or grey in a preview: check the alpha channel before rejecting a result.
- Exactly 1024x1536 each.

## Records

- Copy each exact generated file, unmodified, to `pose_b.png` and `pose_c.png`. One corrective regeneration per image
  at most if an arm moved, the figure moved or rescaled, or the background is not transparent; keep the first as
  `pose_<x>_rejected.png`.
- Write `generation_arms.json`: exact prompts, input paths with sha256, output paths with sha256, sizes, modes, and a
  one-paragraph self-check per image against this brief.
