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
  `assets/music/`, at most 24 MiB, `ModMusicFileSizeLimit`; at most 4096 files, 256 MiB a file, 1 GiB a mod;
  declared text files at most 8 MiB, `ContentModTextFileLimit`). The installer
  (`game/content/ContentModInstaller.*`), the folder reader (`readContentModFolder`, so a folder copied in by hand
  meets the same rules) and the private folder serving all refuse anything else.
- **Lua, sandboxed.** Event states have no `load`, `loadfile`, `dofile`, `require` or `string.dump`, run text chunks
  only and stop after 100 million instructions per outermost call (`LuaStateOwner::removeCodeLoading`,
  `setInstructionBudget`). No file, process or network access. A content mod's scripts also run in an environment
  of the mod's own (`game/events/ModLuaSandbox.*`). It holds only the functions of the contract
  `game/events/ModLuaApi.yml`, read-only, and the safe library (no `_G`, `rawset`, `setmetatable`, `os`, `io`,
  `debug` or `coroutine`). A mod cannot see the game's globals or another mod's. Each call is checked: its kind
  (top level, handler or predicate), its scope, and that the QBits, awards, autonotes, player bits, variables and
  event numbers it writes are the mod's own (a player bit by its number or `PlayerBit(n)`, never another packed
  selector). Memory is capped at 32 MiB of growth and 64 queued effects per handler
  call. An error disables that handler and goes to the log with the mod and file:line; it never stops the game.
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
