# Material paint-over for the MM7 wight (mm7_m430)

Sets and views: `claude/sets.py`, renders: `claude/paint.py views`.

Use the built-in image generation tool in edit mode. The first attached image is ONE plain render of ONE part of a finished game model from ONE side. The second is the original
creature, enlarged: take its colours and mood, never its pose, outline, pixels or background. If a third is attached, it is the already painted front of the same part: match its colour, weave size and wear.
Paint realistic material over the render and save it next to this brief as `<set>_<view>.png` (square, same size and framing as the render, the same plain slate-blue background).

Hard rules for all sets
- Keep the outline, position, scale and every fold, strand, finger, tear and thread exactly where it is in the render: the picture is projected back onto the model. Add no object, no body, no text.
  Do not close openings and do not add missing parts (a picture shows one part only; that is intended).
- Texture reference: neutral even studio light, no cast shadows, no rim light. Only the depth of a fold is darker, softly.
- Paint the material right up to the outline, also in the folds. Leave no plain grey patch of the render. Save the generated picture as it is (only scaled to size); never cut it out and paste it with a mask of your own.
- Check the result against the render; redo it once if the outline moved.
- Strong, clearly readable material: it must still show at a third of the size. A dead man's robe, worn for a century in a wet grave: old, damp, stained. No fresh cloth, no fantasy glow.
- No pure black anywhere except the eye sockets, the nose hole and the slit of the mouth. No white.

OLD WOOL (robe): coarse, heavy, grey-BROWN homespun. Middle tone #665A4D, lit folds #85786B, depth of the folds #3D352C. The WEAVE is visible everywhere: single thick uneven threads, about 3 mm apart on the
  model, crossing, with slubs, pulled threads and small worn-thin spots. Large soft stains with a slightly darker EDGE, like dried water marks. Never a smooth skin, never leather, never velvet, never a photo-regular pattern.
LINING (inside of sleeves and hem): the same wool, matt, a little darker and greyer (#4A4137), no gloss, never black; painted at least 8 cm deep from the edge.
FRAYED EDGE (every edge of cloth): the last centimetre lighter and worn (#8E8172), single loose threads that follow the threads of the render.
DEAD SKIN: dry, grey-GREEN, drawn over the bone. Middle tone #929586, lit #ABAF9E, hollows #55564D, a few dull brown-violet blotches (#6E625C) and fine wrinkles. Never white, never pink, never bare bone.

Set `face`: a mummified head without its hair: skin over bone, deep empty sockets, a small nose hole, a narrow slit for a mouth
- Dead skin. Brow, cheekbones and nose bridge lighter and stretched; temples, the hollow of the cheek between its two folds and the skin under the cheekbone darker. Fine wrinkles across brow and round the sockets.
- SURFACE OF THE FACE SKIN: like old parchment glued to the bone: smooth and matt between the wrinkles, with tiny pores, hairline CRACKS and dry flakes. NO short parallel strokes, no fibres, no fur, no stubble, no beard, no down: an earlier try looked like an animal's short coat and was sent back. Look at the finished picture at full size: any place that could be fur is painted again.
- Sockets, nose hole and slit: matt black, the edge of the socket brown-black over about 5 mm, NO eyes, no glow. Lips: only thin dry skin, no colour.
Set `neck`: the thin neck and the top of the chest
- Dead skin, one step PALER and greyer than the face (middle tone #9A9D90), sinews and collar bones lighter, hollows between them brown-grey. Towards the lower edge, under the cloth, slowly darker.
Set `hair`: long thin hair, from behind and from the sides
- Fine straight single strands, SILVER-GREY (middle tone #9C9A99, lit #C9C7C7, gaps #4A4846), dull and greasy, running along the strips of the render. Never a sheet, never white, never brown, never rope.
Set `wrap`: the upper part of the robe from shoulders to belt, with the open V at the neck
- Old wool. Folds that run from the shoulders to the belt lighter on the crest. Damp dark stain below the V and under both arms, each with an edge. The edge of the V frayed.
Sets `sleeveL`, `sleeveR`: one wide hanging sleeve with its torn end
- Old wool, the same tone as `wrap`. Elbow worn thin and lighter. Towards the torn end darker and damp (#574E42), the last centimetre frayed.
Set `skirt`: the robe from the belt to below the knee (the lowest part is painted in set `hem`)
- Old wool; long folds, crest lighter, depth darker. From knee height down slowly darker and damp.
Set `hem`: the lowest 45 cm of the robe, close
- Old wool, damp and DARK (middle tone #574E42, lit #75695B), dried mud in the last 10 cm with an uneven upper edge (#4A3F31), holes and tears only where the render has them, loose threads at the edge.
Set `rope`: a rope belt with a knot and two hanging ends
- Old hemp cord, lighter than the robe (middle tone #967C70, lit #A9947F, gaps #4A3C30), two twisted strands, single fibres standing off, ends undone into threads.
Sets `handL`, `handR`: one thin hand, very large in the picture
- Dead skin, a little greyer than the face, knuckles and sinews lighter, brown-black in the folds of the joints and round the nails; nails dull horn yellow-grey (#7D7660), cracked.

Through holes and between fingers the background of the render shows: keep it background.
