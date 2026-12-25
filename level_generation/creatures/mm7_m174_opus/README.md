# MM7 Cleric of the Sun `mm7_m174`, Opus wave rebuild (batch 4, lead D)

Contract: `../opus_wave/BRIEF.md`, `ASTRA_TIPS.md`, `BATCH2..4_NOTES.md`. Task: `../opus_wave/lead_messages/mm7_m174.md`.

## State
**INSTALLED 25 December 2026** by lead D, allowed by the user; not committed by this project. Installed file = `ready/mm7_m174.glb` = `export/mm7_m174.glb`, sha256 `f1536f3548345dad36da296b65486c29a7a9260595c38e4e50b6294ce5b797ff`: the light model `work/reduce/mm7_m174.glb` (sha256 `80d09adb...`) plus the old clip names as second names. The three rows and the effect `openyamm:fx/sun_crown` are in. Seen by the lead standing and fighting in the game, with the flare of the crown.
Before that, the same day: the user's round (cloth, below) and the triangle reduction (HANDOFF.md, "Triangle reduction").
STOP B accepted; the finishing round after it changed LOD2, LOD3, the glow of the rays, the shadow beside the collar (texture only) and the limits of the head's turn. The meshes of LOD0 and LOD1 and all clips are bit-identical to STOP B.
Meshy 0 credits, Codex 32 pictures. UVs frozen (Body 2K 77.8 % used, Head 1K 69.2 %), three tiers, four LODs.
Gates on the export of 18:22: check_glb no FAIL; gait gate PASSED for walk and run with scale 118.7 and strides 1.215 / 1.62; knees 4 and 2 degrees planted, 7 to 8 in the gaits.
**Triangles 11,732 / 3,484 / 1,594 / 883, shadows 1,199 / 1,000 / 599 / 349** (before the reduction 11,732 / 4,795 / 2,249 / 1,299 and 1,599 / 1,249 / 849 / 499). see_through holes 60 / 11,935 / 2,041 / 2,148 of about 6 million rays per level (before 60 / 13,905 / 3,106 / 1,451); on LOD1 nearly all look up into the hem from below the floor.
Viewer `viewer_cand/index.html`: shared check without errors. Pictures: `review/stopb/` (`game_lods`, `game_attack`, `game_back_m406` and `neck` are of the final state).
Pictures of the reduction, old beside new: `review/reduce/`.

## Known leftovers
- LOD1: behind the hanging front panel the dress lies 8 to 17 mm further back than LOD0 while he walks or runs (old LOD1 1 to 8 mm): about 2 pixels, smooth, seen only from the side.
- LOD2 at 88 px: the thin side rays break into dots a little more than before. LOD3 has more open rays than before; none showed in the films at 88 px.
- Death: shin, shoe and hem cut into each other for a few frames of the fall. Running: one shoe 10 mm into the hem in one frame; the dress over the leg that swings back hangs up to 150 mm behind the line belt to front knee.
- Attack: in 9 frames a point of the right mantle is faster than 1.5 times the arm, all while the arm hardly moves.
- Not looked at: LOD3's shadow on film, Android, a co-op game (his body is also the cleric of a co-op player).

## User's round (2026-12-25)
Only the 918 tracks of the cloth joints (Skirt, Front, Mantle) in the nine clips changed. Meshes, LODs, UVs, textures, weights and the body's own motion are bit-identical (`work/samecheck.py`, `scripts/put_clips.py`). The version the user saw: `work/user1/mm7_m174_before.glb` (sha256 bc5aecda...).
Cause: the solver itself shook (contacts pushed speed into the cloth) and the contact clean-up added raw steps per frame; in Attack the front flap also flipped over the falling arm at 1.03 s. The skirt was solved as thin cloth and fell in behind the knee.

| mm per 1/30 s against the chest | before | after |
|---|---|---|
| Attack, right mantle: fastest point | 275 (f31) | 109 (f17, the blow itself; wrist 164) |
| points that turn back, worst frame / mean | 74 % / 27.6 % | 1 % / 0.0 % |
| arm at rest .63 to .77 s, median | 13 to 24, turning back | runs out 24, 17, 11, 6, no point turns back |
| fastest point left / right: Cast | 124 / 135 | 52 / 47 |
| Fidget | 226 / 173 | 25 / 23 |
| Hit | 152 / 179 | 74 / 70 |
| Death | 260 / 147 | 61 / 71 |
| Running | 55 / 68 | 42 / 39 |
| Walking: dress bend beyond the stand, most; points over 20 degrees | 47 deg, 17.9 % | 22 deg, 0.1 % |
| Running: the same | 59 deg, 26.5 % | 27 deg, 0.5 % |

Tests: `arm_axis.py` clean (before: Attack 2, Cast 5, Fidget 2 frames with the arm's own line through the cloth, which gate.py cannot see); check_glb, gait, knees and look limits 30 / 8 clean; mantle_gate 5 halves over (before 11). gate.py: only Death (f23 to 35, as before) and one frame of Running (f4, shoe 10 mm at the hem).
Not perfect: in Running the dress over the leg that swings back lies up to 150 mm behind the line belt to front knee (before 118; Walking 64, before 109), it hangs straight there and does not cave in; in 9 frames of Attack a point is faster than 1.5 times the arm, all while the arm hardly moves; look 40 / 15 touches in one frame (the rows use 30 / 8).
Film strips, every frame, before above after: `review/user1/` (`attack_right`, `attack_front`, `walking_*`, `running_*`, `cast_front`, `fidget_front`, `hit_tq`, `death_left`), textured from the viewer: `viewer_textured.png`.

## Installed files and the way back
| file in `ready/` | went to |
|---|---|
| `mm7_m174.glb`, sha256 `f1536f3548345dad36da296b65486c29a7a9260595c38e4e50b6294ce5b797ff` | `assets_source/worlds/mm7/models/mm7_m174.glb`, cooked into `assets_dev` by the installer |
| `sun_crown.yml` (effect `openyamm:fx/sun_crown`) | block in `assets_dev/engine/effects/authored/library.yml` |
| rows Cleric Sun A, B, C (`actors_rows.patch`) | `assets_dev/worlds/mm7/models/actors.yml` |

**Way back** (from the repository root; `X` = `level_generation/creatures/mm7_m174_opus`; `assets_dev` files are hard-linked: always a new file and a rename):
1. `tools/heavy.sh 8 python3 tools/install_model.py X/work/before_install/source_mm7_m174.glb --world mm7 --name mm7_m174.glb`
2. The three old rows from `X/work/before_install/actors.yml` into today's `actors.yml` (only these rows, others change the file too).
3. Take only the `sun_crown` block out of today's `library.yml`; do not put the whole old file back.
Do not copy `runtime_mm7_m174.glb` back: game builds prune its cooked textures.

**Second clip names:** Walking is also `Walk2`, Running also `Jog`, over the same keys: the game refuses a row that names a missing clip, so an older mod could no longer load its maps. `scripts/reduce/finish.sh <in> <out>` adds them (`claude_shared/add_clip_alias.py`); it is the last step of `all.sh` and `cloth_round.sh`, so a rebuild keeps the names and the light levels.

Sockets: `palm_left`, `palm_right` as today, new `rays: Socket_Rays`. Attack timing: impact .60 s (attack) and .80 s (cast) stay as they are in the rows; `sprite_attack_timing.yml` has no line for him and needs none.
`game/coop/CoopBodies.cpp` also uses Cleric Sun A as the body of a co-op player who is a cleric; no change needed there, but not looked at in a co-op game.

## Values, before and installed
| | before | installed |
|---|---|---|
| actor scale | 148.0 | 118.7 (same height on screen as the sprite: middle ray tip 2.09 m) |
| walk | Walk2, stride 1.319 | Walking, 0.9 s, stride 1.215 |
| run | Walking (A), Jog (B, C) | Running, 0.6 s, stride 1.62 |
| attack | 1.1 s, impact .6 | Attack 1.30 s, impact .60 (native blow .5 s, ratio 1.2) |
| cast | impact .8 | Cast 1.70 s, impact .80 |
| death | 3.6 s | Death 1.75 s, then Dead |

Sockets: `Socket_Palm_L`, `Socket_Palm_R` as today, and a new `Socket_Rays` at the foot of the middle ray. The sprite's whole crown lights up around the blow (frames ad and ae): `scripts/sun_crown.yml`, a soft yellow-white halo behind the rays with short beams, .40 to .85 s, brightest at the blow, about half as strong as the palm.
Look limits 30 degrees sideways and 8 up or down instead of 40 and 15: `scripts/look_limits.py` finds no crossing of mask and mantle there in any clip (30 / 10 still touches in one frame of Attack).

## For the lead: regression case
`HeadlessOutdoorDiagnostics.cpp` has no case that names this model, so nothing there must change for the install. Values for a new one: rows Cleric Sun A, B, C (monsters 217, 218, 219), skins m174_a, m174_b, m174_c, scale 118.7;
clips Standing, Walking .9 s (stride 1.215), Running .6 s (1.62), Attack 1.30 s (impact .60), Cast 1.70 s (impact .80), Hit, Fidget, Death 1.75 s, Dead; sockets Socket_Palm_L, Socket_Palm_R, Socket_Rays.
At the impact the right palm is .72 to .77 m in front of the body, .14 m to his right and 1.34 to 1.36 m high. In Death he falls backwards.

## What the raw bitmaps show against the task text
- SEVEN flame rays, not nine: one up the middle, then pairs at about 27, 57 and 86 degrees (counted in ten frames, `review/a_rays_count_native.png`), and the side ones sweep back like a shallow cone instead of lying in one flat plane. Modelled like that.
- The masters' green belt buckle, long black hair and closed hard rim are not on the sprite: left out.
- Scale: one native pixel is 0.0101 m; middle ray tip 2.09 m, mask top 1.80 m.

## For the lead: a mistake of mine in another project (2026-12-24 11:41)
I called `mm8_m472_opus/scripts/before.sh --help`; the script knows no options and ran. It overwrote the pictures in `mm8_m472_opus/review/ingame/before/` and `before_fight/` (git-ignored), which had shown the
necromancer BEFORE the rebuild, with pictures of the model installed now. Nothing else there was written. Still there: the comparison sheet `mm8_m472_opus/review/installed_old_new.png` and the old model in
`mm8_m472_opus/work/before_install/`, from which the pictures could be shot again. I did not repair it, because that folder is not mine.
