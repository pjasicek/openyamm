# mm7_m286 (MM7 minotaur with axe): hand-off, 2026-12-28

Paused at the user's word, relayed by lead J, in the middle of STOP 0. No job is running. Nothing outside this folder was written.
**State: reading and looking done, measuring begun. No limb table, axe, bracers, rig plan or audition exists yet; `review/stop0/` is empty.**

## Read and looked at

- Read: `opus_wave/LEADJ_NOTES.md`, `lead_messages/mm7_m286.md`, brief D08, `waves/RULES.md`, `BRIEF.md`, `ASTRA_TIPS.md`, `BATCH2` to `BATCH7_NOTES.md`, `CLAUDE_TOUCHUP.md`, `HEAD_BOB.md`, `REVIEW_PANEL.md`, `motion_trace/README.md`, `LEADG_NOTES.md`, `ALL_dark_paint.md`, `ANIM_LIBRARY.md`, `DONORS.md`, `donors/lomm/ORC.yml`; `PAINT_OVER_TEXTURING.md` only to step 11.
- Looked at: every sheet in `review/lead_native/`; of `review/lead_old/` the Attack from all three views and Walking from the side.
- Not opened: the other old films, `review/ingame/`, the HD masters, `mm8_m456_opus/review/attack2/`, raw view sa3 on the grid.

## Files made

- `scripts/grid.py [sa0 ...]`: raw stand frames x8 with a pixel grid, to `work/measure/grid_sa0..sa4.png` (light, plain python3).
- `work/donors.md`: attack donors to try, with reasons (untracked, holds library names).

## Measured so far (raw sprite pixels, read by eye off the grid, about +-1 px; not yet checked by a script)

Figure in all five stand views: rows 39 (horn tip) to 255 (sole), 217 px. Skull top row 71, so sole to skull is 185 px.

| Landmark | Row | Height above sole, share of 217 |
|---|---|---|
| skull top between the horns | 71 | .85 |
| eye | 86 | .78 |
| chin, front / lower jaw, side | 103 / 105 | .70 / .69 |
| shoulder line beside the neck | 101 | .71 |
| bracer upper rim, his left arm | 140 | .53 |
| belt, front | 146 to 155 | .50 to .46 |
| bottom of the left / right fist | 172 / 179 | .38 / .35 |
| kilt hem, ragged, front | 173 to 190 | .38 to .30 |
| foremost point of the knee, side | 197 to 204 | .27 to .24 |
| rearmost point of the hock, side | 215 to 217 | .18 |
| fetlock tufts end | 246 | .04 |

- Horns: 32 px above the skull = .147 of the figure (the task says about a sixth). Widest 65 px (sa0 cols 94 to 158, rows 57 to 64); tips at cols 117 and 133, 16 px apart.
- Shoulders over the deltoids, sa0 rows 115 to 120: cols 90 to 166, 77 px = .355 of 217 = .42 of sole to skull.
- Waist from the back, row 145: about cols 110 to 143, 34 px = .157. Chest front in profile: col 145, rows 120 to 130.
- Axe in sa2: pommel (87,190) to spear tip (210,132), 136 px = .63 of the figure. It may be foreshortened; the level axe in walk frame wa2 is the better measure.
- Still to measure: neck, chest, upper arm, forearm, wrist, thigh, shank, cannon, hoof, bracer and spikes, blade, haft, stance (foot distance, knee and hock bend, trunk lean), and the three-quarter view sa1.

## Findings

- **Installed attack** (1.633 s, hit .891 s): both hooves stay planted throughout, the axe passes through the right horn in the raise, and after the blow the blade hangs low beside his left leg for about a third of the clip. Confirms the task's points (e) and (f).
- **Sprite attack** (`attack*.png`): aa axe upright out to his right; ab haft back over the right shoulder, left hand across the chest, left knee high; ac axe coming forward, left arm out ahead, left hoof still up; ad blow low in front, trunk bent, left arm flung back; ae and af recover with the axe rising.
- **Installed skeleton**, for the proxy: `B_*` names, thigh .38 m, calf .37 m, foot (cannon) about .23 m, toe (hoof): four leg joints already. Axe socket `Sword` under `B_R_Hand` at (.009, .194, .038). Finger chain 3 is parked, so three fingers show.
- `mm7_m286_claude/README.md` links to `review/` and `work/`, but those folders are gone; its native proportion numbers survive only as the table in that README (H = 365 px in x2 frames, sole to skull top).
- `opus_wave/leadh_energy.py` has fixed model rows: copy it into `scripts/` and change the rows. `opus_wave/motion_trace/fk.py` (class `G`, `world(clip)`) reads any GLB with plain numpy and can serve the retarget.
- `/home` had 84 GB free. The other four lead J projects held only `review/` when I looked, so there is no leg solver to copy yet; look in `mm8_m488_opus/scripts/` again.

## Planned, not started

Audition in numpy: sample donor and installed skeleton with `fk.py`, carry over trunk and arm motion, solve hoof, hock and knee from the hoof path, aim the axe by hand, add the left-hoof step, write one GLB per donor in `work/`, film with `opus_wave/leadj_film.sh`.

## Next step

1. Turn the grid reading into a script (alpha runs per row and landmark list), finish front, side and three-quarter, and write the limb table with target numbers into `README.md`, with a picture in `review/stop0/`.
2. Then axe and bracers in grey, the rig plan, and the audition of `work/donors.md` beside the installed clip.
3. Report STOP 0 (at most 25 lines) and end the turn. The body waits for the results of `mm8_m488`.
