# Codex brief: new head on the girle doll master (head and hair only)

Scope: image generation only, with your built-in image generation tool. Write only into
`level_generation/ui/mm6_heather_pc_20261217/doll/girle/`. No builds, no other edits, no scripts that alter pixels.

## Inputs (attached in this order)

1. `pose_a_body.png` (1024x1536, transparent): the ACCEPTED doll painting of this woman. Everything below the chin
   (neck, shoulders, outfit, arms, hands, legs, boots), the position, size, pose, lighting and outline are final.
2. `head_master.png`: HER FACE from her portrait set: draw this face and hair.
3. `../../refs/npc0157_hd.png`: the original portrait she comes from (look only; not its pose, hand or backdrop).

## What to produce

`pose_a_head.png`: input 1 with ONLY the head and hair repainted as the woman of inputs 2 and 3:

- Her longish face with strong straight brows, deep-set warm brown eyes with slightly heavy lids, strong straight
  nose, full deep-red lips, golden-tanned skin, small gold drop earrings, calm serious expression; her tousled,
  voluminous wavy hair with flyaway strands, darker brown at the roots and golden caramel toward the ends.
- Same head position, size, angle and tilt as input 1's head; the face at the same size. The hair stays inside the
  area input 1's hair covers (it may fill that area more fully, never wider or longer than it), falling behind the
  shoulders as in input 1.
- Everything else pixel-identical to input 1: same canvas, same figure, outfit, arms, legs, lighting. Do not move,
  rescale, crop or repaint the body.
- The doll's pre-rendered 3D look and lighting of input 1 (light from the front-left), finely detailed.
- Genuinely transparent RGBA background (alpha 0) outside the figure, as in input 1. Transparency can look brown or
  grey in a preview: check the alpha channel before rejecting a result. Exactly 1024x1536.

## Records

- Copy the exact generated file, unmodified, to `pose_a_head.png`. One corrective regeneration at most if the
  figure moved or rescaled, the body changed or the background is not transparent; keep the first as
  `pose_a_head_rejected.png`.
- Write `generation_head.json`: exact prompt(s), input paths with sha256, output path, sha256, size, mode, and a
  one-paragraph self-check against this brief.
