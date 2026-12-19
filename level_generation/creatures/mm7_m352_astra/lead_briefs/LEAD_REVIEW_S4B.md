# Lead review of stage 4b (Claude, 2026-12-19)

Candidate 2 ran in the game from a private copy. **Accepted and frozen:** tunics, wool, trousers, shoes, belt, brass, hair
ramps of all looks, skin tone and level (cheek 132-143, forearm 134-135 measured), beard hues, LOD1, ankles at every
level, closed chest and skirt at LOD3, gait gate passed by the lead. Geometry of LOD0, rig, clips, UVs stay frozen.
No Meshy job, no install, nothing outside this project.

One paint round on the **head set**, plus one LOD2 point. Look first at these, at full size:
`review/ingame/heads_old_new.png` (left the old model, right yours, same camera), `review/ingame/look_three.png`
(candidate 1, candidate 2, old model), `review/inputs/beards_zoom.png`.

## 1. He scowls at game distance (the reason this goes back)

In your 1000 px views he is calm. In the game a head is 60-80 px high, and there the brows, the socket shadow and the lash
line melt into one dark slanting bar: all nine look angry. The old model's head looks calm in the same shot. Fix it in paint:
- Brows 30-35 % less high (trim from below, so the gap between brow and upper lid grows), inner ends soft and not lower
  than the arch's middle; no dark inner corner. Paint skin where brow hair is removed, with the raw skin's detail.
- Brow luma nearer to the hair but never black: at `aa` about 1.5 times the hair's luma; brown looks like their beard.
- Socket shadow between brow and eye, and beside the nose root, 35-45 % lighter; upper lid a clear light band.
- Judge it at the game's size: render all nine heads at 70 px height, 0 and 33 degrees, sun from above and front, enlarge
  6x with nearest and put them beside master 06/07 reduced to the same height. He must look calm and friendly there.

## 2. Grey rim and unpainted patches (region mask)

- A pale blue-grey rim runs round the beard's edges, the mouth opening and the hairline (all dark looks; clearest in
  `ac`, `ba`, `ca`, `bb` hairline). Blending goes through neutral grey. Blend dyed hair directly over the finished skin
  colour with the mask as alpha; there must be no texel greyer or lighter than both skin and hair.
- The tuft under the lower lip, and the moustache's edge along the lip and under the nose, stay dark grey in every look:
  they are not in the beard mask. Include them fully.
- Brows of `bb` are still olive with dark lower edges and those of `cc` blue-grey: `bb` dark blond (hue 32-40 degrees),
  `cc` neutral to slightly warm grey, whole brow in the mask.
- `bb` beard still reads green-yellow beside the hair in the game: hue 38-44 degrees, a little less saturated.

## 3. LOD2

`lods.png`: hard diagonal shade edges at both armpits on the chest (LOD2). Same cure as you used at LOD3. The chest must shade
softly. Rebuild the head maps of LOD1-LOD3 from the new head set, colour means within 3 % again.

## Deliver

New `export/mm7_m352_astra.glb`; refreshed `nine_heads`, `raw_vs_graded`, `close_paint`, `lods`, `nine_front`, the viewer; a new
`review/heads_game_size.png` (point 1); `review/STAGE4C_REPORT.md` with what changed and the checks that show everything frozen
is identical. Then stop.
