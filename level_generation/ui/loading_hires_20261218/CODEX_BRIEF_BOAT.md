# Brief: restore MM9's loading-screen boat at high resolution

MM9's loading page shows a small sailing ship that moves across the sea as the map loads. The original sprite is
44 x 36 pixels on a flat key colour; it needs a faithful high-resolution restoration that will be shown at about
106 x 86 pixels over the restored page.

Inputs, in `level_generation/ui/loading_hires_20261218/inputs/`:

1. `boat_native_padded.png` (48 x 36): the original sprite, padded with 2 pixels left and right; every pure magenta
   (#FF00FF) pixel is background.
2. `boat_native_padded_x8.png`: the same, nearest-neighbour x8, for reading the detail.
3. `page_strip_context_x2.png`: the MM9 page around the strip where the boat sails (the dark-blue painted sea),
   for the painting style and colours only.

Generate with your built-in image generation tool one faithful restoration of input 1:

- A 4:3 landscape canvas (the largest you can), with exactly input 1's framing: the ship and its water splash in the
  same place and at the same size relative to the canvas edges. No zoom, no crop, no border.
- The background must be one flat, uniform pure magenta #FF00FF everywhere outside the ship and its splash: no
  gradient, no shadow, no glow, no sea, no vignette.
- The ship as in input 1: a wooden ship with a curved hull and a carved prow, striped sail(s), rigging and a mast,
  and the blue-white water splash at its base. Keep its pose (facing right), proportions, colours and the splash
  shape. Restore it as a clean hand-painted miniature in the style of the page (input 3), with crisp edges against
  the magenta. Do not add crew, flags, text, extra waves or effects.

Save the unmodified return as PNG `level_generation/ui/loading_hires_20261218/raw/codex/boat.png` (do not resize or
edit). Compare it with input 2: if the framing shifted, the background is not flat magenta, or the ship's shape
differs, regenerate once with a targeted correction (same file name). Then write
`level_generation/ui/loading_hires_20261218/raw/codex/boat_run.json` with the file, exact prompt, input files, output
size and one sentence on fidelity. Do not edit any other file.
