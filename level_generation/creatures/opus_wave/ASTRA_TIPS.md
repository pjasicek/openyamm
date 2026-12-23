# Tips from the three Astra reviews, 2026-12-22 (checked and accepted by the lead)

Full reports: `astra_reviews/{shape,motion,workflow}/REPORT.md`; measurements `astra_reviews/motion/work/measurements.txt`.
What stands here is part of the contract; where it contradicts `BRIEF.md` or an older guide, this file wins.

## Before the UV freeze

1. **Faces.** Build eyelids and lips as loops, not as sculpted noise: `../mm7_m342_astra/scripts/portrait.py:4-189`, result
   `../mm7_m342_astra/review/s2c/head_clay.png`. Upper lid covers part of the iris, lower lid relaxed, lid thickness tapering
   to the corners, both lips on one closing line with two peaks. A staring eye is the most common fault. Protect these loops in
   the reduction (150-300 triangles moved there). **Corrected rule:** narrow jaw and small chin only where the master has
   them; the dwarf woman and the goblin woman keep their broad faces.
2. **Hair.** Three or four overlapping masses; the widest locks end in two or three points, not one; interrupt the fringe over
   one eyebrow; small strands in the bake. Check with the head turned against the shoulders.
3. **Cloth.** Folds start at supports (belt, elbow, armpit, hip), differ in depth and end staggered; keep crest and trough
   columns in the game mesh: `../mm7_m342_astra/scripts/skirt.py:7-85`.
4. **Grip.** Import the real weapon at its socket before you pose the fingers; close each joint until the pad touches, thumb
   over the first two fingers. Measure the hand against the shaft too, a gate must not leave that pair out.
5. **Stretched shoulders.** Measure the longest visible edges at the highest arm: over 2.5 times the rest length the weave
   smears. Spread the change of weights from trunk to arm over several rings, equal weights at seams, a fold in the armpit.
6. **Silhouette with weapon** at 96 and 200 pixels height, from the front too.
7. Keep about 200 triangles free for late repairs. Flush studs, eyelets and embroidery belong into the bake.

## Motion

8. **The game speeds up the wind-up:** the clip from 0 to the blow is fitted into the native action (4 ticks = 0.50 s,
   5 = 0.625 s; `game/fx/WorldFxSystem.cpp:2210`), the rest plays at its own speed. Report the ratio, blow time / native time.
   Above about 1.3 shorten the preparation and watch the strip at game speed, with the step into the recovery.
9. **The blow** is where a cut crosses the target, where a thrust reaches furthest usefully, where a projectile leaves the
   hand; it need not be the frame of the highest speed.
10. **Weight.** A heavy blow needs a leg: short lead step or lifted rear heel, pelvis moving forward, and the way back.
    Planted feet are no goal in themselves; sliding ones are a fault.
11. **Every frame counts, the recovery and every prop included** (arrow at any scale above 0). Corpse: check shoulders, pelvis,
    heels, weapon and cloth for contact with the floor one by one.
12. Standing as first and last pose applies to one-shots only; walk and run are loops.

## Texture, LODs, install

13. **`opus_wave/check_glb.py <glb>`** after every export: normals, weights, doubled faces, loose fragments. No FAIL may stay.
14. **`opus_wave/see_through.py`** replaces the copies in the projects: one-shots at seven moments with the last frame, loops at
    two; a lining lying on its outer cloth no longer counts. Give it one LOD and a few clips per run and start those side by
    side. Then look at the worst place in a culled close-up.
15. **Colour masks:** never resize an RGBA mask whose alpha is 0, the colours vanish. `claude_shared/region_variants.py`
    `write_mask()`, then reopen the file and print the coverage per channel.
16. **Projection paint:** print the share of texels that no view sees well (weight under .35) per material, show it on the
    posed mesh, and add an oblique view where a visible patch is weak. Shoulders and the inside of arms are the usual places.
17. **Skin:** keep 85 % of the raw fine detail on cheek, nose, temple and lower lid when grading.
18. New 2K layouts: `margin_px=4` for sparrow (8 texels between charts). A frozen layout stays as it is.
19. **Candidate in the game** with its proposed binding and its new attachments, not with the installed rows:
    `../mm7_m274_opus/scripts/candidate.sh`.
20. **All rows that use the model,** also in `assets_dev/engine/layers/rise_of_baa/actors.yml` (m312, m442) and Xeen.
    Before STOP B write under "For the lead: regression case": node name, clips with durations, strides, blow times.
21. Before STOP B show: weak-texel map, every tier, LOD0-3 forced, head turns, fight, comparison with the installed model.

## Machine

22. The memory guard on this PC can hold jobs back for minutes. Try `on_server.sh` first and give local jobs a time limit that
    starts with the job, not with the waiting. Collect the exit status of every background job.

## From the wave

- **Far sword** (goblin soldier): measure the drawn flat side per LOD and raise the count until 93 % is left; at 44 triangles only 35 % was, and the blade vanished.
- **Lining:** add the reversed twins after all reductions; the LOD tools weld and tear triangles that lie on each other. Skip faces already back to back.
- **Far LODs:** a triangle budget per garment and limb, free borders, spikes as three-sided cones; one collapse over everything eats hands, feet and plume.
- **Plates at the far LODs:** drop their inner shell before the collapse (the twins replace it), for shape and texture. With both shells the outer one tore open
  and shoulder plate and greaves showed black patches (`mm7_m246_opus/scripts/openness.py`, `inner()`).
- **Far feet:** weight the foot and build the sole as a wall from the boot's own lower outline (`feet_far.py`); a free sole left the toe open like a mouth.
- **Far textures:** read only the same part. Leave hidden faces out on hair or plume only; on plates that test also drops visible faces (`transfer_far.py`).
- After every far-LOD change look at **all** parts of LOD2 and LOD3 enlarged in the game: a fix for the plume had broken the shoulder, and no gate saw it.
- **Blender crashes while drawing on this PC** (23 December, driver fault since the last boot, Vulkan): start it with `--gpu-backend opengl` or use the server. Check that pictures are really new: the exit code can be 0.
- **Far belts, rings, claws and feathers** (lizardman): do not collapse them, build them from chosen rings of the LOD0 vertices, each closed, with its own UV group. The belt
  stays one band in its own colour and see-through fell from .9 to .07 % (`mm8_lizardman_peasant_opus/scripts/build_far.py`, `structured()`).
- **Thin closed pieces** (feathers, cones): decide the facing once per piece from its volume; decided per triangle, some faces end up inside out and make new holes.
- **Far fingers and toes:** protect the skin next to each claw, or the finger collapses and the claw floats. The weights fight each other: build four variants and compare pictures.
- **Own UVs and textures for the far LODs** (ragged human): after a hard collapse the old UVs point at paint meant for another place (LOD3: 22 % of the hair, 6 % of the face: light
  triangles, a second hairline, black specks). Unwrap LOD2-3 anew and read every texel from the nearest visible LOD0 point of the same part that faces the same way
  (`mm8_m620_opus/scripts/far_maps.py`, `uv_gate.py` measures the fault).
- **Dark dashes on a coarse garment** are the layer below showing through: move waistband, cord and skin under it 1 to 3 cm inwards before the collapse, fading out towards the visible edge.
- **Lining twins at the far LODs:** the triangle limit decides the see-through value. Rather take 100 triangles from hair, limbs and trousers than cut the twins (LOD2 163-251 -> 80-87 per million).
- **Black slits in cloth, in Blender only** (sorcerer): the coarse lining stood out through the fold troughs. The game culls those back faces, but Cycles lets them cast
  shadows and the occlusion bake keeps them as dark streaks. Pull the lining in (`mm7_m274_opus/scripts/lining_in.py`), then bake.
- **Far head:** the shared LOD unwrap sizes a texture by surface, so the LOD3 head got 64 px and lost its eyes; give it 256 (`unwrap_far.py`). Weight the front of the
  face up to under the hairline and out to the ears, or a gap opens there, and never leave the dark eye sockets out of the colour transfer: they then read the brows.
- **Dark dashes and tears in a running or falling robe at LOD1-3** (sorcerer): the builder reduces cloth in the rest pose only, so the rows at hip and knee vanish and skirt, lining and inner robe
  bend apart. Sum the collapse error over poses of all clips (`mm7_m274_opus/scripts/posed.py`) and make each lining from the reduced outer cloth turned round, same vertices and weights, reading only its own
  part of the texture. LOD3 see-through fell from 1.0 to .13 %, in Death from 4.7 to .16 %. `dash.py` finds the marks against LOD0 (the see-through check misses a lining that shows). Where LOD1 keeps LOD0's
  texture, hold the UV cuts as edges.
- **Far robes:** first a free reduction to about 1.4 times the budget, which takes the folds out, then the real one with held borders (`build_far.py`, `FAR`). Held borders
  alone eat the budget and tear the arms. Search sleeve and lining budgets as a pair for the least lining outside the sleeve (`work/nick.py`).
- **Frills and collars** (dwarf woman): sew the foot of a frill to the cloth it sits on, with the weights of the nearest point of that cloth (`mm7_m312_opus/scripts/rig.py`, `Frill`), and sink it
  2 mm further under the edge. Plain trunk weights let tabs through the edge as soon as a collar bone moves. Where the frill lies on skin, keep the skin's weights instead.
- **Brows in a hair region:** full hair dye looks like a painted strip on blonde and lilac tiers. Take the painted hairs to the skin's hue, darken them by a fifth and give the region mask only
  about 0.4 there, with soft ends (`compose.py`, `brow`).
- **Corkscrew curls** at LOD2 and LOD3: any collapse leaves shards; build each as a tapered tube from its own outer vertices (`build_far.py`, `tubes()`), and leave out only the insides of
  mouth, nose and lids when dropping hidden skin.
- **Console tours on a loaded PC:** at 3 FPS `text` steps failed with "requires active SDL text input" (cause not found). Use the tour's `console:` step instead of `text` and Return (`mm7_m312_opus/scripts/ingame.py`).
- **Relief missing on one side after a bake** (lich): a sculpt kept for one side only has to be mirrored before it is baked for the other; unmirrored, the rays miss it and the map comes out flat,
  without any error. Look at the normal map of both sides before painting.
- **Two opposite faces in exactly the same place** lose one of the two in ray tests and in Cycles. Offset lining twins and dark closing discs by .7 to 1.6 mm (`mm6_lch_opus/scripts/line.py`, `roots.py`).
- **Skull, teeth, neck and leg bones at LOD2 and LOD3:** no collapse keeps them closed. Lay them by hand from LOD0 vertices: two tooth strips on a smooth arch, a dark sheet 1 cm behind them, closed
  bars for neck and bones, the LOD3 bones a third thicker than real (`mm6_lch_opus/scripts/far_parts.py`, `line.py`).
- **Falling bodies:** set the root on every frame from the lowest body point, let the knees land before the hips, and cap the kick of the shins; else the figure hangs on its toe tips (`mm6_lch_opus/scripts/clips.py`, `fall()`).
- **Look at the raised arm on LOD3** (lich): the inner shells dropped for the budget also close the arm holes; without them grass shows through the trunk. 21 triangles of dark niche took see-through
  from .33 to .18 % (`mm6_lch_opus/review/lod_fix_before_after.png`; `froz.py` there films one frozen frame per LOD, front, side and back at once).
- **Xeen's `actors.yml` has YAML aliases** (`animation: *id037`): changing one row changes every row that points at it, and a text diff does not show it. Xeen Lich E, on another model, lost its run clip
  this way. Compare the parsed rows with the backup (`mm6_lch_opus/scripts/alias_check.py`) and run `--headless-validate-actor-models --all-worlds` before and after.
- **Black dashes on a skirt that bends** (Cleric of the Moon, Death): look at LOD1 first. The shared builder reduces cloth, lining and inner floor apart, with other vertices and weights, and they drift
  apart in motion though they lie right at rest. Give LOD1 those three from LOD0 (about 450 triangles) or turn the reduced cloth over as lining (`mm7_m170_opus/scripts/lining_fit.py`).
- **A fault in one frame of a clip:** write that frame into the Standing clip of a test GLB, film it in the game per forced LOD and with parts hidden (`mm7_m170_opus/work/dash/froz.py`). Every shot is then the
  same picture, and one compares pixels instead of guessing from a fall.
- **Hanging cloth that folds like a board:** widen the weights along the bone chain, then fit the best four bones per vertex over all clip frames; just cutting to four brings the fold back
  (`mm7_m170_opus/scripts/banner_curve.py`).
- **Dark ragged hem at LOD1 only** (dwarf woman): no tear, but the reduced hem vertices took the lining's normals. Same cure as for the tears: skirt, lining and apron of LOD1 from LOD0 (`mm7_m312_opus/scripts/layers1.py`).
  When measuring far LODs with `dash.py`, label triangles by the parts their corners share (`UNTUCKED=`); by nearest surface a coarse bodice counts as the apron under it.
- **Look at the far LODs from behind too** (goblin soldier): the back of the belt was torn at LOD2 and LOD3, at rest as well, and no gate and no front view showed it. Build belt and
  strap from rows of LOD0 vertices, give them a back, and move the cloth below 5 to 9 mm in (`mm7_m246_opus/scripts/straps_far.py`, `tuck.py`; `bend.py` finds it).
- **Beard at play distance** (goblin woman): cheek hollow, jaw and upper lip looked right close up and ran together to stubble at ten steps. Judge a face also as a crop of the normal game shot. Cure: take only the slow part
  of the paint's shadow and brown hue most of the way back to the skin's middle tone, blurred over a map round the head so that UV seams do not show; lips, lids and brows stay (`mm7_m442_opus/scripts/compose.py`, `even_face`).
- **Ragged edge of an open garment at LOD2-3:** the edge of the LOD0 cloth was turned in by 2 cm, and the collapse mixed inside and outside. Take the turned-in strip off first, lay the open edge on the border's outer line, leave
  the border to the texture; sew trouser legs to the top ring of the cuffs (`mm7_m442_opus/scripts/far_geo.py`, `trim_line`, `skirt`). The lining twins then need their share again (LOD3 holes 4,789 with 79 twins, 2,735 with 151).
- **Game runs that end at once with "Permission denied"**: someone links the game at that moment. Wait for the new binary and repeat.
- **Two skirts, one over the other, at LOD2 and LOD3** (dark elf woman): collapsed one by one they cut through each other in the attack (grey patches in the blue). Pushing the inner one in only trades grey for
  holes. Build both from chosen rings and columns of LOD0, at the same heights, and close them below with LOD0's own shelf (hidden behind the inner one), or one looks up between them (see-through times three). LOD1 takes all skirt
  layers unchanged from LOD0; add them to its `_Shadow` mesh too (`mm8_m428_opus/scripts/build_far.py` `cloth()` and `shelf()`, `lod1_lining.py`; `layers.sh` shows the levels side by side in bent poses).
- **Dark triangles and nicks on a far LOD are mostly normals, not colour:** the collapse keeps LOD0's vertex normals (lid, side of a lock, turned-in rim). Compute them anew from the coarse surface, let an outer face
  and its turned-round twin never share a vertex, and flatten the normal map where the bake looked into a rim or under the chin (`build_far.py` `own_normals()`, `apart()`; `far_chin.py`).
- **Film the far LODs in motion** (dwarven soldier): `see_through.py` reported .15 % and missed slits under the boot rims, open ankles and rags coming through the mail. Films of Running and Death per LOD
  showed all three (`mm7_m190_opus/scripts/film.sh`, `lod=2 clip=Running:2-12`). Cure: push the hidden rings 1 to 2 cm into their neighbour before the build (`far.py`).
- **Dark line across a turned face:** two dark spots of the paint (inner eye corner, groove beside the nose wing) with the nose hiding what lies between. Do not guess: shoot one frozen head again with edge
  darkening, normal map, occlusion and base colour off, one at a time (`mm7_m190_opus/scripts/compose.py`, `crease`). `openyamm_edge_darkening` in the material's extras lowers the engine's dark contour (default .65) on a face.
- **LOD1 body from the shared builder:** 30 to 79 % of the triangles on belt, bracers and rims had averaged normals. Give each corner LOD0's normal from its place in the atlas (`far.py`, `body1()`). The builder stores eight
  weights per vertex (`WEIGHTS_1`): keep the four largest and divide by their sum, or the game refuses the model ("joint weights must sum to one") and draws nothing.
- **Hair per tier needs its own mask** (vampire townswoman): head as a second material with its own region mask and ramps; hair 1, brows about .4, lashes near 0, skin and embroidery 0
  (`mm8_m464_opus/scripts/compose.py`, `face_paint.py`). Paint the strands as noise averaged along the flow lines of the locks, no strand narrower than three texels: finer ones turn to flecks.
- **A hair-thin dark scratch may be no paint:** one triangle was turned over under the eye. List the faces whose normal points against their vertex normals before repainting; two vertices moved by .7 mm cured it.
- **Black dashes in thin brows at LOD3, in the game only:** the cook halves LOD3 maps to 256 and sharpens every map it halves. Deliver the LOD3 head map at 256, and make the front of the far face one flat chart
  read by rays from the front, so no seam and no lid rim lands in eye, nose or mouth (`far_maps.py`, `whole_face()`).
- **Studs and buttons on a coarser boot sink in half:** set each on the point with the same UV and raise it until no facet ridge shows through (`lods.py`, `lift()`).
- **Angry face:** at play distance the brows decide the mood. Lift the painted hairs off the skin (what they darken, per channel), heal the skin under them and lay the same hairs along a flatter,
  thinner line; no new paint and no UV change (`mm6_arc1_opus/scripts/compose.py`, `soften()`; `face_map.py` shows the painted face flat with a millimetre grid).
- **Thin locks over a forehead** look like drips of blood when they are narrow, upright and lighter than the fringe. Wide root, slanted beside a big point, as dark as its tip.
- **Side view in the game:** a hostile or immobile monster turns to the party, so films "from the side" showed the front. `evt.FaceActorTo` after `evt.PlayActorClip` holds the facing (`ingame.py --clip Attack --side 90`);
  only this view showed the hole under the raised arm on LOD2 and LOD3.
- **Dark hems, slits and dents at LOD1 only** (dark elf man): the shared builder welds a cloth, its cut edge and its lining into one sheet, and the score does not show it (1.7 % outline error). Force LOD1 in
  the game. Cure without LOD0 layers: join only vertices that face the same way, keep belt and lapels whole, take LOD0's normals at the same UV, then put the borders of the sheets back on common points
  while the visible cloth keeps its place (`mm8_m424_opus/scripts/build_lod1.py`, `lod1_normals.py`, `stitch_lod1.py`).
- **Line or pale band where the hair starts** (dark elf man): a hair sheet's open edge is tucked under the skin, so the line one sees lies about 5 mm above it. Tint the skin with a **signed** distance: fully
  above the open edge, ending just below it, and let short single hairs of random length start there. Tinted alike on both sides it becomes a pale band, with regular streaks a comb (`compose.py`, `hairline()`).
- **Belt and lapels at LOD3** come out scalloped after any collapse. Leave them whole and take the triangles from trousers, shirt and lining that lies on other cloth below the chest; higher up the lining is
  needed (see-through .15 instead of .13 %). A pocket left out at LOD3 leaves its baked shade on the trousers: keep that cloth out of the texture transfer (`build_far.py`, `line.py`, `transfer_far.py`).
- **Blank eyes at LOD3** (dwarf woman): the shared far unwrap shares texels by surface, so both eyes had 33 texels and iris and pupil averaged to pale grey. Lay the eyeballs out three times larger and give the
  LOD3 head 256 px (`mm7_m312_opus/scripts/unwrap_far.py`). Look at the head at every LOD in every look. One changed clip goes into the finished GLB with `put_clip.py` there, without new LODs.
- **Limbs get thinner on a reduced LOD2 or LOD3** (dark elf man): a collapse that keeps LOD0's points cuts every corner, so sleeves, boots and trousers lose width and the outline fails before the look does. After the
  collapse move each part's vertices onto LOD0's outer surface of the same part (least squares over sample points, held by the edges, at most 30 mm; a point shared by two parts takes the mean, soles stay on the floor),
  then lift the layers as before: `mm8_m424_opus/scripts/reduce/fit.py` (`fit()`), used in `red_line.py` beside it (`FIT`). A third fewer triangles at the same outline error. Not for LOD1 (it keeps LOD0's UVs, so the
  texture slides, and the fit takes linings for cloth) and not for shadow meshes (unfitted ones stay inside the body).
- **Can LOD0 lose triangles at all? Test the limit first** (goblin soldier): `mm7_m246_opus/scripts/reduce/limit_test.sh <project folder> <model.glb>` lets the whole LOD0 collapse, but no point of the old surface may move, turn its
  shading or slide its texture further than 1 mm / 10 degrees (not seen close up), then 2 mm / 15 degrees (seen). Under 10 % in both: keep LOD0 byte for byte and spend the time on LOD1 to LOD3 and the shadows (goblin: 1 and 2 %).
  A collapse judged by its summed error looked right at 500 px and had lost a knob and smeared plate rims at 1,400 px: judge LOD0 on close-ups only (`close.py` there, camera on one body part, old beside new).
- **`render lod N` forces the colour level only.** The shadow level goes by shadow-map texels, so film a shadow LOD with a test copy that has it in all four slots (`mm7_m246_opus/scripts/reduce/one_shadow.py`, `ground.py`).
- **Vertices that nobody sees** (lich, 15,961 for 11,851 triangles): the shadow meshes of an opaque model need only position and weights, so doubles that exist for UV or normal alone can be merged
  (`mm6_lch_opus/scripts/reduce/write_lod.py --merge-shadows`; not for cut-out materials, their shadow reads the UV). At LOD0 normal splits under 25 degrees can go as well (`--weld 25`, 1,751 vertices, nothing
  visible at 1,400 px); at 90 degrees edges turn soft.
- **Dark or pale patches on a reduced cloth, up to LOD0:** a vertex kept from the bottom of a fold brings its dark normal to a triangle that is now three times larger. Fit the normals of the reduced level so that
  their blend over the new triangles comes closest to LOD0's shading (least squares per part, seconds per level): `mm7_m170_opus/scripts/reduce/fit_normals.py <config> <LOD0 glb> <in> <out> <level>`. Shading error on LOD2: tunic
  22 -> 16, headband 20 -> 4, claws 26 -> 8 degrees; with 41 % fewer triangles the new LOD2 was closer to LOD1 than the old one. Parts that kept all triangles keep their normals.
- **Almost black boot tops on LOD2 and LOD3** (lich; the game film's numbers passed, only the enlarged boots showed it): the bake names a far triangle after its first corner, and at the rim that point also
  belongs to the black plug in the shaft; other triangles read the inside of the cuff or the shaft hidden under it, and corners kept inward normals. Cure in `mm6_lch_opus/scripts/`: LOD0 faces that nobody sees
  are no source (`reduce/seen0.py` measures the visible share per face, `transfer_far.py` key `seen`), rim triangles are baked a second time as cuff (`shared`), cuff corners get normals of the outer side
  (`build_far.py`, `facing`). Boots at LOD3 went from 33.2 to 37.0 of 255, installed 37.1 (`reduce/boots.py`, `boots_ref.py`). Look for it under every cuff, sleeve and collar that closes with a plug.
- **A part vanishes from LOD2 or LOD3** (pirate's collar): `drop_inverted_parts` removes closed parts with negative volume, and a thin double-sided part can turn negative when it is reduced. Reduce only its
  visible side (`shown()` in `mm8_m412_opus/scripts/build_far.py`). **Dark far blade** (his cutlass): normals averaged over the edge of a thin blade; compute them anew with a split angle (`reduce/sword_normals.py`, 65 degrees).
