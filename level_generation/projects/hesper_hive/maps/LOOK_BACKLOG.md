# D08-D14 look backlog (starting kit for lane V-DL)

Written 2026-11-26 by the V-DL prep agent (no builds, no game runs). Judged by eye on the VD3 sheets
(`output/hesper_hive/review/calibration/vd3-d08.jpg` ... `vd3-d14.jpg`, D09 `vd1-d09.jpg`) and on every tour view of
the installed builds (`output/hesper_hive/KD/views/vd3d08-2`, `vd3d10-4`, `vd3d11-3`, `vd3d12-2`, `vd3d13-3`,
`vd3d14-2`). Nothing here is built or installed; every fix is a proposal for V-DL to build, bake and judge.

Rules that bind every fix below: MAP1_PLAN.md and MAP2_PLAN.md, above all **"Tiling and seams"** (whole tiles on the
wall grid, special pieces on the grid and shown whole, joins on structural lines, phase continuous; `tests/seams_blv.py`
plus close-ups judged by eye), CALIBRATION.md's "do not darken with fog", the Hesper heavy slots, and "Windowed load
after every model install".

**Paint-overs** (the capture repainted toward its painting, same camera and geometry, only what this engine can draw):
`output/hesper_hive/V-DL/paintover/<view>.png`, overview `paintover/sheet.jpg` (capture | paint-over), brief
`paintover/BRIEF.md`, per-view pairs `paintover/check_<view>.jpg`. Ten views: d12_court, d12_bridge, d10_coil_well,
d14_nexus, d08_smelting, d13_corridor, d10_chitin_ramp, d10_storm_crown, d14_seam, d08_anvil. They are build targets
for V-DL's review sheets (painting | paint-over | capture), not new concept art.

Cost tags: **[gen]** a change in a dungeon's `gen.py` (or tour.yml) only; **[kit]** `maps/kit.py` / `common.py` (every
dungeon rebuilds, rerun all seven seam checks); **[data]** a binding or liquid row in the world data (no new art);
**[art-tex]** a new face texture (Codex, V-T's `hh_tex.py` pipeline); **[art-model]** a new or repainted GLB
(Meshy credits or a Blender job); **[engine]** C++ or `assets_dev` work.

Two facts that shape the fixes:
- Room `ambient` is **darkness** (KD2): 0 bright to 31 dark, default 16. Raise it to darken a room.
- The BLV outline budget is tight (D13's corridor ribs are "one bar each: the BLV's 7000-outline budget"). Shapes that
  must curve (ribs, horns, roots) are cheaper as GLB decorations, which cost no BLV outlines; `hangs: true` exists for
  hanging ones (D10's Ward heart).

## Ranked list (impact on how the dungeon reads)

| # | Where | What is wrong | Fix | Cost | Paint-over |
| --- | --- | --- | --- | --- | --- |
| 1 | all, worst in D12, D13, D14, D08 | Ceilings: every painting has pale **curved** bone ribs over a dark red membrane vault; the captures have flat straight beams in `hh_bone` / `hh_bonegld`, whose busy diagonal weave reads as gold-striped planks (D12 court, D10 ramps, D08 smelting, D13 corridor) | A: ribs and rib beams in `hh_ivory` (smooth, V-T's) instead of BONE/GILT; B: ribs as **arcs of 4-6 sloped beam segments** (a new `kit.arch_beams`) where the outline budget allows; C: a thin curved rib GLB where it does not | A [kit]+[gen], B [kit], C [art-model] | d13_corridor, d12_court, d10_chitin_ramp, d08_smelting |
| 2 | D12, D13, D14 (and D08 halls) | Flat **bright red rectangular slabs**: `hh_skin` (SKIN, the membrane) as `panel_alt` and FLESH panels 600-1600 tall, lit full; they read as red paper, not membrane between chitin | SKIN out of every large panel (`panel_alt=CALM`, SKIN only in banners under 256 wide); panels framed narrower with chitin pointed heads; darker rooms (ambient +4); new `hh_flesh_veined` for the panels (draft made) | [gen]; [art-tex] optional | d14_nexus, d12_court, d08_anvil |
| 3 | D12 court | **Thrones** read as spikes in red slabs, not thrones | `throne()`: the red slab behind each throne gone (back wall dark chitin), each throne flanked by two curved horn GLBs (`hh_crown_spikes` mirrored, a new binding row at about height 700) instead of `horn()` cones; a horn crest; two `hh_fire_bowl_bright` on the dais | [gen]+[data] | d12_court |
| 4 | D12 bridge | **No lava** either side: the chasm floor is 512 under the deck, invisible from the bridge; plain red walls | Raise `room:bridge` floor -512 -> -96 (lava 96 under the deck), the `CRUST` band to the lava line, walls `BASALT`/`CHITIN` with girder ribs (no CALM/SKIN bays), curved tusks (`hh_crown_spikes`) on the deck edges, crusted lava (#6) | [gen]+[data] | d12_bridge |
| 5 | D10 coil well | Pale green-grey alloy everywhere, too bright (mean 50 vs 36), the coil a stack of pale boxes | Coil drums `IRON` (`hh_wariron`) not `ALLOY`; the well's 1024 `ALLOY` band -> `ALOVG` + `IRON` courses; ambient 28 -> 31; more green: a COILTR band under every platter; two `hh_crown_spikes` pairs as curved horn struts at 2,400-3,280 | [gen] | d10_coil_well |
| 6 | D08, D12, D13, D14, D09 lava | Lava reads as an even orange swirl (stock `lavatyl` look) instead of the paintings' black crust plates with molten cracks | `lava_hesper_dungeon` in `art/liquids_hesper.yml` gains `scale` and `crust` as `ichor_hesper` has (start `scale: 0.4, crust: 0.45`) | [data] | d12_bridge, d14_seam, d08_smelting |
| 7 | all | **Candy-striped tusks**: `kit.horn()` repeats `hh_horn` (ivory-to-black in horizontal bands) up short tusks, so every tusk is a barber pole (D08 smelting, D12 bridge, D14 fens and causeway, D13 parapets) | `horn()` lays `hh_horn` once per tusk (v scale = height / 256, the picture running on from the lower block into the upper, as `pier_surfaces` does), or `hh_ivory`; curved GLB horns where the painting curves them | [kit] | d08_smelting, d12_bridge |
| 8 | D14 nexus | Three bright red slabs and a red cube (the glow sac) round a rib; nothing of the painting's root trunks, rib-framed gate or egg-sac niches | SKIN panels out (#2); the eight FLESH octagon pillars dressed as roots (new root-trunk GLB) or at least `FLESH` -> CALM with ICHOR seeps; `glow_sacs()` places an egg-sac decoration (`hh_brood_eggsac.glb`, new binding `hh_glow_sac`, `hangs: true`) instead of the 56 SKIN cube; root-gate wall framed by two `hh_rib_arch`-style ribs | [gen]+[data]; root GLB [art-model] | d14_nexus |
| 9 | D13 corridors | Bright flat SKIN ceiling, flesh floor noise, ribs only every 512 as thin bars | Corridor ceiling CALM, floor OBSIDIAN (or `hh_obsidian_ember`), ribs per #1, a small red lamp per pier (the `hh_glow_sac` decoration of #8 hung on the pier front + a red light, radius 240; not a cut of `hh_spirevn`, whose 128x256 module would show part tiles on a 96 pier) | [gen]+[data] | d13_corridor |
| 10 | D10 chitin ramp | Gold-weave beams, flat walls, nothing of the painting's ribs, horns or the coil beyond | `ramp_beams()` in IVORY as segmented arcs (#1B); parapet horns `hh_crown_spikes` (small binding) not `horn()` cones; fire bowls at the far end of each hive ramp | [gen]+[data] | d10_chitin_ramp |
| 11 | D08 smelting floor | Crucibles are tilted boxes, pours are two full-height orange posts, the corner lanterns read as grey blocks | Crucibles as horned iron bowls (`FORGEIR` 8-gon, `top_size` wider than the foot, a CRUST/molten top, four small horns) on chains, or a new hanging-crucible GLB; one crucible tipped and pouring (the painting has one stream), the other upright, so the two 600-high pours stop reading as a pair of orange posts; lantern glass `COILTR` (green glow) instead of `GRATE`, or a green variant of `hh_horn_lantern` | [gen]; GLB [art-model] | d08_smelting |
| 12 | D08 anvil hall | Huge flat red CALM/FLESH panels; the Great Forge a small grille | Forge mouth framed by two curved horn GLBs, the grille raised to two whole 256 courses more with a round head (stepped bars), panels per #2; hammers on chains (IRON platforms) either side; green floor grates down the two trenches (`GRATE` levels lit green) | [gen]+[data] | d08_anvil |
| 13 | D12 Mraal's pit | The tour camera stands against a full-height block of `hh_bonegld` at the head of the west flight; the view says nothing | First find the block in `rooms.yml` (it rises above the ledge, so if it is the flight's `sides` or a rail post block it is a geometry fault, not only a camera fault); then the camera on the north ledge's middle, e.g. `[816, 4820, -384]`, yaw -1.5708, pitch -0.28 (painting d12_c looks across the pit at the far ledge) | [gen] tour.yml | (camera first) |
| 14 | D10 storm crown | Floor plain; the Ward cage pale bone on a pink base | Four glowing COILTR rings flush in the floor (12-gon annuli as 4-high platforms or `levels` with COILTR edges), crown floor OBSIDIAN between DRESSED; cage: repaint `hh_ward_cage` (hh_kit_claude) darker (aged ivory, dark red flesh, basalt base); rim horns as `hh_crown_spikes` | [gen]; cage [art-model] (repaint, no Meshy) | d10_storm_crown |
| 15 | D14 seam hall | A flat panelled wall, a plain lava strip; the painting is a rock vault with lava cracks | `seeps()` along the seam walls wider and irregular (16 -> 16/32 alternating, offset off the panel grid but on the 128 grid), DRESSED panels out for BASALT/CHITIN, the shoring girders as raking struts (sloped beams), crusted lava (#6), ceiling level with a raised chitin ridge | [gen] | d14_seam |
| 16 | D13 shell crack | The sky opening is the whole room rectangle (reads as a flat ceiling); the "fall" is a stretched ichor pane with huge black cells | Ceiling level outline jagged and smaller (an irregular 9-12-gon), broken chitin/horn shards round its rim (`hh_crown_spikes`, `hh_chitin_growth` hung or on ledges); the fall pane LAVA with `flow: 'down'` at native scale (as D08's pour), 512 wide, two horns flanking; camera pitched up enough to include the eclipse | [gen] | none |
| 17 | D13 bio-forge | A riveted iron box over a flesh table; the painting's hanging horned crucible fed by roots is missing | New GLB `hh_bioforge_crucible` (horned crucible hanging on three flesh roots, molten mouth) over the altar; the altar a ring of CRUST with a lava rim | [art-model]+[gen] | none |
| 18 | D11 cradle hall | Camera stands inside the first cradle (mean 55, pale horns fill the frame) | Camera at the cradle stair's foot on the hall's centre line, about 700 from the first cradle, pitch -0.1; the cradles' horns are V-P's model paint (too pale): regrade darker | tour.yml; cradle [art-model] repaint | none |
| 19 | D11 portal dais | Camera at the stair foot sees only the riser blocks (DRESSED courses read as a wall) | Camera back into the yard (y ~3600), pitch 0.1; stair treads with a HORN/GIRDER nosing strip so steps read; lava runnels along the stair's sides as in the yard | tour.yml + [gen] | none |
| 20 | D14 throne | Reads, but the horns are straight cones and the walls tall flat FLESH | Arena tusks -> `hh_crown_spikes`; FLESH panels per #2; the lava falls (already there) wider with a crust edge | [gen]+[data] | none |
| 21 | D14 fens, basin, heartroot, taproot descent | Bright flat red ceilings and walls (SKIN/FLESH), candy tusks on the fen bridge | #2 and #7; ceilings CALM | [gen] | none |
| 22 | D08 capacitor bay | The arcs are white-blue; the column's cells are flat lime blobs | Green beam effect (world-scoped or engine library); the column's emissive glass is V-C2b's model | [engine]; model V-C2b | none |
| 23 | D09 Roost, Warrens, Falls | Older build (vd1d09-30, 03:02 kit): bone-striped columns block the Roost, the Falls' walls `hh_lavacrt` read as red brick, the falls are flat strips | Columns RO/RB not RBONE; RC (crust) only at the foot band; the falls LAVA `flow: 'down'` with crust edges; then the kit-wide fixes #1, #6, #7. V-D1's paint-overs stand as targets: `output/hesper_hive/VD1/paint/d09/{04-painting_roost,08-painting_warrens,13-painting_falls}.png` | [gen] | V-D1's |
| 24 | D11 dead gate | After the collapse the green vortex still turns behind the heap (dead-gate shots 17-20) | Check D11's PLAN.md: if the dead arch is the Hold's door, give its leaf a dead frame (dark `hh_portal`), else hide it with the gate | [gen] (+ a frame [art-tex]) | none |

## Per dungeon

### D12 Forsaken Palace (the worst gap after D14)

1. **Court of Horns, thrones** (#3). `throne(c, tall)` builds a gilt base, chitin seat, a 256-wide chitin back in two
   courses, a SKIN cushion strip and two `horn()` cones 768+224 high: from the court they read as two spikes beside a
   red slab, and behind each throne `hive_bays(ct, ..., panel=CALM, **gilt)` puts a bright panel. Fix in `form()`:
   the court's back wall (edge 2) gets `panels=False` or CHITIN panels only, and `throne()` drops its two cones for two
   curved horn decorations in `objects()` (a binding `hh_throne_horn` = `hh_crown_spikes.glb` at height ~700,
   `yaw: facing`, mirrored by facing 90/270, no collision or model collision clear of the dais walk), keeping the
   block-built seat and back. Crest: one more small spike decoration. Expected: the court reads as d12_a's three horn
   thrones; the strongest single change in D12.
2. **Court windows** (#2, new art): `window_wall()` lays a 160 x 672 LAVA panel behind gilt bars. Paintings' windows
   are tall pointed lancets. Use the draft `hh_lancet_lava` (256x512 picture, `fit=True`) on a 384 x 768 face (uniform
   1.5: three by six chitin modules of 128, so its edges fall on the wall grid; the chitin courses run on round it),
   the bars kept as two thin `GILT` -> `hh_ivory` posts in front; the SKIN banners between become `hh_membrane_banner`
   or `hh_war_banner` decorations against the wall (the GLB is gilt-and-red, exactly d12_a's banners). Keep the
   lava lights (`arch_*`). Expected: the walls read gothic and lava-lit instead of red slabs.
3. **Star** (orchestrator note): the rays exist; add the painting's gold ring (a 48-wide GILT/ivory annulus at r ~900,
   flush, 12 or 24 segments) and the floor `hh_obsidian_ember` (draft) or plain OBSIDIAN outside it. Ray tops are
   HORN (striped): use `hh_ivory` or `hh_bonegld`.
4. **Ceiling**: `rib_vault(ct, ..., surface=GILT)` -> IVORY (#1A); the membrane oculus stays.
5. **Bridge of Fangs** (#4): `room('bridge', ..., -512, 768, 'chasm')` -> floor -96 (check the flights from the
   chasm: they become 96-high steps or go; the playtest's chasm route must still pass); theme `chasm` bands
   `(192, CRUST), (448, DRESSED)` -> one CRUST course at the lava line then BASALT/CHITIN; `hive_bays(br, ...,
   panel=CALM)` -> CHITIN plates with GIRDER ribs (no membrane panels); `bridge_tusks` (GILT `horn()`) -> curved
   tusk decorations every 256 along both deck edges; beams GILT -> IVORY. The lava lights at height 32 stay.
6. **Pit camera** (#13), then judge the pit.
7. Petitions, portico, banquet, guard hall: the same SKIN `panel_alt` slabs; swap per #2.

### D14 Brood Throne

1. **Root Nexus** (#8; orchestrator's "rib around a red cube"): `glow_sacs()` draws each sac light's source as a
   56-cube `beams` entry in SKIN; replace by an egg-sac decoration (new indoor binding `hh_glow_sac` on
   `hh_brood_eggsac.glb`, about 130 high, `hangs: true`) and drop the beam; the HORN `ribs('nexus', 'y', 5)` become
   IVORY arcs (#1). The nexus theme is `flesh` (`wall CALM`, `ceiling SKIN`, panels SKIN/FLESH): ceiling -> CALM,
   panels CALM / `hh_flesh_veined`. The eight FLESH pillars (`add('nexus', 'pillars', ...)`): the painting's twisted
   root trunks need a GLB (`hh_root_trunk`, [art-model]) set over each pillar; until then CALM pillars with ICHOR
   seeps. Expected: the second-worst view of the slice becomes d14_b's root hall.
2. **Seam Hall** (#15), **throne** (#20), **fens/basin/heartroot/taproot** (#21): the `per_theme` table carries the
   SKIN slabs: `breach` (SKIN), `rootrock`/`tar` (`panel_alt=SKIN`), `flesh` (`panel=SKIN`) -> CALM or
   `hh_flesh_veined`; theme ceilings SKIN/FLESH -> CALM.
3. The fen bridge's tusks are `horn()` (striped): #7, or curved tusk decorations.

### D10 Storm Spire

1. **Coil Well** (#5; orchestrator note). `coil_well()`: drums `own(ALLOY)` -> `own(IRON)` (`hh_wariron` is 256, the
   side is one tile: still one whole tile a side); upper drums keep ALOVG/BONE but BONE -> IVORY; the theme `well`
   band `(1024, ALLOY)` -> `(512, IRON), (512, ALOVG)` (whole 256 courses; the window-foot rule "every window's foot 160
   over a multiple of 256" holds); `ambient=28` -> 31; the four green `light:coil_*` radius up a step so the walls
   nearest the coil take the green. Horn struts: four `hh_crown_spikes` pairs on the drums at 2,400-3,280 (the beams
   there stay as their sockets). Camera: the painting looks up from farther back; a second camera from the w0 arch,
   `[-900, 0, 0]` yaw 0 pitch 0.45, is closer to d10_a's framing (add, do not replace).
2. **Chitin Ramp** (#10; orchestrator note "ribs and green-banded column"): the column beyond the window is the coil;
   it reads once the coil is darker with more bands (#5).
3. **Storm Crown** (#14; "green floor circles and red lightning"): rings flush in the floor; the red beam is
   `platform:beam3` (`hh_wardray`), fine. Lightning: the engine draws no bolts (V-T); white-blue `evt.Beam` strikes from
   high points to the four rim rods in live play are possible (D08's arcs prove `evt.Beam` indoors; tours freeze
   timers), green needs #22's effect.
4. **Relay room**: close to d10_b already (blue, pale); the red vein graft over the alloy walls is stronger than the
   painting's pure Ancient room: `ALOVG` on the diagonals -> plain ALLOY with one ALOVG bay.

### D08 Hellforge

1. **Smelting Floor** (#11, #7, #1): `arch_ribs(sm, ...)` (BONE) -> IVORY; the GIRDER crossbeams stay. The crucibles
   (`CRUCIBLES`, built in `rooms()`/`form()`): see #11. Corner lanterns: the `GRATE` 192 course -> `COILTR` (green,
   glowing) in whole 64 courses (three), lights recoloured green as the painting's.
2. **Anvil Hall** (#12): `forge += [...]` on edge 0: the LAVA face 768 x 640 -> 768 x 1024 with a stepped round head
   (three narrowing LAVA panels on the 64 courses), the IRON bars up to match, `horn([x, -10930], 640, 112)` -> two
   curved horn decorations; CALM/FLESH bays (`panel_alt=FLESH`) -> CALM with chitin frames.
3. **Capacitor Bay**: VD3's level camera works; the arcs and cells are #22.

### D13 Hive-Ship

1. **Hive Corridor** (#9; #1 with C: the corridor ribs are where the outline budget bites; a curved rib GLB costs no
   outlines). `theme:corridor` `ceiling SKIN` -> CALM, `floor FLESH_FLOOR` -> OBSIDIAN.
2. **Shell Crack** (#16), **Bio-forge** (#17).
3. **Reactor Heart**: the tour camera has the Hierarch in front of the orb; the orb (`platform:orb`, a CRUST 12-gon
   drum) and its cage (`mover:cage`, straight ribs) read as a drum in posts, the painting's horn cage curves round a
   molten sphere. Camera: down the west causeway, centred on the orb, the Hierarch off-axis (add a view). The cage's
   ribs are a mover (one piece): a curved version needs a GLB part ([art-model]); the orb's top could be a narrower
   second 12-gon (a faceted dome) at once [gen].
4. Galleries, bow hall, trophy hold: SKIN/FLESH slabs (#2).

### D11 Demon Gate

Closest to its paintings. Cameras first (#18, #19), then #24. The yard sky shows brown storm clouds where d11_a has the
eclipse: the sky follows the Ward III qbit (V-T's map rule), so the tour should set 120071 before the yard shots if
the review wants the eclipse.

### D09 Hellwyrm Roost

#23. Unchanged since 03:20 (old kit); rebuild on the current kit first, then judge against V-D1's paint-overs.

## New art the fixes need (briefs)

Sizes are logical texels = world units of one repeat (1 texel per unit; the masters 4x, 1024 px per 256), as V-T's
textures (`art/textures/INDEX.md`). Made by `art/tools/hh_tex.py` from a `specs.yml` entry (prompt, refs, tone, `mat`
rules), checked as 3x3 tiles of colour, relief and class maps (`output/hesper_hive/V-T/tiling/`), published by
`hh_faces.py` under a native key of at most ten bytes, and entered in `common.MODULE` / `ORGANIC` / `STRUCTURAL` /
`SPECIAL` before any wall uses it.

Drafted (Codex, **drafts only, not installed, not in specs.yml**; `output/hesper_hive/V-DL/tex_drafts/`):

| Name (key) | Size, kind | Tiling class | Brief | For |
| --- | --- | --- | --- | --- |
| `hh_lancet_lava` (`hh_lancet`) | 256x512 picture, `fit=True` | SPECIAL | a pointed gothic lancet window: molten lava light behind two thin ivory mullions and tracery, a narrow ivory frame, chitin plates (hh_chitin_panel) in the margins so it sits in a chitin wall; glowing class on the lava | D12 court windows (#2 of D12), D14 throne niches, D13 reactor arcades |
| `hh_obsidian_ember` (`hh_obsembr`) | 256x256 tile | MODULE (128, 128), the same lattice as `hh_obsgilt` | `hh_obsidian_gilt` with its gold lattice turned into thin glowing lava seams (stars -> glowing spots); glowing class on the seams. The exact route is V-T's procedural `hh_tex.py gilt` with an ember colour (lattice exact by construction); the Codex draft shows the look | the paintings' polished floors with glowing joints: D12 court and bridge ends, D13 reactor, D14 nexus/throne, D11 dais |
| `hh_flesh_veined` (`hh_fleshvn`) | 256x256 tile | ORGANIC | dark red scaled membrane (darker than hh_skin) with a few large branching dark-violet veins crossing all edges, low contrast; painted class with wet sheen | the large wall panels of D13/D14 (d13_d, d14_b), replacing SKIN |

Files: `hh_lancet_lava_draft.png` (1024x2048), `hh_obsidian_ember_draft.png`, `hh_flesh_veined_draft.png` (1024x1024),
the Codex returns `raw_*.png`, 3x3 checks `tile3x3_*.jpg`, overview `sheet.jpg`, prompts `prompt_*.txt`, runner
`run.sh` / `one.sh`. Judged by eye:
- `hh_obsidian_ember`: the 3x3 repeat runs on with no visible seam (the wrap-edge step is high only because lattice
  lines lie on the edges, as V-T found for its plates), but Codex returned 1254 px and redrew the lattice, so its
  registration to `hh_obsgilt`'s 128 period is not guaranteed, and every joint glows, which is busier than the
  paintings' faint seams. Make the real one procedurally (`hh_tex.py gilt` route, ember colour, glow on about half the
  joints); the draft shows the look.
- `hh_flesh_veined`: seamless, the right darkness and vein scale; the repeat is visible in 3x3 (a diagonal rhythm),
  so it suits panels up to about two repeats wide; a second pass should break the rhythm.
- `hh_lancet_lava`: the window reads well, but its chitin margin is a zigzag frame that does not continue
  `hh_chitpan`'s plates, so set into a chitin wall it would break the courses (a tiling fail). The real piece:
  the window alone as a cut-out (V-T's `cutout` kind) composited onto the exact 3x6-module crop of `hh_chitin_panel`
  it replaces (as V-T built the armoury lamp on its own alloy plate), lava a little darker and less saturated.

Not drafted (need a model or are cheap without art):

| Item | Kind | Brief | For |
| --- | --- | --- | --- |
| `hh_bone_rib` | GLB prop (Blender procedural sweep or Meshy) | one thin curved ivory rib, a half-ellipse 1:0.6, round section 40-56 across, `hh_ivory` texture; bindings per span (width = height x 1.66 for the ellipse) | D13 corridors, D10 ramps, D14 halls where the outline budget is tight (#1C) |
| `hh_root_trunk` | GLB prop (Meshy) | a twisted pillar of three or four dark red bark roots with glowing lava cracks, 1,000-1,300 high, flared foot | D14 nexus and taproot halls (#8) |
| `hh_bioforge_crucible` | GLB prop (Meshy) | a horned chitin crucible hung from three flesh roots, molten mouth glowing, 600 across | D13 bio-forge (#17) |
| hanging crucible | GLB prop (Meshy) or [gen] blocks | black iron cauldron ringed with horns, chain lugs, molten top | D08 smelting (#11) |
| `hh_ward_cage`, `hh_spawn_cradle` regrade | model repaint (texture grade, reinstall with tools/install_model.py and kc_apply where tiers apply) | darker aged ivory, dark red flesh, basalt base | D10 crown (#14), D11 cradles (#18) |
| green arc beam | [engine] effect | `arc_beam` in green-white, world-scoped if the effect table allows | D08 bay, D10 crown (#22) |
| sized bindings | [data] rows in `world/models/` | `hh_throne_horn`, curved tusk sizes of `hh_crown_spikes` (about 240, 450, 700), `hh_glow_sac`; indoor rows of `hh_rib_arch_*` if used indoors | #3, #4, #8, #10 |
| crusted dungeon lava | [data] `art/liquids_hesper.yml` | `lava_hesper_dungeon` + `scale`, `crust` | #6 |
