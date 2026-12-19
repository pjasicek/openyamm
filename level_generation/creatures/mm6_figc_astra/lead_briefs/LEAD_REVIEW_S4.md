# Lead review, stages 3b and 4 → stage 4b (paint, then the same export chain)

**Stage 4 accepted as a technical base:** rig, clips, LODs, variants, bindings and gates all hold, and I have installed this version for the first
look in the game. Right in 3b: the serpent, belt, sash, horns, the closed seam between the reds and the clean greave edges. Keep them.
Geometry, weights, clips and UVs stay frozen. No further Meshy job.

## A. Paint, judged beside master 06 (`s3b/match_06.png`)

1. **The steel lost its life.** The cracks had to go, but now it looks like grey plastic: no rivets on the helmet cheeks and temples, no rolled rim round the
   eye opening, flat tone, and the scratches are big pale crosses of one size. Wanted, dull and mid-grey as before:
   - the rivets back (two per cheek, one at each temple, one on the nasal), with a dark ring and a small worn highlight;
   - the rolled rim round the face opening and the lower edge, lighter on the ridge, dark in the groove;
   - hand-worn steel: soft uneven tone in two or three sizes, a little brown-grey in the recesses, edges rubbed lighter;
   - many fine short scratches of mixed length and strength, mostly along the plate, none wider than 1 mm, no crosses.
   No cracks, pores or leather grain. The same metal on helmet, shoulders, vambraces, thigh plates, cops, greaves and sabatons.
2. **Mouth.** The corners turn down and the lower lip pouts: he sulks. The master is calm and level: corners level with the middle of the lip line (± 0.5 mm),
   thinner upper lip, muted skin-brown lips with little pink, soft edges into the stubble.
3. **Skin.** In the game it reads well (luma A 82, B 69, C 54; saturation 0.46), so keep its brightness. Only take the orange down a little: browner,
   in-game saturation about 0.40, cooler on the shaven jaw. Same tone on the hands.
4. **Trims are plain flat bands with a saw-tooth border** against the steel (`s3b/head.png`, `s3b/chest.png`). Make that border a clean line and give the band what
   the master shows: leather or cloth grain, a thin stitch line inside both edges, a slightly darker outer edge.
5. **C orange** is still a neon orange in the game (151,63,34). One step deeper and redder, as the sprite's 168,37,5; in-game luma 68-78.
6. **B:** the two reds are almost the same in the game (right 37, left 35). Left darker: 22-28. Right stays.

## B. What the game shows (Rec.709 luma, `ingame/after/01-close.png`; old model in `ingame/before/01-close.png`)

| Material | New | Old | Wanted |
|---|---:|---:|---|
| Shoulder steel A | 104 | 97 | keep the mean, more variation (spread 5 now, 15 old) |
| Helmet A | 87 | 90 | keep the mean, more variation |
| Vambrace A | 87 | 93 | 88-95 |
| Greave A / C | 66 / 52 | 86 / - | A 80-90; thigh plates, cops and sabatons with it |
| Sleeve mail A / B / C | 62 / 46 / 42 | 46-64 | keep |
| Ochre A | 96 | 82 | 85-95 |
| Red A, lower panel / chest | 47 / 33 | 28 | keep |

Your predictions were within about 10 for most rows; use the new measured pairs as ratios now. The steel spread counts as much as its mean: from 3 m the plates
must read as worn metal, not as one flat grey.

## C. Finish

- Look at your work at the size the game shows it: the head about 100 px and 250 px high, beside master 06 and the sprite, as well as close up.
- Before you build the GLB, look for `lead_briefs/LEAD_NOTE_4B.md`: notes on LOD2 and LOD3 from the game may be there. If so, do them in the same export.
- Then the full stage 4 chain again (LODs with the same region means, variants, winding, floor, gait gate, reimport, viewer) into `export/mm6_figc_astra.glb`.
  The geometry, skin, clips and UVs in it must be byte for byte those of the installed version; print that check.
- **No install, nothing written outside this folder.**

End with a section "4b" in `review/STAGE4_REPORT.md`: before/after pairs for each point of part A, the predicted table, the gates. Then stop.
