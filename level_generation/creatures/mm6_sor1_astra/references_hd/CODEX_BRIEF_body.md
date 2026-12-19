# Codex brief: correct the costume in the five HD body views of the MM6 Sorcerer

Image generation only. Write ONLY into `level_generation/creatures/mm6_sor1_astra/references_hd/`. No other file, no build, no Meshy, no
change to `06`–`10` or `superseded/`. The images show a fictional character from a 1998 computer game.

## Attached inputs, in order
1. `superseded/01_front.png`  2. `superseded/00_three_quarter.png`  3. `superseded/02_back.png`  4. `superseded/03_left.png`
5. `superseded/04_right.png`: the five pictures to edit, one each.
6. `raw/native_views.png`: original sprite, five views (front … back). 7. `raw/native_upper_body.png`: the same, upper body enlarged.
The sprites hold a staff in his right hand: never draw it. Sprites 6 and 7 decide the costume, pictures 1–5 everything else.

## Four corrections (the same in every view)
1. **Sleeves.** Today they end in a wide open bell. In the sprite they are full, soft sleeves that hang slack below the elbow and are
   **gathered INTO the upper rim of the gold bracer**: the cloth blouses in a soft rounded bag over the bracer's rim at mid-forearm, with
   small gathers and a few diagonal folds at the elbow. No opening, no cuff edge, no view into the sleeve.
2. **Shoulder wings.** Today they are solid gold plates. In the sprite they are short upswept pointed wings of the ROBE'S PURPLE CLOTH, stiff, on
   the shoulder point, with a broad engraved gold rim (about a third of the width) along the lower front, outer and lower back edge. Purple
   shows on top, in front and behind. Same size and position as now.
3. **Chest insert.** The narrow V-shaped panel between the two gold/red front bands, from the necklace to the belt, is another cloth:
   muted **grey-blue** (about RGB 75,75,120), clearly different from the purple robe.
4. **Under the robe.** In the front slit below the belt: dark navy trousers on both legs, seen in the shadow of the slit, not a black void.
Unchanged: man, hair, beard, face, collar with red-gold lining, necklace and gem, red and gold front bands, belt of gold medallions, purple
wool of the robe, long soft folds, uneven hem, brown shoes, gold bracers, hands (open, five fingers), pose, scale, position in the
frame, camera, even soft light.

## Output
Edit `01_front` first; then give the accepted `01_front` as an extra reference to the other four, so that all five agree. `03_left`: he faces
IMAGE LEFT. `04_right`: he faces IMAGE RIGHT. `00_three_quarter` faces as the input. 1024 x 1536 each, true transparent background, unresized,
whole figure in the frame. Raw returns in `raw/`, the accepted ones as `00_three_quarter.png`, `01_front.png`, `02_back.png`, `03_left.png`,
`04_right.png` in `references_hd/`. At most ONE corrective regeneration per view, then take the better one and say what is left. Write
`generation_runs.json` (id, prompt, inputs, output, selected, reason) and `selected_views_review.png` (the five on grey).
