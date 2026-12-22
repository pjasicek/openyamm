# File reader fuzz targets

One libFuzzer + AddressSanitizer target per file format a mod's files reach
([mod security](../../docs/modding/SECURITY.md)). They are built only with `-DOPENYAMM_FUZZ=ON`, in a build folder of their own (never `build/`).

## Configure and build

Clang 21 with libFuzzer is installed. Clang picks GCC 16, which has no libstdc++ on this PC, so name GCC 15:

```sh
cmake -S . -B build-fuzz -DCMAKE_C_COMPILER=clang -DCMAKE_CXX_COMPILER=clang++ \
    -DCMAKE_C_FLAGS=--gcc-install-dir=/usr/lib/gcc/x86_64-linux-gnu/15 \
    -DCMAKE_CXX_FLAGS=--gcc-install-dir=/usr/lib/gcc/x86_64-linux-gnu/15 \
    -DCMAKE_BUILD_TYPE=RelWithDebInfo -DOPENYAMM_FUZZ=ON -DOPENYAMM_BUILD_TESTS=OFF \
    -DOPENYAMM_BUILD_DESKTOP_EXECUTABLE=OFF -DOPENYAMM_COOK_ON_BUILD=OFF
flock -x level_generation/projects/mm9r_common/locks/cmake_build.lock \
    tools/heavy.sh 24 cmake --build build-fuzz --target openyamm_fuzz -j16
```

With GCC (no libFuzzer) the same targets link `FuzzReplayMain.cpp`: each replays the files and folders it is given
once, under ASan.

## Targets and seeds

| Target | Input | Read against |
| --- | --- | --- |
| `openyamm_fuzz_blv`, `_odm` | the map file | |
| `_indoor_lighting` | `.lighting` | xeen `xeen_xd20.blv` |
| `_outdoor_lighting` | `.lighting` | mm8 `out07.odm` (`OPENYAMM_FUZZ_ODM`) |
| `_lamps` | `.lamps` | hesper `hh_cinder.odm` and `.lighting` (`OPENYAMM_FUZZ_ODM`, `OPENYAMM_FUZZ_LIGHTING`) |
| `_landshade` | `.landshade` | mm7 `7out03.odm` and `.lighting` |
| `_nav`, `_render` | `.nav`, `.render` | mm8 `out07.odm` (`OPENYAMM_FUZZ_ODM`) |
| `_scene_indoor`, `_scene_outdoor` | `.scene.yml` | the example mod's `bloodmoon.blv`, `bloodmoonisle.odm` |
| `_glb`, `_oytex`, `_image`, `_wav`, `_po`, `_save` | the file | |
| `_ogv` | the mod ending's Ogg page, stream header and packet validator | generated 64 × 64 Theora clip, `corpus/ogv/black.ogv` |
| `_music` | a mod track (MP3 forced: the demuxer, decoder and resampler `MusicStream` runs) | |

Each harness writes the header fields a companion copies from its map (geometry hash, counts, lighting hash) so the
fuzzer gets past those checks to the records. Small seeds are committed in `corpus/<target>/` (under 5 MB in all) for
`blv`, `indoor_lighting`, `landshade`, `scene_indoor`, `scene_outdoor`, `glb`, `oytex`, `image`, `wav`, `music` and `po`.

### Seeds on a clean checkout

The other six targets (`odm`, `outdoor_lighting`, `lamps`, `nav`, `render`, `save`) get theirs from
`tests/fuzz/make_seeds.py`, which needs nothing but the checkout and a built game:

```sh
python3 tests/fuzz/make_seeds.py            # writes output/fuzz_seeds/<target>/
python3 tests/fuzz/make_seeds.py --no-save  # without the game run
```

`odm`, `outdoor_lighting` and `lamps` are copies of shipped files: mm8 `out07.odm` and `out07.lighting`, Hesper
`hh_cinder.lamps` (the maps the harnesses read their companions against by default) and the example mod's
`bloodmoonisle.odm`. `nav` and `render` are written by the script (the game ships neither): a well-formed header and
records for bmodel 0's first faces, which the default map's harness checks against `out07.odm`. `save` is a new MM7
game saved by a headless scenario run (`--game`, default `build/game/openyamm`, under `tools/heavy.sh 6`, about half
a minute). Pass `output/fuzz_seeds/<target>` as the seed folder in the command below. Older local seeds in
`output/fuzz_corpus/<target>/` (`dragonstadium.nav` and `.render`, run with
`OPENYAMM_FUZZ_ODM=output/mm9_rework/guberlandcity_original_root/worlds/mm9/maps/dragonstadium.odm`) are not needed.

## Run

At most two targets at once, each under `tools/heavy.sh` (4 GB is enough), for a fixed time, with a scratch corpus so
the committed seeds stay as they are:

```sh
mkdir -p output/fuzz_work/blv
tools/heavy.sh 4 build-fuzz/tests/fuzz/openyamm_fuzz_blv -max_total_time=600 -rss_limit_mb=3072 \
    -malloc_limit_mb=2048 -timeout=10 -artifact_prefix=output/fuzz_work/blv- output/fuzz_work/blv tests/fuzz/corpus/blv
```

A crash, leak, timeout or out-of-memory writes `output/fuzz_work/<target>-crash-<sha>`. Replay it with the target
and the file as the only argument, fix the reader, and keep the input (in `regressions/<target>/`) as a regression
case in `tests/FileReaderHardeningTests.cpp` (or the save or asset hardening tests) that expects a refusal.

## Release criterion

Before a release that changed a reader a mod's files reach (and for every new reader), each affected target runs at
least ten minutes under ASan from the seeds above ([mod security](../../docs/modding/SECURITY.md)), and
`tests/fuzz/hardening_scans.sh` passes: the two whole-content scans the unit shards skip (every shipped and example
map; every shipped model, cooked texture and image), slow, so run by name with `--no-skip` there. Record each fuzz run
in the release notes on its own line, not as one summary: the target, the duration (`-max_total_time`), the corpus
revision (`git rev-parse --short HEAD` and whether the tree had local changes, plus `make_seeds.py` for the generated
seeds) and the outcome (no finding, or the artifact and the fix). A run of a different revision does not count.
