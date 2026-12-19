# Lead review, stage 4b → 4c: the two shoulder plates only

**4b accepted and installed** (sha256 3ed0a573…). Seen in the game (`review/ingame/after_4b/`): mouth, rim, rivets, skin, reds, orange, trims and greaves are right.
Measured luma: greave A 82, vambrace A 90, helmet A 86, B left 25, C orange 72, face A / B / C 82 / 69 / 54. Keep all of that untouched.

**One fault:** the shoulder plates are painted with big dark and light clouds, like smoke or marble, while helmet, vambraces and greaves read as worn steel.
In-game spread (standard deviation) on the plate: A 21, B 19, C 17; the old model 15, the greaves and helmet 13-20 including their shading.

Do only this, on the steel of both shoulder plates (colour, and normal/ORM only if the clouds are in them too):
- the same steel recipe, pattern size and contrast as the greaves, at the same scale in metres;
- no dark cloud wider than about 3 cm; darker tone only towards the trim and in the recess, rubbed lighter along the crown and the outer rim;
- fine scratches as on the greaves. Predicted in-game mean A 100-108, spread 9-13 on the patch x 1165-1215, y 400-425 of `01-close.png`.

Then the same export chain into `export/mm6_figc_astra.glb`, LOD2 and LOD3 included, with the byte-for-byte check against the installed file (only images may
differ, and in those only the shoulder steel texels and their gutter: print the changed share per map). Show shoulder, helmet and greave together in one picture,
old and new, close up and at the size of the game. **No install, nothing written outside this folder.** Section "4c" in `review/STAGE4_REPORT.md`. Then stop.
