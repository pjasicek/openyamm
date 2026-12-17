# Codex brief: HD doll master for a new MM6 player character (girle), pose A

Scope: image generation only, with your built-in image generation tool. Write only into
`level_generation/ui/mm6_heather_pc_20261217/doll/girle/`. No builds, no other edits, no scripts that alter pixels.

The game's character screen draws a paperdoll: one body picture plus separate arm pictures, with armour, helmets,
boots, cloaks and weapons drawn over it at fixed places. A new character must be painted on the EXACT outline of an
existing doll so that every existing armour picture fits. Your painting is cut into those layers by a script that
lines it up with input 1 pixel for pixel.

## Inputs (attached in this order)

1. `input_pose.png` (1024x1536, transparent): POSE, OUTLINE, POSITION, LIGHTING AND STYLE TARGET. An existing
   Might and Magic VI woman's doll, standing with one knee raised, both arms hanging, hands open: a pre-rendered
   late-1990s 3D figure with smooth shading, warm light from the front-left and saturated colours.
2. `head_master.png`: THE HEAD. This character's face from her portrait set: long thick wavy honey-brown hair with
   golden-blonde streaks parted on her own right, brown eyes, full rose lips, light warm skin, small gold drop
   earrings. Draw exactly this woman's head and hair on the doll, at the doll's head size and angle.
3. `../../refs/npc0157_identity.png`: who she is in the game world (a young negotiator in a white blouse); only her
   look matters, not this picture's pose, hand or backdrop.

## What to produce

`pose_a.png`: input 1 repainted as this woman in her own outfit:

- Head: input 2's face and hair. No headband or circlet. Her long hair falls behind the shoulders and down the back
  inside the outline input 1's hair covers (it may be a little fuller, never wider than input 1's hair).
- Outfit, all inside input 1's outline, the same cut as input 1's costume (the same bare shoulders and arms,
  the same neckline height, the same fitted legs): a cream-white linen bodice with a soft gathered neckline and fine
  linen texture, a tan-brown leather corset laced at the front with leather cord over it, fitted plum-purple
  trousers, and brown leather knee boots in exactly the outline of input 1's boots. Small gold drop earrings. No
  belt pouches, cape, weapon, jewellery beyond the earrings, or anything outside the outline.
- KEEP THE OUTLINE: the figure covers exactly the pixels input 1 covers, at the same position and size on the same
  1024x1536 canvas: same head position and angle, same shoulders, the same arms, hands and fingers, same raised
  knee, same legs and feet. Paint inside the outline right up to its edge.
- Hands: the same open hands in the same place, five fingers each, bare skin.
- Lighting and finish: the pre-rendered 3D look of input 1 (light from the front, slightly from the viewer's left,
  smooth shading, natural saturation), at high resolution with fine detail in hair, linen and leather; no painterly
  strokes, no pixel art, no photo backdrop.
- Genuinely transparent RGBA background (alpha 0) outside the figure. No checkerboard, backdrop, floor, shadow or
  halo. Transparency can look brown or grey in a preview: check the alpha channel before rejecting a result.
- Exactly 1024x1536.

## Records

- Copy the exact generated file, unmodified, to `pose_a.png`. If the result has a different pose or outline, no
  real transparency, a backdrop or a different face, do ONE corrective regeneration and keep the first as
  `pose_a_rejected.png`.
- Write `generation_pose_a.json`: exact prompt(s), input paths with sha256, output path, sha256, size, mode, and a
  one-paragraph self-check against this brief.
