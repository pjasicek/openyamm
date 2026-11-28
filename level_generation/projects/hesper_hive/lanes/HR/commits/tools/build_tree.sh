#!/usr/bin/env bash
# Lane CP: build the scratch tree (output/hesper_hive/CP/tree/src, written by populate_tree.py from the scratch index)
# in its own build folders, reusing the fetched dependency sources of build/ and build-hesper (as lane IL did), under
# the shared cmake_build.lock and tools/heavy.sh 24. Then the unit, runtime and Studio tests (heavy.sh 6).
# Usage: build_tree.sh <log dir>
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM
T=$R/output/hesper_hive/CP/tree
S=$T/src
LOG=${1:-$R/output/hesper_hive/CP/logs}
mkdir -p "$LOG"; LOG=$(cd "$LOG" && pwd)
cd "$R"
if true; then
  cmake -S "$S" -B "$T/build" -G "Unix Makefiles" -DCMAKE_BUILD_TYPE=Release -DOPENYAMM_BUILD_TESTS=ON \
    -DOPENYAMM_COOK_ON_BUILD=OFF -DOPENYAMM_BUILD_EDITOR=OFF -DOPENYAMM_DEV_ASSETS_DIR=$S/assets_dev \
    -DOPENYAMM_BUILD_TOOLS=OFF -DOPENYAMM_USE_VULKAN=OFF -DOPENYAMM_GL_UNIFORM_CACHE=ON \
    -DFETCHCONTENT_SOURCE_DIR_BGFX=$R/build/_deps/bgfx-src \
    -DFETCHCONTENT_SOURCE_DIR_BIMG=$R/build/_deps/bimg-src \
    -DFETCHCONTENT_SOURCE_DIR_BX=$R/build/_deps/bx-src \
    -DFETCHCONTENT_SOURCE_DIR_ENET=$R/build/_deps/enet-src \
    -DFETCHCONTENT_SOURCE_DIR_FFMPEG=$R/build/_deps/ffmpeg-src \
    -DFETCHCONTENT_SOURCE_DIR_FMT=$R/build/_deps/fmt-src \
    -DFETCHCONTENT_SOURCE_DIR_FREETYPE=$R/build/_deps/freetype-src \
    -DFETCHCONTENT_SOURCE_DIR_IMGUI=$R/build/_deps/imgui-src \
    -DFETCHCONTENT_SOURCE_DIR_LUA=$R/build/_deps/lua-src \
    -DFETCHCONTENT_SOURCE_DIR_MONOCYPHER=$R/build/_deps/monocypher-src \
    -DFETCHCONTENT_SOURCE_DIR_OPENYAMM_ETC2COMP=$R/build-hesper/_deps/openyamm_etc2comp-src \
    -DFETCHCONTENT_SOURCE_DIR_OPENYAMM_ETCPAK=$R/build/_deps/openyamm_etcpak-src \
    -DFETCHCONTENT_SOURCE_DIR_OPENYAMM_ZSTD=$R/build/_deps/openyamm_zstd-src \
    -DFETCHCONTENT_SOURCE_DIR_PHYSFS=$R/build/_deps/physfs-src \
    -DFETCHCONTENT_SOURCE_DIR_SDL3=$R/build-hesper/_deps/sdl3-src \
    -DFETCHCONTENT_SOURCE_DIR_SPDLOG=$R/build/_deps/spdlog-src \
    -DFETCHCONTENT_SOURCE_DIR_YAML-CPP=$R/build-hesper/_deps/yaml-cpp-src -DFETCHCONTENT_FULLY_DISCONNECTED=ON \
    > "$LOG/configure.log" 2>&1
fi
if [ ! -f "$T/build-studio/CMakeCache.txt" ]; then
  cmake -S "$S/openyamm-studio" -B "$T/build-studio" -G Ninja -DCMAKE_BUILD_TYPE=Release -DOYMAP_BUILD_TESTS=ON \
    -DFETCHCONTENT_SOURCE_DIR_BX=$R/build-xeen/_deps_src/bx-src \
    -DFETCHCONTENT_SOURCE_DIR_LUA=$R/build-xeen/_deps_src/lua-src \
    -DFETCHCONTENT_SOURCE_DIR_OPENYAMM_ZSTD=$R/build-xeen/_deps_src/openyamm_zstd-src \
    -DFETCHCONTENT_SOURCE_DIR_PHYSFS=$R/build-xeen/_deps_src/physfs-src \
    -DFETCHCONTENT_SOURCE_DIR_YAML-CPP=$R/build-xeen/_deps_src/yaml-cpp-src -DFETCHCONTENT_FULLY_DISCONNECTED=ON \
    > "$LOG/configure_studio.log" 2>&1
fi
exec 9>"$R/level_generation/projects/mm9r_common/locks/cmake_build.lock"
flock 9
echo "build start $(date +%T)" > "$LOG/build.stamp"
set +e
tools/heavy.sh 24 cmake --build "$T/build" --target openyamm openyamm_unit_tests openyamm_runtime_tests -j16 \
  > "$LOG/build.log" 2>&1
game=$?
tools/heavy.sh 24 cmake --build "$T/build-studio" --target oymap oymap_tests -j16 > "$LOG/build_studio.log" 2>&1
studio=$?
flock -u 9
echo "build game=$game studio=$studio end $(date +%T)" >> "$LOG/build.stamp"
if [ $game -eq 0 ]; then
  (cd "$S" && "$R/tools/heavy.sh" 6 "$T/build/tests/openyamm_unit_tests" > "$LOG/unit.log" 2>&1); echo "unit=$?" >> "$LOG/build.stamp"
  (cd "$S" && "$R/tools/heavy.sh" 6 "$T/build/tests/openyamm_runtime_tests" > "$LOG/runtime.log" 2>&1); echo "runtime=$?" >> "$LOG/build.stamp"
fi
if [ $studio -eq 0 ]; then
  (cd "$S/openyamm-studio" && "$R/tools/heavy.sh" 6 "$T/build-studio/oymap_tests" > "$LOG/studio_tests.log" 2>&1); echo "studio_tests=$?" >> "$LOG/build.stamp"
fi
echo "done $(date +%T)" >> "$LOG/build.stamp"
