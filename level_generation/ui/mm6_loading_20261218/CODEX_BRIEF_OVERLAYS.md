# Brief: restore MM6's four loading-animation states at 2x

MM6's loading page animates by pasting small patches over the page: the sorceress's arm with a fireball forming in
her hand (two states), and the demon's head hit by the fireball (two states). The page itself is already restored at
2x. Now each state needs the same restoration, so that it fits seamlessly into the restored page.

All files are in `level_generation/ui/mm6_loading_20261218/inputs/`. There are four jobs; each has three inputs:

| Job | Input 1: native state (what to restore) | Input 2: native page, same crop | Input 3: restored page, same crop (style) |
|---|---|---|---|
| `womover` | `womover_native_state.png` (144 x 108) | `wom_native_base.png` | `wom_x2_base.png` (288 x 216) |
| `womover2` | `womover2_native_state.png` | `wom_native_base.png` | `wom_x2_base.png` |
| `demover` | `demover_native_state.png` (171 x 228) | `dem_native_base.png` | `dem_x2_base.png` (342 x 456) |
| `demover2` | `demover2_native_state.png` | `dem_native_base.png` | `dem_x2_base.png` |

Input 2 shows what the page looks like at that spot without the state, input 1 with it. The difference between them
is the state: in `womover` and `womover2` the sorceress's forearm is turned and her hand is closing around a small
fireball (smaller in `womover`, released and bigger in `womover2`); in `demover` the demon's head is turned and an
orange fire burst hits his left cheek; in `demover2` his face is scorched with orange-yellow fire streaks.

For each job, generate with your built-in image generation tool a faithful 2x restoration of input 1:

- Same framing as input 1, filling the whole canvas edge to edge: no padding, no border, no zoom, no crop. Use a
  4:3 landscape canvas for the `wom` jobs and a 3:4 portrait canvas for the `dem` jobs (the largest you can).
- Wherever input 1 equals input 2 (the surroundings: wall, pit, hair, body, horns away from the change), reproduce
  input 3 exactly: the same restored detail, colours and edges. It must line up with input 3 pixel for pixel when
  both are scaled to the same size.
- Where input 1 differs from input 2, restore input 1's content (pose of the arm and hand, the fireball, the turned
  head, the fire burst, the scorch streaks) in the same painted style and detail level as input 3. Keep the pose,
  expression and colours exactly as in input 1. Do not invent extra fire, smoke, sparks or features.
- No text, no logo, no watermark.

Save each unmodified return as PNG in `level_generation/ui/mm6_loading_20261218/raw/<job>.png` (do not resize or
edit). Check each against input 1 and input 3 scaled to the same size; if the framing shifted or the changed part
does not match input 1, regenerate that job once with a targeted correction (same file name). At most one corrective
regeneration per job.

Finally write `level_generation/ui/mm6_loading_20261218/raw/overlay_runs.json` with, per job: file, exact prompt,
input files, output size, and one sentence on fidelity. Do not edit any other file.
