# Mod security: what a mod's files can and cannot do (agent page)

A content mod (format 2), a format 1 mod that replaces game files, and a save someone shares are untrusted input
from a stranger. A crafted file must at worst be refused with an error: never a crash, a hang, gigabytes of memory or
a read or write outside a buffer. This page says what holds that line and the rule for a new file format.

## What a mod can do

- **Data, from its own folder.** A content mod is mounted at `@mods/<id>/` (`AssetFileSystem::setPrivateMods`):
  only its declared files, its PO catalogues and its `assets/` folder can be read. It replaces no game file; links,
  paths that leave the folder and names that differ only in case are refused.
- **Allowed file types and caps**, defined once in `engine/ModFileRules.h` (`ModFileExtensions`: yml, lua, blv, odm,
  lighting, lamps, landshade, nav, render, po, png, wav, glb, oytex, txt, md; and mp3 only directly in
  `assets/music/`, at most 24 MiB, and ogv only directly in `assets/videos/`, at most 64 MiB.
  A mod can ship up to 16384 files (a cooked texture is two), 256 MiB a file, 4 GiB in total; its source folder may
  hold 32768, as the portrait frames and master PNGs `oymap mod zip` leaves out do not count as shipped;
  declared text files at most 8 MiB, `ContentModTextFileLimit`). The installer
  (`game/content/ContentModInstaller.*`), the folder reader (`readContentModFolder`, so a folder copied in by hand
  meets the same rules) and the private folder serving all refuse anything else.
- **Lua, sandboxed.** Event states have no `load`, `loadfile`, `dofile`, `require` or `string.dump`, run text chunks
  only and stop after 100 million instructions per outermost call (`LuaStateOwner::removeCodeLoading`,
  `setInstructionBudget`). Outermost [gameplay callbacks](COMBAT.md) use 20000 instructions each.
  No file, process or network access. A content mod's scripts also run in an environment
  of the mod's own (`game/events/ModLuaSandbox.*`). It holds only the functions of the contract
  `game/events/ModLuaApi.yml`, read-only, and the safe library (no `_G`, `rawset`, `setmetatable`, `os`, `io`,
  `debug` or `coroutine`). A mod cannot see the game's globals or another mod's. Each call is checked: its kind
  (top level, handler or predicate), its scope, and that the QBits, awards, autonotes, player bits, variables and
  event numbers it writes are the mod's own (a player bit by its number or `PlayerBit(n)`, never another packed
  selector). Memory is capped at 32 MiB of growth and 64 queued effects per handler
  call. An error disables that handler and goes to the log with the mod and file:line; it never stops the game.
  A mod takes the place of a shipped event only when its `mod.yml` lists the event with a reason (`replaces_events`).
  `mod.original()` then runs the shipped handler with the game's rights, and only that handler, once each time. The
  answer to a mod's question runs only an event of the mod.
- **Actor behaviours** ([MONSTERS.md](MONSTERS.md#behaviours-the-mods-own-actor-scripts),
  `game/content/ContentModBehaviors.*`) run in one Lua state per mod, apart from the game's and every other mod's. It
  holds the safe library, `Behavior` and the `self` functions of the contract's `behavior` list, checked against their
  forms: no `evt`, no `mod`, finite numbers up to 10000000 and texts up to 1024 bytes. 20000 instructions and 64
  queued effects a handler, 16 MiB a mod, 64 KiB of saved state an actor. `self:runEvent` runs only the mod's own
  events. An error stops that actor's script and clears what it had set.
- **Format 1 mods** replace game files and are not held to the type list (they may replace music and video). Their
  files go through the same hardened readers.

## Hardened readers

Each reader checks every length, count, offset and index it takes from a file against the bytes it has and against
limits no shipped file reaches, and refuses the file otherwise.

| Format | Reader | Notes |
| --- | --- | --- |
| BLV | `IndoorMapDataLoader` (`game/indoor/IndoorMapData.cpp`) | sections must add up to the file; every face, light, decoration, sector and outline index in range |
| ODM | `OutdoorMapDataLoader` (`game/outdoor/OutdoorMapData.cpp`) | counts checked against the bytes before anything is reserved |
| `.lighting` | `loadIndoorBakedLighting`, `OutdoorLightingDataLoader` | decoded pages at most 128 Mi texels |
| `.lamps`, `.landshade` | `OutdoorLightingDataLoader` | at most 256 groups and states |
| `.nav`, `.render` | `OutdoorNavigationDataLoader`, `OutdoorRenderDataLoader` | |
| scene YAML, tables | `engine/BoundedYaml.h` | yaml-cpp stops at 500 levels; aliases may not expand a file past 4 nodes a byte |
| GLB | `GltfModelLoader::loadBytes` | validated; 1M elements an accessor, 8M a model, 16384 nodes, 256 levels |
| `.oytex`, PNG | `decodeCookedTexture`, `ImageAssetLoader` | a `.png` must be a PNG; sides at most 8192 |
| WAV | `decodeWavClip` (`engine/AudioSystem.cpp`) | 1-384 kHz, 1-8 channels, at most 600 s |
| OGV (endings) | `validModVideo` checks the pages and packet lengths before `HouseVideoPlayer` opens those bytes as Ogg | One Theora stream up to 1920 × 1088 and optional Vorbis up to stereo 48 kHz. Bounded packets, decoder dimensions and queues. |
| MP3 (music) | `MusicStream` (`game/audio/MusicStream.cpp`): FFmpeg's MP3 demuxer and decoder only | 1-8 channels, 4-192 kHz, at most 1 Mi samples a frame; the format checked on every frame before resampling |
| PO | `parsePoFile`, `PluralRule` (`engine/TextCatalog.cpp`) | plural formulas nest at most 64 levels |
| `.oysav` | `SaveSections::decodeGame`, `loadGameSaveSummaryFromPath` | at most 512 MiB; counts checked against sizes |

Regression cases: `tests/FileReaderHardeningTests.cpp`, `tests/SaveReaderHardeningTests.cpp`,
`tests/AssetReaderHardeningTests.cpp` (`--test-case='*reader hardening*'`).

## Fuzz targets

One libFuzzer target per format in `tests/fuzz/` (`openyamm_fuzz_<format>`), built only with `-DOPENYAMM_FUZZ=ON`
in a build folder of its own, with AddressSanitizer. Clang builds libFuzzer targets; GCC builds the same harnesses
as plain drivers that replay a corpus folder. How to configure, seed and run them:
[tests/fuzz/README.md](../../tests/fuzz/README.md).

## The rule for a new reader

A mod may ship a new file type only when its reader is bounds-checked (every count, length, offset and index from
the file checked before use, allocations capped by the bytes left or a limit) and fuzzed: add an
`openyamm_fuzz_<format>` target with a small committed seed, run it at least 10 minutes under ASan without a crash,
keep each crashing input as a doctest that expects a refusal, then add the extension to `ModFileExtensions` and a row
to the table above.
