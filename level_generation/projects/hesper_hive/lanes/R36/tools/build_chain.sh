#!/usr/bin/env bash
# Lane R36: compile every C++ commit of the 3.6 split in order, then the final tree, in one check checkout
# (output/r36/tree/src, tools/sync_tree.py: only the files a commit changes are rewritten, so each build is
# incremental), with lane HR's configure lines (build/ and build-hesper's fetched sources), under the shared
# cmake_build.lock and tools/heavy.sh 24 (-j16). Then the unit, runtime and Map Studio tests on the final tree.
# Usage: build_chain.sh [first commit number]   (logs in output/r36/logs/chain)
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM
L=$R/level_generation/projects/hesper_hive/lanes/R36
T=$R/output/r36/tree
S=$T/src
LOG=$R/output/r36/logs/chain
mkdir -p "$LOG"
first=${1:-1}
tree_of() { python3 -c "import json,sys; c=json.load(open('$L/split.json'))['commits']; print([x['tree'] for x in c if x['n']==int(sys.argv[1])][0])" "$1"; }
configure() {
  if [ ! -f "$T/build/CMakeCache.txt" ]; then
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
      > "$LOG/configure.log" 2>&1 || { echo "configure failed" >> "$LOG/chain.txt"; exit 1; }
  fi
  if [ ! -f "$T/build-studio/CMakeCache.txt" ]; then
    cmake -S "$S/openyamm-studio" -B "$T/build-studio" -G Ninja -DCMAKE_BUILD_TYPE=Release -DOYMAP_BUILD_TESTS=ON \
      -DFETCHCONTENT_SOURCE_DIR_BX=$R/build-xeen/_deps_src/bx-src \
      -DFETCHCONTENT_SOURCE_DIR_LUA=$R/build-xeen/_deps_src/lua-src \
      -DFETCHCONTENT_SOURCE_DIR_OPENYAMM_ZSTD=$R/build-xeen/_deps_src/openyamm_zstd-src \
      -DFETCHCONTENT_SOURCE_DIR_PHYSFS=$R/build-xeen/_deps_src/physfs-src \
      -DFETCHCONTENT_SOURCE_DIR_YAML-CPP=$R/build-xeen/_deps_src/yaml-cpp-src -DFETCHCONTENT_FULLY_DISCONNECTED=ON \
      > "$LOG/configure_studio.log" 2>&1 || { echo "configure studio failed" >> "$LOG/chain.txt"; exit 1; }
  fi
}
build_game() {
  "$R/tools/heavy.sh" 24 cmake --build "$T/build" --target openyamm openyamm_unit_tests openyamm_runtime_tests -j16 \
    > "$LOG/build_$1.log" 2>&1
}
build_studio() {
  "$R/tools/heavy.sh" 24 cmake --build "$T/build-studio" --target oymap oymap_tests -j16 > "$LOG/build_studio_$1.log" 2>&1
}
exec 9>"$R/level_generation/projects/mm9r_common/locks/cmake_build.lock"
cd "$R"
for n in 01 02 03 04 05 06 15; do
  [ "$((10#$n))" -lt "$first" ] && continue
  tree=$(tree_of "$((10#$n))")
  python3 "$L/tools/sync_tree.py" "$tree" >> "$LOG/chain.txt" 2>&1 || { echo "sync $n failed" >> "$LOG/chain.txt"; exit 1; }
  configure
  flock 9
  echo "$(date +%T) commit $n tree $tree build start" >> "$LOG/chain.txt"
  if [ "$n" = 06 ]; then build_studio "$n"; else build_game "$n"; fi
  code=$?
  if [ "$n" = 15 ]; then build_studio "$n"; studio=$?; echo "studio=$studio" >> "$LOG/chain.txt"; fi
  flock -u 9
  echo "$(date +%T) commit $n build exit $code" >> "$LOG/chain.txt"
done
echo "$(date +%T) builds done" >> "$LOG/chain.txt"
(cd "$S" && "$R/tools/heavy.sh" 6 "$T/build/tests/openyamm_unit_tests" > "$LOG/unit.log" 2>&1); echo "unit=$?" >> "$LOG/chain.txt"
(cd "$S" && "$R/tools/heavy.sh" 6 "$T/build/tests/openyamm_runtime_tests" > "$LOG/runtime.log" 2>&1); echo "runtime=$?" >> "$LOG/chain.txt"
(cd "$S/openyamm-studio" && "$R/tools/heavy.sh" 6 "$T/build-studio/oymap_tests" > "$LOG/studio_tests.log" 2>&1); echo "studio_tests=$?" >> "$LOG/chain.txt"
echo "$(date +%T) done" >> "$LOG/chain.txt"
