# Brief: restore MM6's loading page at 2x

Input 1 is Might and Magic VI's own loading screen, `native/6load1.png`, 640 x 480 pixels: a sorceress (green hood,
blue leotard, green boots) on the left draws a green slime cord out of an oval pit towards a red horned demon on the
right; sepia stone wall, gargoyle and barred window top left, minotaurs and horses ghosted top right, lion statues and
columns bottom left, a hooded seated figure with candles bottom right, thin gold frame around the whole image.

Make a faithful high-definition restoration of exactly this image, as if the original artwork had been rendered at
twice the resolution. It is the same picture, not a new painting.

- Composition: every element at the same position, the same size and the same outline as in input 1. Nothing moves,
  nothing is added, nothing is removed, nothing is cropped. Keep the full gold frame on all four edges.
- Keep the painted late-90s pre-rendered look and the original colours (warm sepia wall, orange-ochre pit, red demon,
  green slime, blue and green costume). Do not modernise, do not change the lighting, do not add saturation.
- Recover clean edges and plausible fine detail (stone texture, faces, hands, horns, teeth, slime drips, candle
  flames) where the original shows it only as blurry or dithered pixels.
- The sorceress's face, arm, hand and the demon's face, horns and teeth must keep their exact expressions and pose.
- No text, no logo, no watermark, no progress bar.

Generate the image with your built-in image generation tool in a 4:3 landscape size (largest you can, at least
1280 x 960). Make two independent candidates. Save the unmodified returns as
`level_generation/ui/mm6_loading_20261218/raw/page_a.png` and `.../raw/page_b.png` (convert to PNG if needed, do not
resize or edit them).

Then compare each candidate with input 1 scaled to the same size: same positions of the sorceress's hand, the demon's
eyes, the pit's oval rim, the frame. If one candidate moved or changed something visibly, regenerate it once with a
targeted correction (keep the file name). Do not make more than one corrective regeneration per candidate.

Finally write `level_generation/ui/mm6_loading_20261218/raw/page_runs.json` with, per candidate: file, the exact prompt
used, output size, and one sentence on how faithful it is. Do not edit any other file.
