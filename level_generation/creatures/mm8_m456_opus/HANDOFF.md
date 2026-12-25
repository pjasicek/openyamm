# Hand-off: mm8_m456 dragon hunter

## The steel once more (2026-12-25), accepted by the lead

The user found the first installed steel reads as camouflage. Paint only; task: `../opus_wave/lead_messages/mm8_m456.md`, last section. The lead chose version 2 (sheen as strong as in the sprite), gave four corrections, accepted the result, copied it into `export/` and into the game's folders himself (25 Dec, 11:54; `INSTALL.md`). The user has not seen it yet.

- **Pictures:** `review/steel4/steel_viewer.png`, `steel_game.png`, `steel_game_levels.png`, `steel_close.png`; the choice of three `choice.png` (made with earlier settings).
- **How it is painted, settings:** `README.md`, "The steel".
- **Only images differ from the file before:** every mesh, clip, node and skin is the same; outside the steel the base colour has not one other texel; `check_glb.py` no FAIL (`work/steel4/gates.log`). Sword and rows in `actors.yml` unchanged.
- **A plain build gives this file:** `compose.py` to LOD0 with the settings in `scripts/` was run into a scratch folder and is byte for byte the accepted one. The levels were not built again; their inputs (LOD0, far maps, triangle lists, defaults of `lods.py`) are the same.
- **Careful, `work/maps` and `work/lod0.glb` still hold the old steel** until the next `scripts/paint.sh compose`. `rebuild.sh` used to take them as they were; it now composes first. Never run `lods.py` alone before that.
- **Weak spots:** in the game's light the sheen is fainter than in the viewer, most on the legs from behind; hardly any on the shins, where the sprite has a clear band; back plate calm.
- **Clean-up after the user's yes:** `work/steel4` (510 MB; the way back until then: `export_before_steel4.glb` is the old body, `today/` its maps and scripts).

## State (2026-12-25): finished

Looks, clips and the lighter levels are accepted; the user released the install on 25 Dec ("may be installed after the reduction"), and
**the lead does it** (`INSTALL.md`, `proposed_rows.yml`). `export/` holds the final files:

- `mm8_m456_opus.glb` sha256 `9cbb8dd9f2f2b707bc9a3de413cb4f6869054eb8b18a0d7c28bb91690b2a2469` (new steel; before it `916ed032efc2abcee0060747b5e7c3ff35471f1fa9469c0b4405fae3f9441186`)
- `mm8_m456_sword_opus.glb` sha256 `41238b7b4b8ca620d8761133cac90bc10f96f72fdeb5c191b4c33e0190d6e893`
- The files before the reduction are in `work/before_reduce/`. Pictures old and new: `review/reduce/`.

## Fewer triangles

| | LOD0 | LOD1 | LOD2 | LOD3 |
|---|---|---|---|---|
| body | 10,073 (kept) | 5,399 -> 3,699 | 2,400 -> 1,380 | 1,300 -> 799 |
| shadow | 1,600 -> 1,200 | 1,600 -> 1,000 | 849 -> 600 | 500 -> 349 |
| sword | 624 (kept) | 330 -> 180 | 180 -> 84 | 130 -> 62 |

- **How they are built:** `README.md`, "Lighter levels"; the settings are the defaults of `lods.py` and `props_glb.py`.
- **One step lower broke:** LOD1 3,400 (armhole trim, helmet band), LOD3 700 (waist, belt). LOD0 had 5 % to give.
- **Lesson:** at LOD2 and LOD3 the open rims must not be moved by the fit, or sole and boot and leg and boot top gape. Only the look for
  holes over every frame (`scripts/reduce/see_all.sh`) showed it, no picture did.
- **Old clip name:** `Jog` plays `Running`, for published mods; `lods.py` adds it last, `verify_glb.py` knows it.
- **Checked without a full run:** a plain `lods.py` gives the approved shape byte for byte from the stored lists, and starts the collapses
  with the approved inputs. The texture step was not run again with the new defaults.

**2026-12-25: the attack clip was rebuilt after the user's rejection and is accepted.** Only the clip Attack changed; shape,
stance, rig, the other clips, UVs, paint, hands and sword are the accepted ones (`same_shape.py work/atk/before.glb export/mm8_m456_opus.glb`).
Task and reviews: `../opus_wave/lead_messages/mm8_m456.md`. For the install:
`INSTALL.md`, `proposed_rows.yml` (written by `scripts/install_list.py`; run it again after every export). 0 Meshy credits.

## Attack, second version

- **Sword arm from two donors:** b_w1 draws the hand back beside the ear and brings the cut over the shoulder; at the hit its pose
  and that of b_w2 nearly coincide, there b_w2 takes over and carries the cut to his right. No hand keys on this arm.
  `swing()` samples both; up to the turn the way is gone at an even pace (arc length), so nothing jerks at the start.
- **Trunk, step, free arm:** own keys. Foot lands .43, hips fastest .47, chest .50, arm, blade and tip .57-.60. Hit stays at .60.
- **Shoulder:** after the hit the collarbone stays with the chest (.85), otherwise the armhole gapes behind the arm.
- **Free arm:** the elbow's pole must stand across the arm; pointing down along a nearly straight arm it flips by 60 degrees.
- **Check:** `blow.py` prints the five points of the review with pass or FAIL (on the old clip it fails the same five);
  `attack_review.py old_clay.glb new_clay.glb` (files of `clay_glb.py`, the game model has no sword in it) writes strips and film to `review/attack2/`. Energy tables: `work/atk/energy_before.txt`, `energy_after.txt`.
- **Numbers:** arm to head 10.7 cm at least; tip 27.3 m/s at the hit (was 14.9), 1.83 m ahead, on the middle line, 1.33 m high, 29 degrees
  off (5 of them sideways); from .70 to 1.0 s 41 to 61 degrees off, hand 33 to 41 cm to his right; free elbow 12 cm under its shoulder at least.
- **Left:** the elbow of the sword arm goes 9 cm inside its shoulder after the hit (the arm crosses the body, nothing cuts through);
  the edge is 26 degrees off its path one frame after the hit; blade before the eyes for one frame of the recovery (1.27 s).
- `mm8_m456_opus.glb` md5 e3b63a1feb1e607dd908b8d762dda0ac, sword unchanged 509e451c62c51a8c442f7d1d6dbab31d. Game run `r11`.

## STOP B, third time: steel as dented plate (replaced on 25 Dec)

History only: `dents.py` and the settings `dents` are gone from `scripts/`, copies in `work/steel4/today`.

`scripts/dents.py` lays the steel out in space, `compose.py` `steel()` puts it on the texture; settings in `tune.json` `dents`.

- **Lights:** form light on normals tilted piece by piece (irregular pieces, twice as long as wide along the limb), ranked, then
  given a brightness curve per part. Short lights with fairly crisp edges; behind, the legs are calmer (`behind`).
- **Seams:** thigh (one slanting, one down the outer front, one behind above the knee), shin, ankle, forearm, scratches on
  chest and back. Also cut into the normal map; the dents tilt it.
- **Tier colour:** irregular patches with a fixed share per part, per leg, before and behind, slightly more on his left.
  Tones in `regions.sheen`; `white` says how fast the colour fades in the lights.
- **Grey:** hue by brightness from the three raw palettes (`hue`), slightly warm. Steel is rougher (.52) and less shiny (.38).
- **Hollow of the knee:** no lights, ribs taken out of the normal map.

Tuning in a minute: `compose.py`, `tier_textures.py`, then `flat.py out.png a` (paint without light, tier weight beside it).
The state before this round is in `work/b2/`.

Lessons: random pieces as strong as the form light look like camouflage, the form must lead. `tview.py` shows the tier textures of
`work/maps/tier_*`: without `tier_textures.py` it shows the old paint. The tier colour must fade in the lights, or it reads as cloth.

Numbers of this build (game run `r10`): steel median / p90 / share of tier colour: green 80 / 193 / .31, blue 80 / 190 / .47, crimson 67 / 170 / .33
(sprite 79 / 215 / .17, 73 / 215 / .30, 73 / 215 / .27). `mm8_m456_opus.glb` md5 c0dff67b3a32509292f75c76f46e435e, sword unchanged 509e451c62c51a8c442f7d1d6dbab31d.
`same_shape.py work/b2/mm8_m456_opus.glb export/mm8_m456_opus.glb`: meshes, UVs, skin, rig and clips byte for byte the accepted ones.
`gutter_check.py`: colour maps clean; 1,413 rim texels of the body normal map are off, as many as in the accepted build (it is halved after the fill).

## STOP B, second time: proportions, stance, steel

Files: `export/mm8_m456_opus.glb`, `export/mm8_m456_sword_opus.glb`. First picture: `review/stopb/sprite_old_new.png`
(`cmp456.py`). The others in `review/stopb/` as before; lower half of `game_near mid close dead` is the installed model.

How it was done: `reshape.py` moves vertices, normals and joints of the accepted build and nothing else (topology, weights, UVs
and bake stay). It starts from `work/rig_b1.npz`, `work/frozen_b1/` and `work/high/posed_b1.npz`, never from its own result.

| Review point | Now |
|---|---|
| Head | 12 % larger, 19 mm higher; the chin is level with the rims' upper ends, the mail collar shows |
| Chest and shoulders | 10 % narrower at the shoulders, fading out at the waist; shoulders slope; the sleeve's corner is round |
| Knee | joint, guard, ring and boot cuff 45 mm lower at the same leg length |
| Stance | chest lean 9 degrees (was 23), knees bent 41 / 37 (was 61 / 64), hips 78 mm higher, elbows bent 65 / 73 and in at the body |
| Sword | broad side turned 41 degrees to the viewer in Standing and Fidget, 39 to 45 in Walking: elbow first, 20 degrees from the wrist; the blow keeps its numbers |
| Steel | replaced in the third round, see above; `sides()` is left for the mail only |
| Prongs, thumb, fist, knee guards | `reshape.py` `prongs`, `band`; `thumb.py ... grip=1`; the two triangles in the fist lie on the hand's own mail (`fistuv.py`); dark field and light edge on the step |

| Slits | heel and sole closed (`reshape.py` `shape`, part Sole), neck skin runs down into the collar (`tuck`) |

Numbers of this build (`work/logs/`): triangles 10,073 / 5,399 / 2,400 / 1,300 and sword 624 / 330 / 180 / 130; blow side -8
degrees, tip 1.80 m ahead, 12.0 m/s, edge 18, free hand .42; knee off the foot Attack 7 / 4, Hit 3 / 4, Fidget 3 / 7; worst
stretch 2.46 (sleeve, Attack); helmet and guard in the collar at most 5 mm; `neck.py` 0 in all clips. Steel, sprite against game:
green median 79 / 85, 90th percentile 215 / 214; blue 73 / 78 and 215 / 220. Single parts differ more (thighs' 90th percentile
215 / 170 to 177, blue shins' 78 / 113). Crimson is not measured in the game.

## Lessons of this round

- The fist's fill had been painted with mail since the paint, but its UV island is a sliver of 60 texels: nothing painted there can
  show. Look at the size of the island before painting it again.
- A higher count of `see.py` at one place is worth a picture: under the right heel daylight showed (2 to 5 mm).

- The shoulders' slope uncovered neck skin that had always stood outside the mail collar. No gate looked at it: `neck.py` does now.
- The hand keys of the attack are places in the room. When the shoulder joints moved, the blow turned by 5 degrees until the hand
  moved along with them (`along` in `clips.py`).
- Rolling the blade in the wrist alone cost 41 degrees of bend. The elbow hanging in under the hand gives most of the roll for nothing.

## STOP A2: result of the fix round

Pictures (all of `review/stopa2/`): `turnaround.png head.png hands.png hands_detail.png relief.png stand_fidget.png
attack_strip.png attack_player_view.png attack_trajectory.png hit_strip.png look_corners.png knees_behind.png death_strip.png
death_end.png walking_strip.png running_strip.png silhouettes_200_96.png`. Drawn with `CULL=1` (back faces left out, as the
game does).

| Point | Now |
|---|---|
| 1 Beard | ends under the chin, half as thick, mail collar visible below it |
| 2 Crest | ribbed band of even width, 27 % of the helmet's width, blunt |
| 3 Thighs | one plate edge at the outside, from under the belt to above the knee |
| 4 Knee guards | second step inside the rim, raised middle (detail mesh only) |
| 5 Hands | sword thumb over the first two fingers; free fist closed: two small dark triangles (`rig.py` `web`) fill the loop of the index finger |
| 6 Specks | linings of neck guard and breastplate further in; the skin at the nape goes straight down into the collar (`nape`) |

Also: the opening round the glove inside the wrist ring is closed (`limbs.py`, last row of the forearm).
The dark marks on the breastplate in attack pictures are the review renderer's own shadows on the coarse mesh (gone with the
shadow ray off, `work/tmp/shade.png`), not in the model. The purple specks were linings coming through (fixed).

Numbers of the build before the fix round:

| What | Value |
|---|---|
| Triangles | 10,073 figure + 624 sword = 10,697; 60 joints; `check_glb.py` no FAIL (LOOK: the two triangles in the fist) |
| Attack at 0.60 s | contact side -8 degrees, 1.82 m ahead, tip x -.11 m, 12.1 m/s, edge 17, free hand .44, sword wrist 25 sideways |
| Knee off the foot, degrees | Attack 7 / 4, Hit 3 / 3, Fidget 3 / 6 |
| Turns per frame | Attack 35, Hit 31, Death 31, walk 21, runs 37 (feet, accepted) |
| Stretch (limit 2.5) | worst 2.30 (neck skin, Attack) |
| Head against plate and collar | Hit 7.9 mm, Death 0.5, all others 0 |
| Look corners, limits now 25 / 12 | neck guard 12 mm in the collar, 14 in the back plate (Attack), rail 7, beard 7; not visible in `look_corners.png` |
| Dead | lowest point 2 mm, resting parts 2 to 5 mm |

## Order from the user (2026-12-24, through the coordinator), lifted on 25 Dec

25 Dec: may be installed after the reduction, by the lead only. Until then the order was: mm8_m456 stays out of `assets_dev`: no `install_model.py`, no rows in `actors.yml`, no GLB into
`assets_source/worlds`. Game pictures only with the candidate mounted from this project folder (`candidate.sh`,
`ingame.py --cand`); those scripts may read `assets_dev` but never write there.

## Decisions worth keeping

- Sword in the left hand comes from mirroring on export, not from the clips. Everything in `scripts/` is right-handed.
- The forearm steel is stiff (one bone); the glove's cuff turns inside it. With twist weights the tube wrinkled at the blow.
- Knee plates follow half of the knee's bend only, never its twist or an over-stretched knee (`motion.halves`).
- `edge_pole` / `edge_roll` in `clips.py` find elbow and wrist so that the blade cuts with its edge. Moving the wind-up
  earlier was what brought the upper arm under 35 degrees a frame; more smoothing did not help.
- The neck's skin near the collar takes the collar's weights, or it comes through the mail when the head tilts back.
- Death: the donor's fall jumps and then lies on the crest with the hips in the air. The general floor gate passed it, because something always touched; `fall.py` shows it part by part.
- `corpse.py` sets the knee bends first and lets the heels touch; solving thigh and shin apart bent the knees backwards.
- `rig.py` hides skin nobody sees; at the nape it must reach into the collar (`nape`), or daylight shows when the head bends back.
- Tightening the free fist's fingers further only pushed the tips through the back of the hand; the two `web` triangles were the way out.

## From the freeze to STOP B

`freeze.py go` ran once (`work/frozen/`, never again without a reason), then `uvs.sh`, `bakes.sh`. Paint: `codex_all.sh <sets>`
(brief `references_repaint/CODEX_BRIEF.md`), `paint.sh project` (then `merge` or `compose` to go on from there; colours and
tiers in `tune.json`), `props_glb.py` (sword), `lods.py`, `candidate.sh`, `final_gates.sh`, `stop_b_game.sh <run>`, `stop_b.sh`;
all after the painting in one go: `final.sh <run> [project|merge|compose]`.

## First install, 25 Dec 2026, by the lead (old steel)

- Body `916ed032...`, sword `41238b7b...`, three rows in `assets_dev/worlds/mm8/models/actors.yml`. Back: `work/before_install/` (`assets_source`, `assets_dev` with `actors.yml`).
- The regression case found him 205.5 units tall instead of 196.9 (the change of proportions made the body longer, the scale was not adjusted): scale 116.6105 -> **111.76** in `actors.yml`, `proposed_rows.yml`, `bind.py`, `final_gates.sh`.
- Accepted: the smaller scale makes Dragon Hunter C (Standard) wander at 1.54 times the walk's speed, limit 1.5. Stride 1.64 would pass, but then Dragon Hunter A under MAW walks at 2.0 with 10 % foot sliding instead of running. The true stride 1.60 stays.
- Clip lengths in `mm8_dragon_hunter_actor_models_keep_native_roles` changed in the source, checked after the next build. Checked now: `cooked_check.py` 3,407 ok, 0 stale; head and sway gate ok; pictures in the game, standing and fighting: `review/ingame/inst2`, `inst_fight`.
