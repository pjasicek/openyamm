# Material paint-over for the three wraiths (rob_wraith)

Sets and views: `scripts/sets.py`, renders: `scripts/wpaint.py views`.

Use the built-in image generation tool in edit mode. The first attached images are plain renders of ONE part of a finished game model, each from ONE side. The last image shows the original
creature from five sides and enlarged: take its colours and mood, never its pose, outline, pixels or background. When you paint a second view, use your painted first view as reference: same colours, same wear.
Paint realistic material over each render and save it next to this brief as `<set>_<view>.png` (square, same size and framing as the render, the same plain slate-blue background).

Hard rules for all sets
- Keep the outline, position, scale and every fold, wrinkle, edge and opening exactly where it is in the render: the picture is projected back onto the model. Add no object, no body, no text.
  Do not close openings and do not add missing parts (a picture shows one part only; that is intended).
- Texture reference: neutral even studio light, no cast shadows, no rim light, no painted shine. Only the depth of a fold is darker, softly.
- Paint the material right up to the outline. Leave no plain grey patch of the render. Save the generated picture as it is (only scaled to size); never cut it out and paste it with a mask of your own.
- Check the result against the render; redo it once if the outline moved.
- Strong, clearly readable material: it must still show at a third of the size.
- No pure black except eye sockets, nose hole and the slit of the mouth.

DEAD SKIN of A and B: a mummy, dry, BROWN-GREY, leathery, drawn over the bone. Middle tone #75654F, lit #9A8A70, hollows #3F3327, crown of the head a little greyer (#85795F). Never green, never pink, never bare bone.
DEAD SKIN of C: PALE cold grey-white like old wax. Middle tone #BDB8B3, lit #DAD6D1, hollows #77716D. Never green, never brown, never pink.
Both: like old parchment glued to the bone: smooth and matt between the wrinkles, tiny pores, hairline cracks, dry flakes. NO short parallel strokes, no fibres, no fur, no stubble, no beard.

Sets `faceAB` (dead skin of A and B) and `faceC` (dead skin of C): a mummified head without hair
- Brow, cheekbones and bridge of the nose lighter and stretched; temples, hollows of the cheeks and round the sockets clearly darker. Fine wrinkles where the render has them.
- Sockets, nose hole, slit of the mouth: matt black, the edge of the socket dark over about 5 mm. NO eyes, no glow. Lips thin and dry.
- The back and the top of the head of A and B: the same skin, bald, closed, thin wrinkles and spots, no hair.
Set `neckB`: neck and top of the back, dead skin of A and B.
Set `chestAB`: neck (above) and bare breast (below), dead man
- The neck in the dead skin of A and B. The breast in RUST-BROWN dead skin: middle tone #96583A, lit #B87A54, hollows #54301F, blotched, drawn over ribs and breast bone, a few darker sores and cracks.
  The change from the brown-grey neck to the rust-brown breast is gradual, over about 8 cm. The ragged lower edge of the neck part and the patch under it are ONE skin: paint over that edge so that it disappears.
  Suggest breast bone and rib ends lightly on the smooth patch.
Set `chestC`: the same part of C, all of it in the dead skin of C, slightly warmer on the breast (#CBBDB2), blue-grey hollows. The ragged edge disappears in the same way.
Set `collarA`: a small turned-down collar of old brown felted wool: middle tone #66432F, lit #855B42, folds #3A251A, worn lighter edge, a line of rough stitches 8 mm from the edge.
Set `collarB`: a wide flat collar with points and a standing collar, stiff plain VIOLET-BLUE silk: middle tone #4C4A9A, lit #6A69C0, depth #2B2A5C, very fine ribs, NO pattern, no shine. Along the outer edge exactly the
  dark band of the render: a narrow black-brown cord (#1F1B22), twisted.
Set `collarC`: a broad flat collar of matt BLACK heavy cloth: middle tone #26262A, lit #3C3C42, depth #131316, coarse weave just readable, the narrow band at the edge dark grey (#4A4A4E), stitched.
Set `crown`: an old forged IRON crown with spikes and pale studs: middle tone #5A5E62, lit #8A8E90, pits and hammer marks #2C2E31, a little dull rust in the corners, edges worn lighter. Studs of dull bone or pearl (#B5B1A5).
  No gold, no gems, no glow.
Sets `wrapC`, `sleeveLC`, `sleeveRC`, `skirtC`, `hemC`: the robe of C
- Where the render is GREY: heavy coarse GREY wool, middle tone #6B6764, lit folds #8B8682, depth #403D3B. The WEAVE is visible everywhere: single thick uneven threads, crossing, about 3 mm apart on the model, slubs,
  worn-thin spots, faint horizontal bands in the skirt. Never a smooth skin, never leather.
- Where the render is BROWN (sleeves from the elbow down, the band at the hem): plain dark RED-BROWN heavy cloth, middle tone #57382A, lit #7A5340, depth #311E16, finer weave than the grey, soft stains.
- The border between grey and brown stays exactly where it is in the render, as a sewn seam: a thin dark line with stitches.
- This robe is whole: no holes, no tears, no loose threads, no fringe. The hem a little dusty.

Through openings the background of the render shows: keep it background.
