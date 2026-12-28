# mm8_m632, rebuilt by Astra under lead E (started 2026-12-26)

Brief: [astra_prompts/mm8/B09_mm8_m632.md](../astra_prompts/mm8/B09_mm8_m632.md). Task and reviews: [lead_messages/mm8_m632.md](../opus_wave/lead_messages/mm8_m632.md). Rules: [BATCH5_NOTES.md](../opus_wave/BATCH5_NOTES.md).

| | |
|---|---|
| Codex session | `01a2b070-9b43-71a2-8149-b4cb4acb4aae` (gpt-6.3-astra, xhigh), also in `work/session_id` |
| Rounds | `lead_briefs/s<n>.md` -> `astra_run_s<n>.log`, `astra_last_message_s<n>.md`; started with `bash level_generation/creatures/opus_wave/astra_round.sh mm8_m632 <n> <prompt file>` |
| State | INSTALLED 28 Dec 2026 on the user's word: body 49774924 with far levels, shadows and rows; old weapon files removed where new ones replace them; back-up in work/before_install |
| Geometry | Body 12,000 / 3,993 / 1,598 / 900 triangles, crossbow 1,120 / 559 / 280 / 134, 103 joints, at most 4 influences. Built by scripts/paint/levels.py |
| Shadow triangles | Body 1,189 / 984 / 590 / 343. The crossbow has none of its own |
| Animation | Ten clips, 750 keys per sampled channel set across the ten timelines. See review/b for final films and measurements. |
| UV, painting, reduction and private game | Frozen in work/uv2/FROZEN (work/uv/ is Astra's older layout). 97 painted pictures. Textured pair, patch and checksums in ready/. Private runs complete. Removed the hard links. |
| Installed | no. Nothing goes into `assets_dev` or `assets_source` until the user says so |

Matched old and new captures in `review/ingame/old*`, `group`, `fidget`, `walk`, `fight`, `shade`, `dungeon`, `shade1`, `dungeon1` and `far1` through `far3`. Earlier lead pictures are in `review/ingame/before*/`. Enlarged native bitmaps in `review/lead_native/`.

## Claude round, STOP A (26 December 2026)

Everything below this section describes Astra's rounds and is history; where it disagrees, this section holds.

Clip lengths, release (1.05 s, 1.25 s in the game), strides (1.375 / 2.565 / 2.740), look limits, joint and clip names are unchanged. The shot was put together again
from two library shots and keys by hand (`scripts/shot.py`), hair and skirt swing in a spring solve (`scripts/sway.py`), and most of the mesh is new
(`scripts/claude/gear.py`, `head.py`, `flesh.py`; joined in `scripts/model.py`). `scripts/claude/sculpt.py` writes the detailed mesh for the bake
(2.1 million triangles, `work/claude/sculpt.npz`).

### The attack questions (CLAUDE_TOUCHUP.md)

1. Does it read as a shot at the player within half a second? The raise starts at .2 s, the muzzle is level on the victim at .5 s, the stock is home at the cheek at .7 s and stays there until the release at 1.05 s. From the victim's eye height (`films/`, view "eye") one sees bolt, eye and brow behind it.
2. Wind-up: he dips and turns away first (0 to .2 s), then the bow comes up with the step.
3. Do the feet carry the weight, does the hip start it? Rear foot steps back 200 mm and is planted at .5 s, before the stock arrives. In the hold he leans 17 mm into the bow and sinks 8 mm; the shot rocks the hips 63 mm back and 43 mm down into the knees until 1.25 s. Pelvis over the clip: 39 / 51 / 123 mm (sideways, up, forward).
4. Does it run on after the shot? Muzzle climbs 48 degrees until 1.20 s, chest leans back 15 degrees, then the bow falls with its weight; the left hand is thrown open and closes to a fist.
5. Recovery: the rear foot steps in again from 1.45 to 1.8 s, bow back into the carry; first and last frame equal Standing (0.0 mm).
6. Donors: three shots on his own body in `films/donors.mp4` (names in `work/`): M raises well but has no recoil, R has a moderate late recoil, L moves nothing in the trunk. Taken: raise after M, recoil after R, rest by hand.

### Limb thickness, Standing, mm, front / side

Native: `review/lead_native/` source bitmaps (`scripts/native.py`), 166 px = 1,400.6 mm, so one pixel is 8.4 mm; read to half a pixel. Model: `scripts/claude/widths.py`, across the limb. Rulers: `review/claude/stopA_ruler_*.png`.

| Place | Native | Astra | Now (right, left) | Difference |
|---|---|---|---|---|
| Neck | hidden by beard, hair and plates in all five views | | | not measurable |
| Upper arm, middle | 140 / 156 | 153 / 186 | 145 / 172, 145 / 149 | +4 % / +3 % (mean of both arms) |
| Upper arm above the elbow | 130 / 145 | 128 / 167 | 138 / 151, 140 / 149 | +7 % / +3 % |
| Forearm in the bracer, top | 143 / 143 | 144 / 137 | 138 / 130, 145 / 134 | -1 % / -8 % |
| Wrist, lower rim | 110 / 93 | 92 / 94 | 106 / 108, 108 / 108 | -3 % / +16 %, round ring; mean of front and side +5 % |
| Thigh, middle | 156 / 150 to 160 (side half hidden by the stock, read from the rear quarter view) | 158 / 160 | 160 / 171, 159 / 170 | +2 % / +7 to +13 % |
| Knee, above the fur | 147 / at least 135 | 133 / 142 | 145 / 135, 144 / 134 | -2 % / 0 % |
| Calf, boot shaft | 139 / 152 | 172 / 156 | 151 / 151 | +9 % / 0 % |
| Ankle, lower boot | 152 to 177 / hidden by the other boot | 172 / 156 | about 150 | -9 % against the middle |

Outside 10 %: the wrist rim from the side (a metal ring is round, the sprite's is drawn 1 pixel narrower on each side) and, at worst reading, the thigh's depth.

### Scripts of this round (`scripts/claude/`)

`all.sh [keep]` export, gates, films. `stopa.sh` STOP A pictures. `ba.py` before and after per fault. `ruler.py`, `widths.py`, `limbs.py` thickness. `gravity.py` hair against the vertical.
`winding.py` faces seen from behind. `headturn.py`, `headspot.py` head at the look corners. `clay.py` game and detailed mesh in grey. `look.py`, `close.py` any clip, time, place. Logs: `review/claude/gates/`.

## Shape study

Build directly from the sprites. The old HD views are rejected as modelling templates. In particular omit the cheek flaps, triangular metal apron and polished riveted pauldrons. Standing measures 1.4006 m including horns. Keep the long rear panel closed and line the pointed front with light cloth. Native palettes 633–635 also change the cuff trim and dark undershirt. Head, hair, skin and bow stay shared. The palettes come from the original ACT files and the indexed bitmaps from the archived MM8 sprites.

Only the three MM8 rows use the old attachment. Preserve B_Spine, B_Neck, B_Head, DarkDwarf, Crossbow and all ten clip names. Keep the 1.05 s release, fitted to 1.25 s in game time. Physical damage only for 175–177. The new bow is local. No changes to the game.

I used the native sheets directly to keep the crouch and short, broad proportions. The earlier project records
the user’s approval of the dwarf and a revision that sped up the aim. The hold now begins at 0.750 s in the clip.
The lead approved timing changes in Review 1. Fidget now takes 2.50 seconds. Attack takes 1.90
to give him time to let go, lower the bow with one hand and step in again.
The shot uses a lift and a pause at eye height. The trigger key carries the event and the recoil
starts immediately after it. There is no melee swing. The stock sits closer to the body than it does in the bitmap.

Review 1 also called for a plank stock and a stronger reaction. The limbs are swept along
curves. The revised shoulder saddle overlaps the breast and back under the hair and plates.
One white study colour covers the temple hair, beard and plait. I kept the original head limits.
Hit uses the same duration, with more backward lean, lateral bend and follow-through in the beard.

## Review 2

The boot now closes on the fur ring with a long uneven toe. I removed the whole tread. I brought
the upper edges of all three hide courses down into the mantle. The short sleeve runs around
the upper arm and the cloth colour continues onto the upper arm where it can show under
that edge. The hem comes closer to both legs, particularly behind. Its front rolls down on the
lap after the dwarf lands. I measured both the hand bone and the line from the wrist to the
knuckles in three dimensions. The stock runs obliquely through the fist. B_R_Grip lets the
pad and the fingers keep that contact as the wrist straightens under the bracer. The left hand
closes more at rest and the last joints follow the beard on the way down.

The moustache follows the jaw. Sideburn roots follow the jaw, the ends follow the beard.
The middle of the right sideburn can compress against the butt during aim. The four limit poses
apply additive yaw and pitch at the two original pivots. The leads' models retain the live
impact time and gameplay. The hanging boot lining and sleeve edges come from the native views.

## Review 3

For the materials I studied m406's paint, finish4, finish4b and export4 scripts, then compared
the cooked dwarf with the installed version, the native poses and m406 in the game. Use
gameFirst, gameShade and gameDungeon to compare the helmet and scales as the light falls off.
The four columns show the installed B, this B, the bitmap and this B forced to LOD1.
The studio strips show colour, relief and motion. Judge the highlights in the game captures.
The lighting views and standing studies also apply to the last cloth correction. Only the front
mail tracks in Walking, Walk2, Running and Sprint changed in that pass. I recooked the pair and
repeated the private walk and fight, including the approach, after the correction.

The helmet and mail have their own wear, polish and roughness. Bronze belongs to individual
scales. The plates have outward ridges, with short dark clumps on the boot and plain folds
on the sleeve. The horns darken at the tips and the eight thorns taper almost to a point.
The beard uses a filled core with smooth normals across locks and long painted strands.
There is clearance behind it for the stroke and fall. I moved the belt clear of the plait.
The belt is wider with two courses of inset studs and a third of raised studs. Pin now names
the side keeper. The bronze ring has no tongue. The bracers taper to the wrist. The alternating
azimuths of the rim loops round the contour without adding UV cuts.

## Review 4

The accepted B2 pair, manifest patch and hashes stay in work/ready_stop_b2. The changes are
confined to the four finishing requests. scripts/scope.py compares the exported rig, motion,
triangles and skin to B2. It also checks the frozen near UVs, the unchanged bow and the row patch.
The reduced colour charts are packed in face-area order on each build.

The helmet has a warm iron base with small polished cuts. The plates use short ridges with
interrupted dry tips in the sculpt and paint. The boot keeps its dark curls. Bracer dye and edge
wear share the native family colours, with lower specular response and .55–.70 roughness.
The white binding is warm and worn on the cuff and skirt. The violet rear folds have different
widths, slopes and depths.

scripts/tone.py reads the pre-edit samples in review/b/tone_b2.json and compares the same
rectangles on the unscaled game PNGs against ID 176's native sa0. Do not replace the baseline.
Daylight median luma fell 39.07% on the crown, 36.97% on the plates and 31.54% on the boot.
The full comparison, including the small highlight on the helmet, is in STOP_B.md.
The crown includes both the warm hollow and the bright side. The smaller sun patch is also
used in light.log. The plates sample both shoulders together below the thorns.

## Work

`bash scripts/run.sh python3 <absolute script>` uses the E lane, server first. Exact motion sources live in ignored `work/source.json`. D and K are the two LoMM dwarf sets. X is the LoMM crossbow layer. Read from world transforms by `scripts/donor.py`. X supplies a recoil only. The one-handed carry, lift and left catch are fitted to the actual wood.

The cheek hair settles into the space between the stock and the face at full draw. He stands on his
left foot as the right foot goes back, then sets both feet for the shot. The right hand keeps its grip throughout. The other opens at release, rises under the bow and drops away.
The mail and lining still use the frozen loops. Their front edges now climb to the belt
over each hip. The pointed centre hangs between the thighs. The closed back swings with
the stride. The weights follow the cut. In each gait the centre swings sideways,
with the short edge gathering under the belt over the advancing thigh. Check the apron
against the legs and ring separately. The side view catches a shelf even if the mesh clears. The old FrontFoldL
and FrontFoldR tracks stay in the rig for continuity and carry no vertices. I fitted
the secondary swing of Lock2 and Lock3 to the wider belt on landing. The gait, grip,
aim and fall of the body retain the approved timing and motion.

## Motion selection

Two dwarf auditions on our body in `review/a/try*.jpg` (D in the first two rows, K below, front and right). Early fitting studies. The individual library identifiers live only in `work/source.json`. Read the local library in place.

| Output | Source | Choice after audition |
|---|---|---|
| Standing | LoMM D | small breathing cycle, no weapon flourish |
| Walking, Walk2 | LoMM D pace | lower elbows and quieter chest. Keep both names for the old test and live walk |
| Running, Sprint | LoMM D rush | the K body twist makes the free elbow jump up to the shoulder. Widen the landing, soften yaw and solve backward foot speed |
| Attack | custom raise and two-handed hold, LoMM X crossbow recoil | same-side bolt release. Neither axe arm can guide the stock. Key the muzzle, calculate both arms from the wood |
| Hit | LoMM D flinch | fling head and chest back to his right over D, open the free hand and throw the bow out |
| Fidget | LoMM D with custom left hand | keep the small head dip and time the rake down the beard |
| Death, Dead | LoMM D backfall, fitted landing and rest | K tips early. Plant the feet until contact, let the legs kick, keep the weapon attached |

All wrist rotations are fitted. The main axes in the shaping scripts are x to viewer right, y forward, z up in millimetres. GLB axes are x, z, y, with reversed triangle winding and a single scale for both meshes. Closed shells, graded weights at the elbows, knees and belly. The study in export/ uses flat colours. The release candidate in ready/ uses the frozen UVs and packed maps.

## Hands and sculpt

The five fingers start at open edges of one palm mesh. Four meet across the knuckle webs and the
thumb leaves an opening in the inner pad. Each hand has 342 vertices and 680 triangles. These are
custom loops proportioned to the dwarf and the flat tiller. The MPFB-based hand in the reference
sheet for mm7_m190 was a visual guide. The shape code checks the edge pairs and Euler count.
scripts/finger_check.py checks each hand and each of the three skirt layers for self-intersections at every baked key.
The hand skin continues up under each bracer. During Fidget the palm rolls across the front of the beard. The bent thumb follows its face
and the four fingers curl as the hand descends over the taper. The beard yields 1.65° and returns.
The underside at rest sits 10.62–19.38 mm from the chest on the centre line. Check all four
look limits as well as neutral. The upper beard follows the chin into the hand on a downward turn
unless the wrist gives it space at the start of the stroke.

The bake source is a set of separate surfaces in work/m632_detail.blend.
scripts/detail.py subdivides the same sections used to build the game mesh. The extra geometry is for baking only.
It follows the scales, the strands of hair, the lips on the plates and the folds of the cloth.
The sculpt also carries skin creases, leather compression, faint horn growth near the roots and short fur clumps on the boots and small studded scales at the cuffs.
This pass was built on the fitted game cage. It is still editable and has no UVs.
scripts/detail_blend.py stores the body parts in bind pose and the rigid bow in a hidden
collection at the socket origin. Enable that collection alone for a separate bow bake.
The review pictures use the corresponding sections posed by the exported rig.

## For the lead — regression case

The actor manifest maps IDs 175–177 to Dark Dwarf A–C. Only these three entries use the current bow.
Keep the body name, scale 118.5185788543, yaw offset −1.570796327, upper body root B_Spine,
look at B_Neck and B_Head (±25° yaw, ±15° pitch) and both Attack bindings. The heel-to-horn
height at rest is 1.4006 m, which gives 166.0 game units at that scale. The candidate uses a
new rigid attachment at Crossbow. The movable string centre and quarrel belong to the body rig.
The string moves forward 138 authored mm, as the quarrel collapses to 0.0001 scale. The clip
resets both on the way down. There is no travelling projectile or ammunition logic.

The test `mm8_dark_dwarf_actor_models_keep_tiers_crossbow_and_native_roles` in
`game/outdoor/HeadlessOutdoorDiagnostics.cpp` summons all three tiers. It checks valid bounds,
166 ± 3 units, melee impact at 1.05 ± 0.001 s, one mm8_m632.glb with variants 1–3,
DarkDwarf with three reduced levels, the Crossbow and look nodes, and eight clip lengths to 0.01 s.
For all eight animation states at tick 16 it checks model presence and bounds, tick, HP, monster ID and XY.
At install the lead will need to change two expected durations in the test. The event stays at 1.05.

| Clip | Candidate seconds | Change |
|---|---:|---|
| Standing | 2.00 | same |
| Walking | 0.80 | same |
| Walk2 | 0.76 | same, live walk |
| Running | 44/60 | same |
| Sprint | 0.53 | same |
| Attack | **1.90** | previously 1.55 |
| Hit | 0.60 | same |
| Fidget | **2.50** | previously 1.25 |
| Death | 1.50 | same |
| Dead | 1.00 | same |

The candidate binds skin m632_a, m632_b or m632_c on the same DarkDwarf mesh. Walk2,
Running and Sprint use 1.375, 2.565 and 2.740 m instead of 1.4009, 2.896 and 3.1509 m.
The full proposed rows are in review/b/rows.yml and the three edits in ready/actors_rows.patch.
Each row attaches mm8_m632_crossbow_astra.glb at Crossbow. The private overlay is the only
place those rows run. The regression source stays untouched. The original masters add metal around the cheeks, regular smooth steel
layers and a rigid modesty plate. Use the native stance and irregular shoulder layers instead.
The native horns turn back in profile with their fine tips flaring outward in front.

## Bake and paint

Body, Head and Bow each have a separate frozen 1024² atlas. The copied uv_atlas pipeline
runs PartUV, seam optimization and Sparrow. The bow needed a cut beneath a fitting.
The pregenerated UV files under work/uv/ are inputs now. Do not rerun freeze or layout.
bake.py checks their hashes and interpolates each chart on its own subdivided surface.
The normal comes from the signed slope change, the hollow and ridge colour from curvature,
and the occlusion in the paint from 48 cosine-weighted visibility samples. The bow is baked separately at its
own socket origin. The maps are base colour, tangent normal and a packed specular mask, roughness and metallic map.
The OpenYAMM material extras select the red specular channel. Both glTF factors are 1.
finish_check.py reads the embedded PNGs, checks the metal ranges and verifies the nonmetals.
Material classes are separate inspection masks.

material.py draws the courses of mail and bright and dark sides of damage in object space.
It follows the longitudinal coordinate of each lock, the length of the horn and the grain of
the wood. Skin uses quiet red-brown tones with veins confined to low relief.
tier_ramps.py uses the indexed ACT colours for each region with a lighting correction.
RGB on the body mask selects bracers, apron and light trim, and sleeve and rear cloth.
The three variants share every image. levels.py reduces sections by hand, preserves weights
and closes each retained volume. far.py samples the nearest texels of the same piece on the
near surface and transfers colour, region and material maps. The shadow meshes use positions and skin.
The three visible reductions keep the neck behind the jaw and a middle course above the knee.
Joining the hem to the mail at the lowest row prevents the lining from breaking through
at speed. Skip the two tears that end above the scales when sampling LOD1. LOD1 retains
separate fingers. At LOD3 the eye, brow, moustache and buckle move into the colour map.
The braid follows the envelope of its three rotating locks. All far vertices retain the
exact position and weights of a source vertex. The rigid bow follows the Crossbow node.

## Rebuild and review

For a full rebuild use the following commands in order. Each goes through the E lane. The first exports the
cage, bakes the detail, paints and packs the pair without touching the UV layout. The host needs NumPy, SciPy, Pillow, gcc, Blender
and the motion library selected by work/source.json. The bake regenerates the fields in
work/tmp. The final checks reassemble the near primitive splits and compare all positions,
joint indices, weights, normals, triangles, animation samples and frozen texture coordinates.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/scripts/repaint.sh
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/scripts/run.sh /snap/bin/blender -b --factory-startup -t 6 --python-exit-code 1 -P /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/scripts/studio.py
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/scripts/run.sh bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/scripts/compose.sh proof lod film
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/scripts/run.sh bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/scripts/compose.sh gates see seals
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/scripts/game.sh cook group shade dungeon far1 shade1 dungeon1 far2 far3 shadow walk fight old oldshade olddungeon old2 old3 oldwalk oldfight bar
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/scripts/run.sh python3 -B /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/scripts/pairs.py
```

For the narrower STOP C pass, use the first command above and then the three below.
The final.sh tasks called by compose.sh run the changed checks, refresh the clay study
and capture the relevant GLB sheets. The game task reuses the installed comparison shots.

```bash
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/scripts/run.sh bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/scripts/compose.sh finish studies stroke see seals
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/scripts/game.sh cook group shade dungeon far1 shade1 dungeon1 far2 far3 fidget
bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/scripts/run.sh bash /home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m632_astra/scripts/compose.sh light
```

The game script uses a private binary and read-only hard links. Only work/cand/cooked receives
the new manifest and cooked pair. Remove the private directory by absolute literal path after
the last game run. The game must stay minimized with VSync on. No build, staging or install.

The historical Review 2 comparisons are fix1 and fix2. Keep the A2 samples for those two in work/tmp/before.npy.
Use gameFirst, gameShade and gameDungeon for the matched lighting comparisons and gameGroup for the MM7 material reference. The centre crops in light.log use the unmodified screenshots.
The LOD sheets show body and attachment separately. profile.log gives differences in covered
area and slopes by panel. holes.log is the shared test. seals.log covers all keys at all levels. Films
use the final animated GLBs. The open-hand study uses one separate pose on the same mesh.
For each clip there are eight cells and four more on the Extra sheet, except for Attack
which has two sheets of eight. Each hand has its own pair of cameras. At release, victim.jpg
shows the two frames either side at 30 Hz game time. See STOP_B.md for paths and measurements.

Open the clay study work/m632.blend on Standing, select the rig and change the action to inspect another clip.
The frame rate is 60. The GLBs and scripts are authoritative. Rebuilding replaces the Blender study file.
