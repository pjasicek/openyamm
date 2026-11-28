# Hesper face textures (lane T)

BLV and BModel face textures for the hive dungeons (D01 Imp Crucible, D02 Kennels, D05 Hall of Sins), the outdoor
Kreegan buildings, and the Ancients' Derelict (D03). Made with Codex image generation in the MM6 Hive's style (its
x4 masters `hvwl3`, `hvflore`, `hvtrim*` ... as references), by `art/tools/hh_tex.py` over `specs.yml` (prompts,
references, tone, surface-material rules). Look: `sheets/family.png` (every texture 2x2 repeated); per texture
`sheets/check_<name>.png` after `hh_tex.py check`.

**Size = world units of one repeat** (one texel per unit, as MM6's textures): a 256-texture covers 256 units, about
2.5 m. Desktop draws the x4 masters (1024 px for 256), the same texel density as the shipped x4 tier.

## The family

| Name | Size | Kind | What | Where |
| --- | --- | --- | --- | --- |
| `hh_flesh_wall` | 256x256 | tile | raw-red flesh membrane with thick dark-violet arteries (MM6 Hive's veined wall) | hive walls, D01/D05 vaults, flesh grown over the Derelict |
| `hh_flesh_calm` | 256x256 | tile | calm dark oxblood membrane with soft striation and a few broad, low dark-violet veins (native key `hh_fleshcm`) | large flesh wall areas where `hh_flesh_wall` reads too busy |
| `hh_flesh_floor` | 256x256 | tile | trodden dark oxblood flesh and sinew | hive floors, pens |
| `hh_chitin_panel` | 256x256 | tile | purple-black chitin plates, 2x2 squares each cut into four triangles (the Hive's X panels) | walls, pillar bases, BModel hive shells |
| `hh_chitin_floor` | 256x256 | tile | polished violet-black chitin floor tiles in triangles (D05's nave floor) | ritual floors, walkways |
| `hh_chitin_girder` | 256x64 | tile | ribbed chitin girder band with triangular braces | trims, beams, door frames, ledges |
| `hh_basalt_rough` | 256x256 | tile | rough black basalt rock face | cave walls, ceilings, outdoor cliffs on BModels |
| `hh_basalt_dressed` | 256x256 | tile | dressed black basalt blocks in courses | ziggurat (Hall of Sins), crucible walls, stairs |
| `hh_obsidian_floor` | 256x256 | tile | glassy black obsidian slabs with violet depth | floors, altar daises |
| `hh_bone` | 256x256 | tile | fused ribs and long bones of beasts | kennels, cages, ossuary walls, rib arches |
| `hh_horn` | 128x256 | tile | ridged keratin, ivory top to black bottom | horn pillars, spikes (map once vertically: the ivory-to-black runs top to bottom) |
| `hh_lava_crust` | 256x256 | tile | black crust plates with glowing lava cracks | crucible floors, pit rims, vents (glows) |
| `hh_ember_grate` | 128x128 | tile | blackened iron lattice over glowing embers | floor grates, vent covers (glows) |
| `hh_scorched_iron` | 256x256 | tile | heat-blackened riveted iron plates | war plating, bolted doors, machinery |
| `hh_membrane` | 256x256 | tile | thin stretched red skin with capillaries | banners, sails, thin walls, the skin over a pit |
| `hh_door_jaw` | 256x256 | picture | closed jaw door: chitin leaves, bone teeth along the seam, flesh frame | D02's alpha pen, jaw gates (one picture per face) |
| `hh_door_iris` | 256x256 | picture | closed iris door: eight chitin blades in a flesh rim | iris doors (one picture per face) |
| `hh_alloy_wall` | 256x256 | tile | pale grey Ancient alloy wall panels | the Derelict's walls |
| `hh_alloy_floor` | 256x256 | tile | Ancient deck plates, one vent grille | the Derelict's floors |
| `hh_alloy_trim` | 256x64 | tile | alloy rail with a cold blue light strip | the Derelict's trims and ledges |
| `hh_alloy_light` | 128x256 | source picture | emergency light, vents and cast housing | supplies the fixture for the installed armoury lamp |
| `hh_armoury_lamp` | 256x256 | decorated wall | the cast lamp and its two vents on the original alloy plate | the Derelict's two armoury lights, native key `hh_alloylt` |
| `hh_alloy_hatch` | 256x256 | picture | damaged steel pressure hatch, inset latch, blue pilot and complete metal rim | both sides of the Derelict hull breach, fitted to a 192x256 opening |
| `hh_graft` | 512x256 | wall transition | Ancient alloy with encroaching Kreegan veins | where the living tissue meets exposed platework in the Derelict |

Pictures (`kind: picture`) fill one face; give the face the texture's proportions. Tiles repeat seamlessly
(seam pass, checked on 2x2 repeats).

## Surface materials (relief, gloss, glow)

Every texture has a height map (Codex depth pass of the master; `hh_horn` from its own brightness) and a class map
from rules in `specs.yml`: flesh = `painted` (wet sheen), chitin/obsidian/horn = `polished_stone`, bone = `plaster`,
iron = `iron`, Ancient alloy = `bright_metal`, membrane = `cloth`, crust = `stone`, recesses `mortar`/`earth`.
**Glowing** (class `glowing`, glows always): the lava seams of `hh_lava_crust`, the embers of `hh_ember_grate`, the
light of `hh_alloy_light`; `hh_alloy_trim`'s strip is `glass` (glows at night outdoors, always indoors).
For the glow to show with the Surface materials setting off, the hesper `world.yml` needs `surfaceGlowContent: true`
(lane W; the cook writes `glow_hesper.txt`).

## Install (lane W)

From `level_generation/projects/hesper_hive`, set `stage="$PWD/art/textures/work/stage"`. Run
`python3 art/tools/hh_tex.py install --root "$stage"` for the painted faces. For a fresh stage, also run
`python3 art/tools/hh_tex.py beam --root "$stage"`, `python3 art/tools/hh_tex.py graft --root "$stage"`
and `python3 art/tools/hh_tex.py lamp --root "$stage"`.
Then `python3 art/tools/hh_faces.py` publishes the native keys in `work/runtime/worlds/hesper/`.
`python3 build.py` mounts their BC7 x4
colour, x2 PNG, normal and material textures and the glow list in the isolated world package. The x4 masters
live in `finished/`, with their source surface maps in `source/worlds/hesper/surface_materials/`.

## Status

The native Hive and Derelict material review is in `output/hesper_hive/T/surfaces-review.jpg`. The Kennels door
uses the second jaw master with two opposed rows of teeth. Its matched depth pass registered at zero offset in
both axes, with a correlation of 0.75. The earlier master and height image remain in the art work area.

### How the joints are mapped

The hatch painting is a 3:4 portrait. Its colour and depth are stored square for the native texture cooker.
Both hull faces fit all 256 × 256 logical texels onto a 192 × 256 map-unit leaf so the gasket, hinges, vents
and lock retain the painted proportions. Only the pilot light glows. Each armoury lamp includes the cast housing
and both grilles, cut from the light painting. The 96 × 192 mounting rectangle uses U 64–160 and V 48–240 on
the same alloy plate as the surrounding wall. This keeps its grooves, colour and relief continuous at every
edge. The lamp emits light only through the blue window.

The two halves of `hh_graft` use the exact colour, height and material classes of the ordinary alloy and flesh
walls. The edge follows raised arteries in the original flesh. U 0–256 advances onto the hull and U 256–512
returns to bare metal. The native texture repeats horizontally and vertically, so the mip filter sees compatible
material beyond every end. `hh_tex.py graft --root art/textures/work/stage` rebuilds the atlas from both masters
and checks the source pixels across the three joins. The publisher takes the normal, glow, roughness, metal,
occlusion and parallax height from each donor wherever its original painting continues. It blends through the
contact area at the raised fixture or artery. The native check decodes the installed BC7 maps. The graft's
16-texel end strips and the lamp mount's eight-texel perimeter match their neighbours in every channel.
[Transition study](../../../../../output/hesper_hive/T/joins/graft-prototype.jpg) ·
[Native face and material checks](../../../../../output/hesper_hive/T/joins/native-uv.log)

The swatches repeat twice in each direction. Edge contrasts on dressed basalt, scorched iron and Ancient deck
plating coincide with continuous mortar or panel grooves. The close-ups pair each tile boundary with an interior
joint at the same scale. [Repeated surfaces](../../../../../output/hesper_hive/T/joins/repeating-materials.jpg) ·
[Joint close-ups](../../../../../output/hesper_hive/T/joins/edge-closeups.jpg)

## Native face keys

`art/tools/hh_faces.py` publishes the masters' descriptive names under the ten-byte names that the ODM and BLV
formats store. It also rewrites the emissive lookup to use those names. The twenty hive and Derelict faces have
colour, relief and material maps. The additional `hh_wardray` has continuous vertical red filaments and an
always-emissive surface. Build it with `hh_tex.py beam --root art/textures/work/stage`, then run `hh_faces.py`.

## Map 2, Vharakesh (lane V-T)

Thirteen more faces by the same pipeline (specs.yml families `vharakesh` and `ruins`; references the map-2 paintings
cropped into `pics/m2_*.png`). Masters `finished/`, heights and classes in `source/worlds/hesper/surface_materials/`,
cooked in the stage, published by `hh_faces.py`. Glowing classes: `hh_alwin`, `hh_forgeir` (seams), `hh_molten`,
`hh_portal`, `hh_resinfl` (gutters), `hh_spirevn` (slits). New class rule `gold` (gilt = bright_metal).

| Name | Native key | Size | What | Where |
| --- | --- | --- | --- | --- |
| `hh_alloy_overgrown` | `hh_alovgwl` | 256x256 tile | D03's alloy panels, a third covered by red flesh, violet arteries along the seams, chitin in cracks | Ruins of the Eaten towers and walls, D10's Ancient core |
| `hh_alloy_floor_overgrown` | `hh_alovgfl` | 256x256 tile | 2x2 alloy deck plates, flesh veins rooting along the seams | ruin paving, D10 floors |
| `hh_alloy_window` | `hh_alwin` | 256x64 tile | alloy band with three cold blue window slots (glow) | tower window bands (l05, l06), D10 |
| `hh_hull_buried` | `hh_hullbur` | 256x256 tile | hull plates sunk in ash, red veins | ruin field BModels (also the terrain's hull_plates) |
| `hh_sulphur_crust` | `hh_sulphur` | 256x256 tile | sulphur patches on violet-black crust | terrace tops on BModels (also the terrain's sulphur) |
| `hh_glass_cliff` | `hh_glascl` | 256x256 tile | black volcanic glass, violet facet edges | cliff BModels, Glass Teeth (also the terrain's slope) |
| `hh_bonegilt` | `hh_bonegld` | 256x256 tile | gilded bone: ribs and long bones capped with gold leaf | the Forsaken Palace, bosses' halls, thrones (H-76) |
| `hh_obsidian_gilt` | `hh_obsgilt` | 256x256 tile | obsidian triangles inlaid with gold lines and small gilt stars | D12's duelling floor and court |
| `hh_portal` | `hh_portal`, `hh_portl01`-`15` | 256x256 picture, 16 frames | the Demon Gate's green vortex (l10, d11_a): green-white core, four acid-green arms, dark edges; turns a quarter every 2 s (`hh_tex.py vortex`, frame rows `art/texture_frames_hesper.txt`, all glowing). The first Codex fire vortex is `finished/hh_portal_fire_v1.png` | the Demon Gate face (D11's 1280 x 1280 face, V-L's outdoor gate) |
| `hh_resin_floor` | `hh_resinfl` | 256x256 tile | glossy black-violet resin flagstones, glowing lava gutters | Hornholt and the Crown's yards (l09, l10, d11) |
| `hh_spire_vent` | `hh_spirevn` | 256x256 tile | chitin triangle plates with two fire-lit window slits | Hornholt's spires, palace towers |
| `hh_molten_flow` | `hh_molten` | 256x256 tile | flowing molten metal, runs left to right (all glowing) | the Hellforge's runoff and channels on BModels/walls |
| `hh_ivory` | `hh_ivory` | 256x256 tile | smooth warm ivory, grain along v, whisper-faint growth rings, no dark root | the big ribs and tusks (rib causeway, rim horns, hive-ship ribs; V-L), map 1's ribs too |
| `hh_coil_trim` | `hh_coiltr` | 256x64 tile | `hh_alloy_trim`'s layout (alloy rails top and bottom) round a green-white crackling energy band (glowing) | D10's coil, conductor rings (V-D1) |
| `hh_forge_iron` | `hh_forgeir` | 256x256 tile | hammered black iron plates, horn bolts, red-hot seams | the Hellforge (D08), anvils, hammers, forge doors |

**Tiling (MAP2_PLAN.md "Tiling and seams").** Every map-2 tile was checked as 3x3 repeats of colour, relief and class
map, by eye and by a seam ratio (step across the wrap edge over the mean interior step; panel and plate grooves
that fall on the tile edge read high and are continuous): `output/hesper_hive/V-T/tiling/tiling-{ruins,crown,forge,
terrain}.jpg`, `tiling.py` beside them. Two were redone: `hh_obsidian_gilt`'s painted triangle grid did not repeat
at the tile size (broken gold lines at every join), so it is now drawn on the seamless `hh_obsidian_floor` by
`hh_tex.py gilt` (exact lattice, period 128 units, stars at the crossings; relief and classes from the same
lattice); `hh_alloy_window` came out of the tile finish rolled by half (windows cut along its top and bottom), so
`hh_tex.py band` rolls its colour, relief and classes back after `mat`. The same was true of slice 1's
`hh_alloy_trim` (its blue strip lay split along the top and bottom edges, not in its middle channel): unrolled on
2026-11-26 the same way, and `hh_coil_trim` (whose Codex return was squeezed to 4:1 so both rails survive) as well. Special pieces set into their walls:
`tiling/tiling-specials.jpg` and `tiling-band.jpg` (window band between `hh_alloy_overgrown` courses: its dividers
fall on the wall's 256-unit tile edges; `hh_portal` as a 5x5-tile face in `hh_chitin_panel`; the gilt floor beside
`hh_obsidian_floor`, the same obsidian continuing; `hh_spire_vent` over `hh_chitin_panel`).
`hh_forge_iron` is four separately framed plates per tile, so the doubled rivet rows at its edges are the same as
the ones inside it.

Hornholt's other surfaces are slice 1's: `hh_chitpan`, `hh_horn`, `hh_bone`, `hh_fleshcm` (palace wall panels),
`hh_obsflr`. `hh_portal` turns through the texture-frame table: build.py appends `art/texture_frames_hesper.txt` to the root's
private `engine/data_tables/texture_frame_data.txt` after the stock rows (the table has no world contribution).
In-game look (MM6 Hive and Ancient ship with these faces swapped in, `hh_testview.py overlay|tour --set map2`):
`output/hesper_hive/V-T/faces-final.jpg`.
