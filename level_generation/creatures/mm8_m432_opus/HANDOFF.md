# Hand-off, mm8_m432 (2026-12-25: files final, the lead installs)

Finished and accepted: STOP B, the new Attack ("Attack too weak"), the closed cloth shoulders, the lighter far levels. The hold is lifted (user: "you can then install to assets_dev"). Read `README.md`, then the lead's messages in `../opus_wave/lead_messages/mm8_m432.md`.

## Next
1. The lead installs by `INSTALL.md`: body, sword, three rows, and changes the regression case (table in `README.md`). `bind.py` was run on a copy of the live `actors.yml` on 2026-12-25: only the three dark elf warrior rows change, the gait gate passes with them.
2. If an export changes again: run `scripts/install_list.py` before the install; it reads the old rows, so it stops once the new ones are in.
3. Corrections of colour: `tune.json`, then `final.sh <run>`; look at every picture in `review/stopb/`. That builds the light levels.
4. The user has not judged him in the game yet.

## Known faults
- LOD2 close up: a little floor shows inside a boot top. Not visible at the switch size (200 px).
- Casting sparkles start before the open palm; the effect throws them out at random, so some always lie below the hand.
- Corpse: the head rests over his arm, about 10 cm above the floor.
- Sprint: calf turns up to 51 degrees in one frame. Running: thigh 36. Both accepted at STOP A.
- Neck stretch 2.55 in the Attack with the head turned to the limit (2.29 to 2.63 in the other clips).
- Attack: for about 0.2 s after the blow the head goes with the body and he looks past the victim to his left; this also keeps the collar out of the hair when the game turns the head. Chest, upper arm and blade reach their highest turning speed on the same frame (0.53 s), the hips two frames earlier. In the wind-up the left elbow lies up to 13 cm further in than its shoulder (22 before) from 0.33 to 0.43 s, because both hands hold the grip at his right.
- LOD3 close up: the sleeve cuts a little into the cloth shoulder. Not visible at the switch size.
- Seen from straight ahead the raised hand of the Cast stands before the chin; from the player's eye the face is free.
- Detailed breastplate: a small pinch at the side seam under each armhole; look at it in the normal bake.
- Girdle: the dark dashes between the hoops are cast shadows of the hoop steps, not holes (close-up without ambient shading, and `see_through.py`).

## Traps
- `clips.py`, Attack: `CLAV` limits what the collar bones do beyond the stand (14 degrees); more pulls the plates and arms off the armholes. An earlier chest (`EARLY`, `B_Spine1` above 0.005) gives an arm-spin warning; a right twist (`TWIST[1]`) above 0.75 or `EARLY` `B_Spine` above 0.10 opens the waist at the back at frame 13.
- `clips.py`, Attack: the numbers `UP`, `PLATE`, `BOW`, `TWIST`, `EARLY`, `SHIFT`, `LOWL`, `HANDS`, `BLADE`, `NOD` were chosen together by a search. A small change of `UP[1]` (0.24 to 0.32) already pushes the left elbow into the breastplate at frame 24 to 26: run `gates.py Attack` and `turned.py head` after every change. The Attack before the shoulders: `work/before_shoulders.glb`. The first one: `work/before_attack2.glb`, `work/clips_before_attack2.npz`, `work/frozen_clips_before_attack2.npz`.
- `export/clay.glb` (view of STOP A) still holds the old Attack.
- A file `work/PAUSE` stops every script here that starts a heavy job (`ONSERVER=1` lets renders on the server through). `RESUME=1 stop_b_game.sh <run>` films only what is missing; the film frames of the runs were deleted, the sheets are in `review/stopb/`.
- The hair backs lie exactly on their front faces. A renderer that makes back faces transparent lets rays through both and shows holes beside the neck that the game does not have; `tview.py` draws such pairs two-sided.
- `corpse.py` settles plate, neck and arms in three turns; a changed pose or a changed right plate may leave the search range. Read its printed line of lowest points per part.
- The collar's rim (`torso.py`) and the cut of the hidden neck skin (`rig.py`) belong together: a lower rim opens a slit at the neck. The cut must stay below the chin (z 1.388).
- Put comments only at line ends: these files have long lines, and a comment set in the middle swallows the rest.
- `work/` and `review/` are not in git.
