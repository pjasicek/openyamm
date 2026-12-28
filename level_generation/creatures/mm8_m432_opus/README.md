# mm8_m432: Dark Elf Warrior (ids 25/26/27, skins m432_a/b/c), hand-made rebuild

State: finished 2026-12-25, files final, waits for the lead's install (the user lifted the hold: "you can then install to assets_dev"). Accepted on the way: STOP B (2026-12-24), the new Attack and the closed cloth shoulders, the lighter far levels (2026-12-25). Install list: `INSTALL.md`, rows: `proposed_rows.yml` (both written by `scripts/install_list.py`). Meshy credits used: 0. Next steps and traps: `HANDOFF.md`.

## Build
- `scripts/build.sh`: every part from the start (body, head, torso, shoulders, limbs, hair, sword, rig), numpy only, about 2 minutes. Output `work/parts/`, `work/props/`, `work/rig.npz`.
- `scripts/check.sh [skip-clips]`: clips (`clips.py`), then `gates.py` (every frame), `turned.py` (head turn, see-through), `clay_glb.py` (`export/clay.glb`), the gait gate and `cut.py` (blade at the victim). Under a minute.
- Attack alone: `clips.py Attack`, `gates.py Attack`, `turned.py head`, `attack_glb.py <finished glb> <out.glb>` (replaces only that clip's keys, all else stays byte for byte; writes `work/attack2/clips.npz`, the next `work/frozen/clips.npz`), `attack_review.py <old clips.npz> <new clips.npz>` (old/new film and strips in `review/shoulders/`), `armhole.py [clips.npz] [clip ...]` (rays from the player's eye, both three-quarters and both sides that end on the empty ground of an armhole: a few at most).
- `scripts/headcmp.py [high] [m424]` (head beside the sprite and `mm8_m424`), `scripts/shoulder_pics.py`, `scripts/windup.py` (wind-up, cast, corpse), `scripts/knees.py work/clips.npz`.
- `scripts/stopa.py`, `scripts/strips.sh`: pictures in `review/stopa/`.
- Model: faces -Y, his left is +X, metres, feet at 0, 1.62 m in the bind pose, 1.51 m in the stand (bent knees), 30 fps. `scale` 143.97: the stand is as high in the game as the installed model's (217 units).

## Mesh
LOD0 12,250 triangles: body 11,810 (252 of them the two cloth shoulders) + sword 440. 61 joints, at most 4 influences.
Arm 1180, Boot 888, Bosses 56, Breast 716, Brows 68, Buckle 24, Collar 268, Couter 112, Discs 224, Eye 190, Fore 400, Girdle 624, Hair 1617, Hand 1079, Legs 784, LimbStuds 72, Moustache 132, Pauldron 680, Rings 160, Shoulder 252, Skin 1812, Sole 332, Strap 84.
| | LOD1 | LOD2 | LOD3 |
|---|---|---|---|
| body | 3,449 | 1,399 | 799 |
| sword | 114 | 75 | 46 |
| shadow (S0 1,200) | 1,000 | 600 | 350 |

LOD2 and LOD3 have no studs, bosses, trouser rings or buckle in the mesh; the brass of studs and boot buckles is painted on the surface under them (`m432_far_basecolor.png`, sizes `far_radius` in `tune.json`). Their head has its own picture too (`m432_head_far_basecolor.png`): the nape is hair-coloured, because the coarse hair bares it, and the dark inner sides of the locks are lifted.
Only 4 of the 12 trouser rings are in the game mesh (they break the outline); the others and the wound leather bands come with the bake. Materials `mail` (armhole, top of the arms), `lining` (inside of the shoulder plates) and `dark` are lining sets in `uv.py`.

## Rules learned here
- The left dome follows the arm fully (`PAUL` in `dress.py`), so it never cuts it; the bronze plate follows by .96 from .35 rad on, or its corner meets the chin.
- The row of the breastplate under an armhole must stay below the hole's lower edge (`torso.py`), or the plate folds over itself and shows its back.
- `under_ear` in `hair.py` keeps the hair inside the ears; it may only touch hair up to 16 mm off, or it tears holes above the ear.
- Knees of the keyed clips are set to 0 degrees off the foot; `knees.py work/clips.npz` measures it.

## Clips
Donor keys are resolved by `work/donors.txt` and `work/donors_fbx.txt` (not in git).

| Clip | Seconds | Body from | Notes |
|---|---|---|---|
| Standing | 3.0 | gi4 | the sprite's guard; both hands and sword solved on it |
| Walking | 0.967 | gw0 | stride 1.62 |
| Running | 0.667 | gr0 | stride 2.50 |
| Sprint | 0.533 | gr0 | stride 2.72 |
| Attack | 1.6 | whole body and hand path of gs2; own wind-up, blade keys, head and return | step, cut from the right shoulder down across to his left, blow at 0.57 s; hand 5.8 head heights per second, point 20.7 m/s at the hit |
| Hit | 0.667 | hand-keyed on the stand | after the sprite: head thrown back, left foot lifted |
| Fidget | 2.6 | hand-keyed on the stand | after the sprite: straightens up, blade sinks to his right, looks both ways |
| Cast | 1.6 | hand-keyed on the stand | proposal: left hand leaves the grip and pushes, release 0.57 s |
| Death | 2.0 | gd1, end pose laid out in `corpse.py` | sinks on a knee, rolls onto his right side; sword drops from 0.43 s and lies flat |
| Dead | 1.0 | last frame of Death | |

`Walk2` and `Jog` in the finished GLB are second names of Walking and Running (`claude_shared/add_clip_alias.py`, last step of `lods.py`): the old model had them and a published mod may bind them.

The two-handed clips of MM9 and Legends were auditioned first: 0.35 to 0.40 s long with legs that never move, and the MM9 soldier is one-handed.

## Paint
`work/frozen/` holds what was frozen (`sums.txt`): never run `freeze.sh` or `uv.py` again. The shoulders came last, with new corners, see the next paragraph. Three small additions on corners that existed already were made after the freeze, each once: `stop_b_fixes.py` (after the lead's review of STOP B: a dark lid on the open top of each sole, 22 triangles in the slots of boot faces nobody sees; backs for 50 hair faces that were seen from inside through the slits between the locks, LOD0 only, list in `hair_backs.txt`), `collar_lid.py` (a dark lid inside the collar, 16 triangles: looking down past the neck one saw through him) and `buckle_backs.py` (undersides of the boot buckles, 12 triangles).
Order: `bakes.sh`, `codex_all.sh <sets of sets.py>` (brief `references_repaint/CODEX_BRIEF.md`), `paint.sh` (project, merge, compose with `tune.json`, export, tiers), `props_glb.py` (sword), `reduce/build.sh [levels to collapse again]`, `candidate.sh` (cooks into `work/cand/cooked` for `--extra-mount`, binding by `bind.py`), `final_gates.sh`, `stop_b_game.sh <run>`, `stop_b.sh`. `final.sh <run>` does all from `paint.sh` on. `look.sh <run> game`: quick look beside the sprites; `luma.py <run>`: tones beside the sprite.
- All colours are in `tune.json`. The game shows a tone about 1.5 times as bright as the sprite; the black gear needs targets of 15 to 45 (of 255) to read as black with form. Base colours nearly neutral, the violet-blue only in the lights (`cool`): a blue base reads as navy rubber in daylight.
- Casting sparkles: the particles drift up to half a hand away from the socket at random, so the socket (`spell` in `tune.json`, set by `spell_socket.py`) sits before the finger roots and the row has `glow_scale: 0.7`. Judge it with several actors (`SEED=1`, `SEED=2` of `ingame.py --eye`): each has its own random row.
- `lod_close.py <run>`: head and boots of every level close up; the switch pictures are too small to judge a face.
- `bake_join.py` must remove `<set>_normal_raw.png`: with an old copy the normals of an earlier UV layout come back.
- `uv.py`: the arm bands share corners with the dark gaps, so the arms stay out of the low-density lining group.
Tier regions: arm cloth, right half and back of the disc, left half of the disc. Native tones (median, sRGB): cloth 54,146,55 / 74,118,177 / 197,81,120; disc 68,91,74 / 85,84,85 / 97,96,97; its left half 96,169,181 / 148,124,169 / 183,132,190.

## For the lead: regression case
`mm8_dark_elf_warrior_actor_models_keep_native_roles` in `game/outdoor/HeadlessOutdoorDiagnostics.cpp`, read 2026-12-25. What no longer matches:

| Checked | Old | New |
|---|---|---|
| sword socket, looked up twice | `Socket_Sword` | `Sword` |
| casting socket | `Socket_Spell` | `Spell` |
| body node | `M432` | `Warrior` |
| sword file | `mm8_m432_sword.glb` | `mm8_m432_sword_opus.glb` |
| Standing | 2.0 | 3.0 |
| Walking | 41/30 | 29/30 |
| Running | 0.6 | 20/30 |
| Attack | 55/30 | 48/30 |
| Cast | 50/30 | 48/30 |
| Hit | 0.6 | 20/30 |
| Death | 2.4 | 2.0 |
| Fidget | 2.0 | 2.6 |

Unchanged: body file, three tiers with variants 1 to 3, three far meshes, one held item each, Dead 1.0. The case checks neither height nor stride nor blow time. Height in the game with scale 143.97: 216.6 units, LOD3 216.2; native 167 x 1.299988 = 217.1; the old model 218.6 / 218.1.
Rows: strides 1.62 / 2.50 / 2.72 model units, Attack impact 0.57 s (native contact 0.50 s, ratio 1.13), Cast impact 0.57 s, look nodes B_Neck, B_Head at 45 / 25 degrees, upper body root B_Spine. `scripts/bind.py` writes all three.

## Cloth shoulders (2026-12-25)
The arms began loose under the plates, so with the arm forward one looked through the armhole at the flat dark ground in the breastplate. `shoulder_caps.py` builds a closed shoulder per side (parts `Shoulder.L`, `Shoulder.R`): it starts on the rim of the armhole, goes round the joint, and its weight passes evenly from breastplate to collar bone. Triangles for both together: 252 in LOD0; the light levels have their own, laid by hand: 84 / 56 / 42. Texture: dark leather that was already in each level's map, nothing painted. `shoulder_glb.py <base> <out>` puts them at the end of the finished model's body; every old corner, triangle, texture and clip stays as it was.
Rays into the armholes (`armhole.py`, 5 mm apart, worst frame of any of the five views): Attack 709 before, 13 now; the other clips at most 609 before, 18 now. State before: `work/before_shoulders.glb`, `work/before_shoulders/`, `work/clips_before_shoulders.npz`. Both scripts ran once on that state; `shoulder_caps.py` refuses a body that has the shoulders.

## Lighter levels (2026-12-25), the default way
`lods.py` and `props_glb.py` build them: a plain run gives the files in `export/` again (compared: the same bytes from the present lists in `work/lod/` and `work/lod0.glb`). After `paint.sh` only the shoulder normals may differ in the fifth decimal.
- `scripts/reduce/build.sh LOD1 LOD2 LOD3` collapses the levels anew, finds new reversed twins (`sky.py`, every frame of every clip; 100 / 105 / 90 at most) and writes `export/mm8_m432.glb`; without a level name it only writes the file again. A level that is collapsed again always needs new twins, so use it and not `lods.py LOD2` alone.
- `scripts/reduce/gates.sh` checks `export/` against the levels before (`work/before_reduce/`), `f.sh` films a level in the game (`GAME=<binary>` takes another game binary, `VIEWS=holes` the frames with the largest gaps), `partdiff.py` names the parts that show where LOD0 shows another one.
- Shoulders are laid by hand on LOD0's corners (42 / 28 / 21 triangles each), the sword's far levels too (`sword_far.py`). Vertices go back onto LOD0's surface (`reduce/fit.py`), so limbs do not get thinner.
- LOD1 keeps the scalp under the hair and the trouser ends inside the boots. Without them the sky showed at the temple and the ground through the bent knee in Running and Sprint. `sky.py` lists the frames with the largest gaps; film those, the usual views did not show the knee.
- Rays to the sky, before and now: LOD1 53,388 and 27,669; LOD2 2,854 and 1,005; LOD3 100 and 135.
- The heavy way (body 4,840 / 2,116 / 1,260, sword 200 / 150 / 119) is kept in `work/before_reduce/` with its scripts and lists, not in git.

## White eyes (user, 2026-12-26)

The native sprite has blank white eyes, no iris or pupil. `scripts/white_eyes.py <built glb> <out.glb>` repaints only the eyeball texels (LOD0/1 sheet and both far sheets); installed 2026-12-26 for all three ranks. `final.sh` still paints the old pale irises: after any rebuild run `white_eyes.py` on the export before installing. `export/mm8_m432.glb` is the white-eyed model (the sha256 in `INSTALL.md` is the one before it, kept as `work/white_eyes/mm8_m432.before.glb`). Pictures: `review/ingame/white_eyes/`.
