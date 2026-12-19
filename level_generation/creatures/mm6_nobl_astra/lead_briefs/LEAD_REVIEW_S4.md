# Lead review of stage 4 in the game (Claude, 2026-12-19): stage 4b, maps only

Accepted and installed: geometry, UVs, rig, all clips, LODs, sword, bindings. Gait gate, model validation and the swordsman regression case pass. **Do not touch meshes, UVs, weights, clips or triangle counts.** Only maps change. No Meshy. Spend stays 20.

Look first: `review/ingame/face_before_after_s4.png` (old above, new below), `bodyA_s4.png`, `before_after_s4.png`, `after_look/look_02.png`. The game's morning light is brighter and flatter than your studio; aim at the game. All numbers are Rec.709 Y in game.

1. **Face too pale and empty.** In game Y 148-154, RGB 183/141/118; target **Y 122-128**, hue 22, saturation 0.42-0.46: linear albedo times about 0.66 (check: sRGB value 0.82-0.84 of now). He reads as a mild shop dummy; he is a stern old duellist. Put form into the base colour, because the game's light does not: shadow under the brow and in the eye sockets
   (-25 %), beside the nose, under the cheekbones (-15 %), under the lower lip and moustache, darker temples; three forehead lines, crow's feet, the folds from nose to mouth, all soft, 10-15 %. Brows darker grey (about 95 sRGB), inner ends 2 mm lower, drawn together. Upper lid line nearly black-brown, iris darker (sRGB value about 0.40), pupil clear. No dirt.
2. **Hairline at the temples** shows a lighter skin step with a hard edge. Let the hair's shadow fall 6-10 mm onto the skin all along the hairline, and the hair colour run under the edge.
3. **Hair** is now calm but plastic: Y 133-139 is right, contrast too low. Locks +60 % contrast, troughs at about 0.65, ridges at 1.15, some finer strands of 2-3 mm inside the locks, lower 25 mm broken into darker tips so that the bob's hem is not one straight bar. No crossing strands, no wire.
4. **Gold is pale cream**, worst on the hilt (looks like plastic). Target in game Y about 135-145 on lit places, hue 42-45, saturation 0.62-0.70 **as seen in game** (now 0.50): deeper albedo (value times about 0.80, saturation up), brown-gold shadows in hollows and along edges, narrow bright ridge highlights. Guard and pommel: light to dark round the form, a darker line where they meet
   the grip and block. Same gold on body and sword.
5. **Cape and capelet look like leather grain** (8.4-9.4 % fine grain in game; target 4-6 %): normal-map strength of the cloth to 40 %, base colour grain to 70 %, keep the folds. Tunic (5-7 %): normal to 50 %.
6. **Tunic brightness:** A Y 74, target 84 (ramp value times 1.07 in sRGB, hue kept); B Y 78, target 86 (times 1.05); C Y 30-33, target 38-41 (times 1.10). Capelets are right.
7. **Cord:** black strands to charcoal 60 sRGB, white to 190, so it stops being the strongest contrast on him.
8. **Steel:** greaves Y 82-92, target 104: times 1.07 in sRGB, highlight down the ridge a bit stronger and the rim darker. Inlay stays.

Then: rebuild the far maps (area means within 3 %), re-export both GLBs to `export/`, prove that all geometry, skin and animation buffers are byte-identical to the installed ones, run the viewer check, replace the pictures (old ones to `review/before_4b/`), write `review/STAGE4B_REPORT.md` (one line per point), and stop. Do not install.
