# Outdoor lighting versions 3, 4 and 5

All integers and IEEE float32 values are little endian. Magic remains `OYMLIT1\0`; versions 3, 4 and 5 are
accepted. Version 4 adds explicit model sunlight data; version 5 adds direct-only surface illumination.
A bake's lamps (decoration lights that never change) are a file of their own beside it: [Lamps](#lamps-maplamps).
Its land-shade states (the land without the faces an event hides) are another:
[Land-shade states](#land-shade-states-maplandshade).
File lengths/section offsets/counts, geometry
hash, face identities, finite values, page references, page dimensions, paired dimensions and dependency
paths are validated before use. Trailing data is rejected.

## Header (96 bytes)

| Offset | Type | Meaning |
| --- | --- | --- |
| 0 | 8 bytes | Magic |
| 8 | u32 | Version: 3, 4 or 5 |
| 12 | u32 | Header bytes: 96 |
| 16 | u64 | FNV-1a of native ODM bytes |
| 24, 28 | u32 each | Source BModel and face counts |
| 32, 36, 40, 44 | u32 each | Page, face, vertex, authored-light counts |
| 48, 52, 56, 60, 64 | u32 each | Page/face/vertex/light records and pixel data offsets |
| 68 | u32 | Entire file length, including extension |
| 72 | u32 | Legacy ambient; producer writes zero |
| 76 | u32 | Flags: bit 0 selects paired baked sun/sky pages |
| 80, 84 | f32 each | Terrain first sample world X/Y |
| 88, 92 | f32 each | Terrain sample-to-sample world X/Y extent |

For paired baked pages, the terrain sun page is page zero and the sky page is page one. Current terrain
coverage is `(-32768,32768)` plus extent `(65024,-65024)`. Runtime adds the half-texel
edge adjustment so the first and last native terrain vertices address the first/last texel centers.

## Shared records

- Page: width, height, absolute pixel offset, compressed byte count (four u32 values, 16 bytes).
  Pages are adjacent sun/sky pairs, matching dimensions; face indices reference even sun pages.
- Face: source key `(u64(model)<<32)|face`, model u32, face u32, page u16, flags u16,
  first lighting vertex u32 (24 bytes). Flag bit 0 means a lightmap is present; `0xffff` means absent.
  Invisible/degenerate faces still have records to retain exact native identity.
- Vertex: lightmap U/V float32 and legacy ABGR color u32 (12 bytes), in native face vertex order.
  New producer writes white vertex color. No base material UV changes.
- Authored lights retain the 80-byte version-1 layout; new producer emits zero (runtime local lights stay live).

Each pixel is stored B,G,R,M. Decode linear illumination as `RGB * M * 4`, with normalized byte components.
M is the upward-rounded maximum channel divided by four (minimum 1/255). Values above four or nonfinite
samples reject the bake. Files contain no display tone mapping, receiving albedo or mipmaps.

Version 3 compresses each page independently over four-byte BGRM texels. A one-byte span tag stores the
length minus one in its low seven bits. A set high bit repeats the following texel; a clear high bit is
followed by that many literal texels. Spans contain 1–128 texels. The decoder requires the compressed span
to end exactly at the recorded byte count and produce exactly `width * height` texels.

Files without the paired-source flag contain a single combined lightmap set, as produced by the MM9
importer. Their compressed page payload must end at the file boundary. Paired-source files carry the
extension below after their compressed pages.

## Extension after the last page

Version 4 and 5 paired-source files first store six float32 values: the normalized direction toward the baked sun
in OpenYAMM world coordinates and RGB white Lambertian response at normal incidence (`sun_energy / pi`).
The direction has positive Z. All values must be finite and the response positive and within RGBM4 range.
Version 3 paired-source files start directly at the counts below.

1. Probe count u32, dependency count u32.
2. Each probe: position XYZ, sun RGB, sky RGB (nine float32 values, 36 bytes in version 3).
   Versions 4 and 5 append indirect-sun RGB and direct-sun visibility (four float32 values; 52 bytes total).
   Indirect sun is measured in an indirect-only bake. Visibility is measured in a direct-only bake and
   normalized against the known horizontal receiver response, then bounded to `[0,1]`. It is not derived
   from total sun RGB, which includes bounced illumination.
3. Each dependency: UTF-8 path byte length u32, FNV-1a u64, then path bytes without a terminator.
   Paths are rooted at `engine/` or `worlds/` in the mounted asset filesystem. No parent traversal,
   backslashes, embedded NULs or absolute paths are accepted. At least one dependency is required.
4. Version 5 then stores direct-sun page count u32, equal to half the original page count. Each page stores
   width u32, height u32, compressed byte count u32, then the same BGRM/RLE payload as ordinary pages.
   Direct page `i` uses the dimensions and UV placement of original sun page `2*i`. Its illumination is
   measured with only the direct diffuse sun pass enabled; static occlusion is already included.
   The loader validates spans and retains compressed bytes. GPU receivers decode/upload only pages they need.

Dynamic actor shadow visibility multiplies the direct-only contribution. The existing total-sun page retains
its bounced contribution; sky and local lights remain independent. Never multiply a second static occlusion
term into the already baked sun response or darken all bounced light using actor shadow visibility.

The recipe records the complete profile, Blender version and producer SHA-256. The sidecar hashes that
recipe alongside its source inputs. This catches mismatched installation and changed runtime inputs;
it does not introspect authoring scripts or profiles from the game executable.
Map event Lua files are excluded from dependency records. Script edits that change baked decoration
shadow states require a manual rebake; gameplay-only edits do not invalidate lighting.

The existing sun/sky pages and total-sun/sky probe values keep their original meaning and bytes when migrating.
Models use visibility to modulate directional direct light and use indirect-sun/sky RGB for fill. Sprite and
world-surface paths keep their existing total sun/sky lighting. A version-3 bake remains valid for those consumers;
binding a 3D model to a paired-source version-3 map requires explicit migration first.
Version 4 remains valid for model lighting and self-shadow sampling. Baked world surfaces need the version-5
direct-only pages to receive actor mesh shadows without suppressing bounced illumination.

For an installed version-4 bake, use `bake_outdoor.py --sun-direct-only <installed.lighting>` with its exact
recipe profile, or `bake_all_outdoors.py --sun-direct-only --install`. Migration preserves the existing page,
face/vertex and model/sprite probe bytes, validates every installed dependency, and adds producer provenance.
Atlas placement or dimension mismatches reject migration instead of silently misaligning the new contribution.

## Lamps (`<map>.lamps`)

The lights of the decorations that never change, summed for the terrain and the buildings, which then take them
from these pages instead of looping over them as dynamic lights (`tools/lighting/bake_lamps.py`). The file lies
beside `<map>.lighting` and over its lightmap pages. It is separate so that the bake keeps its bytes, the map's files
stay within the repository's size limit, and the lamps can be renewed in seconds. A map without the file has no
lamps.

| Offset | Type | Meaning |
| --- | --- | --- |
| 0 | 8 bytes | Magic `OYMLMP1\0` |
| 8 | u32 | Version: 1 |
| 12 | u32 | Header bytes: 40 |
| 16 | u64 | FNV-1a of the native ODM bytes, as in the bake's header |
| 24 | u64 | Byte length of the `<map>.lighting` the pages lie over |
| 32 | u32 | Page pair count: half the bake's page count |
| 36 | u32 | Lamp count |

The game uses the file only with the bake of that geometry hash, length and pair count; lamps of other lighting are
left unused (with a log line), and all the map's decoration lights are then dynamic. After the header:

1. Per pair: width u32, height u32, light byte count u32, direction byte count u32, then the two payloads (the same
   RLE as the bake's pages). All four values are zero for a pair no lamp reaches.
   - A lamp page lies over the sun page of its pair (the same lightmap coordinates) in no more texels: the
     terrain's page keeps its size, a building page has half as many each way, since the light is smooth.
   - Light payload: BGRM, decoded `RGB * M * 4` like the sun pages. It is the sum the shaders made of those lights
     while they were dynamic: each light's surface light times `(1 - d^2 / r^2)^2`, with no surface angle and no
     shadows, capped at 2 (the shaders' cap on the point lights' sum). The runtime adds it at full strength at any
     hour (the sun and sky pages fade with the day), fading it out with the distance from the camera where the
     light grid faded those lights out.
   - Direction payload: B, G, R = z, y, x of a unit vector as `v * 0.5 + 0.5`, toward the lamp that shows in a
     surface there (the lamps weighted by light over squared distance); A = the share of the light that comes from
     about that way. A glossy surface gives its highlight that share of the light from that direction; a face with
     material maps relights that share for its detailed normal. An unlit texel stores (128, 128, 128, 0).
2. Per lamp 32 bytes: decoration entity index u32, light centre XYZ, radius, and RGB of the surface light at the
   centre (seven float32).
3. Dependency count u32, then per dependency the bake's record (path length u32, FNV-1a u64, path): the
   `<map>.lighting` itself, the map, its scene file and the decoration and sprite tables. `stale_bakes.py` checks
   them; the game does not.

The runtime emits the light of a listed decoration for objects only: creatures and models still take it live,
flicker included. It checks every lamp against the decoration's light at load. While any listed decoration is
hidden, or when a lamp no longer matches (a decoration moved or its light changed since), the pages are not used and
all of them are dynamic lights again; `render baked_lamps off` does the same for profiling.

Left out of the lamps, to stay dynamic lights: a decoration that starts hidden or that the map's script hides or
changes (the `changing_models` of `bake_decorations.py`), and a light of fewer than four terrain lamp texels of
radius, whose pool would blur.

## Land-shade states (`<map>.landshade`)

The terrain page and the probes baked again with the faces of one or more hide groups left out (D-241;
`tools/lighting/land_shade.py`, written by `bake_outdoor.py` with its bake). The game lays a state over the bake's
terrain sun, sky and direct-sun pages and probes while all faces of its groups are hidden; a map without the file
keeps the base. The README's "Faces an event hides" says how the groups and patches are found (a script's hides and
an outdoor destructible's break alike).

| Offset | Type | Meaning |
| --- | --- | --- |
| 0 | 8 bytes | Magic `OYMLSH1\0` |
| 8 | u32 | Version: 1 |
| 12 | u32 | Header bytes: 48 |
| 16 | u64 | FNV-1a of the native ODM bytes, as in the bake's header |
| 24 | u64 | FNV-1a of the whole `<map>.lighting` the states lie over |
| 32, 36 | u32 each | Terrain page width and height |
| 40 | u32 | Group count |
| 44 | u32 | State count |

The game uses the file only with the bake of that geometry, those bytes and that terrain page size; states of other
lighting are left unused (with a log line). After the header:

1. Per group: cog count u32, face count u32 (at least one), the cogs (u32 each; for tools), then the flattened face
   indices (u32 each, the map delta's order) of the group's faces that stand at load. The group is applied while all
   of those faces are hidden.
2. Per state: group count u32 (at least one) and the group indices (u32 each, distinct); the patch rectangle x, y,
   width, height (u32 each, inside the terrain page, rows from the north edge as the page's rows); the byte counts of
   the sun, sky and direct-sun patches (u32 each), then the three patches (the same RLE as the bake's pages, exactly
   width x height texels); probe count u32, then per probe 44 bytes: the bake's probe index u32, sun RGB, sky RGB,
   indirect-sun RGB and direct-sun visibility (ten float32, in the ranges of the bake's probes).
3. Nothing follows.

The game lays, of the states whose groups are all applied, those that no other such state contains. Two states whose
rectangles overlap must have a state of both their groups together (the loader checks it), so overlapping states are
never laid together: the sum would be wrong where both groups shaded one texel.

