# Hand-off: MM6 dwarf

**INSTALLED 25 Dec 2026 by the lead, with the user's word**, with the repaired attack arm, the lighter levels and the second clip names. Nothing is open; `ready/`, `export/` and the installed sources are the same files:

| File | sha256 |
|---|---|
| `mm6_dwa1.glb` | `477e4fb3dbb1d8247129e8f4cc29670d0056f808fde20358b6d74cee2d58fa2a` |
| `mm6_dwa1_axe_opus.glb` | `c1241e107590b6aafd014b3d1826e838bd0cc1dde8606c92548111d2085309dd` |

Way back: `work/before_install/` (runtime, source, `actors.yml`). Before the reduction: `work/before_reduce/`. 0 of 60 Meshy credits used. A change to the installed model needs the lead's word again.

## Fewer triangles (25 December, `../opus_wave/REDUCTION_BATCH4.md`): approved and installed

| Triangles | LOD0 | LOD1 | LOD2 | LOD3 | shadows |
|---|---|---|---|---|---|
| before | 11,927 | 4,887 | 2,199 | 1,300 | 1,600 / 1,250 / 850 / 500 |
| **installed** | 10,834 | 3,485 | 1,500 | 904 | 1,200 / 1,000 / 599 / 350 |
| axe, before | 940 | 460 | 256 | 132 | - |
| **axe, installed** | 940 | 276 | 128 | 64 | - |

Sheets `review/reduce/`, gate logs `work/reduce/logs/`, the candidate as reported (without the second names) `work/reduce/*.glb`. How the levels are made: README.md, "The lighter levels". The films, the tries and `work/private_game` are deleted.

## The user's review of 25 December

| Point | Before | After |
|---|---|---|
| Attack, right upper arm, spin at .533 / .567 / .600 / .633 / .667 / .700 s | 14 / 38 / 22 / 6 / 4 / 0 degrees | 7 / 13 / 11 / 11 / 14 / 8 |
| its swing in the same frames | 2 / 13 / 18 / 18 / 19 / 13 | 7 / 14 / 21 / 21 / 17 / 9 |
| worst spin in the whole clip | 38 | 14.7 (.10 s, swing 21, start of the lift) |
| spin of the right forearm at .567 s | 24 | 0 |
| wrist, axe path, direction, blow | - | the same to 1 mm and 0 degrees, blow at .633 s, hand 7.6 m/s, axe head 15.3 m/s |
| Death, upper arms, worst spin right / left | 20 / 18 | 12 / 10 |
| Death, beard on the lying body | shivered by 16 mm per frame until the end | still (under 2 mm) |

Other clips (Hit, Fidget, Standing, Walk2, Run2, Sprint, both arms): worst spin 6.3, always less than the swing where it is over 6; unchanged. Skirt, tunic, beard and tail do not jiggle over a still body.
The skirt in the gaits is never faster than the knee under it. Film strips `review/user1/`; the state before: `work/before_user1/`.

## The finishing round

| Point | State |
|---|---|
| 1 belt | tunic and skirt go in under it, no light gaps; plain straight edges (`finish_mesh.py`, `touch.py`) |
| 2 boots | sole flat, 2.6 mm wider than the boot, its welt runs in under it; one dark brown |
| 3 beard | no black facets at the tip or behind the jaw; the plug under the jaw reaches into the beard and is painted as beard |
| 4 paint | seven thread curls, the red scratches on the left hand, dark finger tips, the light patch on the sleeves and the half-moon on the axe's caps are gone |
| 5 far levels | belt, skirt, cuffs and bracers (LOD3 also the yoke) from their own rows, closed; checks readable at LOD3; axe spike solid |
| 6 Attack | nape 1 mm in the tunic after the blow (was 33): the head is up to 17 degrees lower from .50 s to 1.24 s (14 at the hit). Body, arms, axe and timing of the blow and all other clips are unchanged. The beard in the fall was not touched |
| 7 winding | ok on all meshes and the axe, table in README.md |

## Gates on the finished GLB

Triangles 10,834 / 3,485 / 1,500 / 904, shadows 1,200 / 1,000 / 599 / 350. `check_glb` no FAIL, gait and stride gates pass, winding ok, axe and hands touch nothing, also in the look corners.
Knee against foot: Attack -5.4..+1.5, Hit -3.1..+1.7, Fidget -2.6..+1.4, Walk2 +1.9..+6.0, Run2 +2.0..+9.0, Sprint +1.9..+10.4.
See-through rays of about 3 million: 720 / 8,479 / 6,689 / 15,517 (before the reduction 720 / 7,126 / 4,710 / 10,391).

## Known, still open

- Attack: the right wrist bends up to 20 degrees at the blow (it takes what the forearm no longer spins). At the start of the lift (.10 to .13 s) the upper arm spins 14 to 15 degrees per frame, and at .17, .20, .47 and .50 s
  6 to 7 degrees with less swing: slow, not a twist. The edge of the axe is 35 degrees off its way at the hit, as before.
- Attack: the front of the yoke sinks up to 22 mm into the tunic at the blow, under the beard; with the head turned to the side and up the nape can still touch the tunic. The hair at the root of the tail stretches 3.5x.
- Death: skirt and legs settle until 1.27 s while the trunk already lies (hem up to 27 mm per frame, smooth, one way). Beard and skirt up to 6 mm in the floor for six frames, belt up to 32 mm into skirt and tunic at .40 s (hidden),
  legs up to 40 mm in the skirt while he kneels down. The soles no longer dip into the ground.
- Tail 9 mm in the yoke in Run2 and Sprint.
- Stretch over 2.5x: tunic 3.1 at the right armpit in the wind-up, skirt 3.8, tunic 2.9 and legs 2.7 in Death, hair 2.8 to 3.0 in Run2 and Sprint.
- The right hand turns 46 degrees per frame at the blow (accepted at STOP A2).
- LOD3: small gaps round the head and at the armpits make most of its see-through rays.

## If something has to change

The kept state of STOP B: `work/freeze/rig_stopB.npz`, `work/freeze/mm6_dwa1_stopB.glb`, `work/clips_stopB.npz`, `work/maps_stopB/`.
- Mesh: copy `work/freeze/rig_stopB.npz` to `work/rig.npz`, change `finish_mesh.py`, run it, then `all.sh`. Paint: `touch.py`, then `all.sh`. About 14 minutes each, the far textures take most of it.
- Clips: `c_clips.sh full Attack` for one clip, then `clips_only.sh` (two to five minutes; both run on the server), then `ready.sh`. `all.sh` is needed only when mesh or paint change.
- `all.sh` ends with `finish.sh`, which puts the lighter LOD0 in and adds the names Walking and Running. After a change of the mesh it stops there and says what to run again. The whole chain has not been run since the reduction; `finish.sh` and `swapclips.py` were tested alone.
- Then `final_gates.sh`, `winding_glb.py`, `private_game.sh` (9.2 GB; delete `work/private_game` afterwards), `stop_b_game.sh <run>`, `c_tv.sh`, `ready.sh`, and the new sums into README.md.
