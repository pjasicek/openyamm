# Codex brief: correct the cloak in three HD views of the MM6 Cleric

Image generation only. Write ONLY into `level_generation/creatures/mm6_cle_astra/references_hd/`. No other file, no build, no
Meshy, no change to `00`, `01` or `06`–`10`. The images show a fictional character from a 1998 computer game.

## The fault
The present views `02_back`, `03_left` and `04_right` show a separate shoulder cape whose dark-piped lower edge runs right across the
back, over a second cloak. The original sprites show ONE garment: from the stand-up collar the cloth falls over shoulders and
back in a single uninterrupted sweep down to the ankle hem. Only the FRONT has a short bib.

## Attached inputs, in order
1. `superseded/02_back.png`  2. `superseded/03_left.png`  3. `superseded/04_right.png`: the pictures to edit, one each.
4. `01_front.png`: the same man from the front (bib, piping, belt, tunic).
5. `raw/native_back.png`: original sprite, back and rear three-quarter: no line across the back, broad diagonal folds.
6. `raw/native_right.png`: original sprite, his right side and front three-quarter: how the piping runs at the arm.
Sprites 5 and 6 hold a staff: never draw it.

## Edit (one image each; keep everything else exactly as it is)
- `02_back.png`: remove the piped edge across the back and the step below it. One cloth from the collar over the shoulders to the hem,
  with a few broad, soft, uneven folds that start at the shoulder blades and fall slightly diagonally. Keep the thin dark navy
  piping only at the ankle hem and at the two side edges where the cloak opens for the arms.
- `03_left.png` (he faces IMAGE LEFT) and `04_right.png` (he faces IMAGE RIGHT): the front bib's navy piping runs round from the chest,
  arches up over the outside of the upper arm just below the shoulder point, and then turns down BEHIND the arm and continues
  as the piped front edge of the long cloak to the hem. Behind that line the cloth runs uninterrupted from the collar to the ankles.
Unchanged: man, hair, face, collar, colours (pale grey cloth, navy piping, blue tunic, navy trousers and boots, gold cuffs, tan
belt), pose, arms, hands (left a fist, right loosely closed, both empty), scale, position in the frame, camera, even light.

## Output
1024 x 1536 each, true transparent background, unresized, whole figure in the frame. Keep raw returns in `raw/`. Save the accepted ones over
`02_back.png`, `03_left.png`, `04_right.png`. Check: no piping or step across the back, correct facing side, same pose and outline,
empty hands. At most ONE corrective regeneration per view, then take the better one and say what is left. Write
`generation_runs_cloak.json` (id, prompt, inputs, output, selected, reason).
