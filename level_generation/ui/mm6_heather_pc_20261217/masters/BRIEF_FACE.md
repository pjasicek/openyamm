# Codex brief: HD face master for a new MM6 player character (girle), from NPC portrait 157

Scope: image generation only, with your built-in image generation tool. Write only into
`level_generation/ui/mm6_heather_pc_20261217/masters/`. No builds, no other edits, no scripts that alter pixels.

## Inputs (attached in this order)

1. `../refs/npc0157_hd.png`: IDENTITY. A sharp HD restoration of a Might and Magic VI townsfolk portrait: a young
   woman in her early twenties. Long, thick, tousled wavy hair with flyaway frizz, darker brown at the roots and
   crown turning golden caramel and honey toward the ends, swept back from the forehead, parted slightly on her own
   right (viewer's left) and falling in a full mass down both sides, more of it on the viewer's right. A longish
   oval face with a strong straight nose bridge, strong straight dark-brown brows, deep-set warm brown eyes under
   slightly heavy lids, faint shadows under the eyes, a defined jaw and chin, full lips in a deep natural red with a
   slight pout, light skin with a warm golden tan and a few faint freckles. A calm, serious, direct look. Her hand on
   her chin, the white blouse and the cloudy backdrop are NOT wanted.
2. `mm6_templates_01.png`: FRAMING AND STYLE TARGET. Three transparent party portraits of women from Might and
   Magic VI (not the new character). They show how a party portrait is framed and rendered in this game: a single
   head looking straight at the viewer, the face filling a tall oval cut-out, only a short neck stub, photographic
   realism with warm even studio light from the front, natural saturated skin, crisp detail, cut out cleanly on
   transparency along a tall oval. Do NOT copy their faces, hair styles, headbands or exact jewellery.

## What to produce

`master_face.png`: the woman from input 1 as the neutral frame of a Might and Magic VI party portrait set, in the
framing, lighting and finish of input 2.

- Same person as input 1, as faithfully as possible: her longish face, strong brows, deep-set eyes with slightly
  heavy lids, nose, full deep-red lips, golden-tanned skin and her tousled, voluminous, frizzy wavy hair with dark
  roots and golden ends (not glossy, not neatly crimped, not lighter or blonder than input 1). Do not make her
  younger, softer or prettier than input 1, and do not idealise her into someone else.
- Pose: head upright, frontal, looking straight at the viewer, neutral relaxed expression with the mouth closed
  (the calm, serious look of input 1, not a smile). Hair falls down both sides of the face to the oval's lower
  edge, kept within a width no more than the templates' heads with their hair, so the head fits the same oval.
- Small simple gold drop earrings (visible below the ear lobes); no headband, circlet, necklace, collar or
  clothing. Only a short neck stub at the bottom, as in input 2.
- Style: the MM6 photographic party-portrait look of input 2 (bright warm even front light, natural skin texture,
  crisp hair strands); not the soft airbrushed painting of input 1, no painterly strokes, no pixel art.
- Genuinely transparent RGBA background (alpha 0) around the head, the head cut out along a tall oval as in
  input 2 (hair that reaches the oval's edge is cut by it). No checkerboard, backdrop, shadow or halo.
  Transparency can look brown or grey in a preview: check the alpha channel before rejecting a result.
- Portrait orientation, about 1024x1536, the oval centred and filling most of the height.

## Records

- Copy the exact generated file, unmodified, to `master_face.png`. One corrective regeneration at most if it has no
  real transparency, shoulders, clothing, a backdrop, a hand, or is clearly not the same woman; keep the first as
  `master_face_rejected.png`.
- Write `generation_face.json`: exact prompt, input paths with sha256, output path, sha256, size, mode, and a
  one-paragraph self-check against this brief.
