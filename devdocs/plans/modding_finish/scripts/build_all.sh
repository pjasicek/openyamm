#!/usr/bin/env bash
# Builds the unit tests and the game under the shared build lock, then runs the content mod test cases.
set -u -o pipefail
root=/home/pjasicek/github/OpenYAMM
lock=$root/level_generation/projects/mm9r_common/locks/cmake_build.lock
log=/home/pjasicek/github/OpenYAMM/output/modding_finish_checks
mkdir -p "$log"
flock -x "$lock" "$root/tools/heavy.sh" 24 cmake --build "$root/build" --target openyamm_unit_tests openyamm -j16 > "$log/build_all.log" 2>&1
status=$?
echo "build exit $status"
if [ $status -ne 0 ]; then
    grep -E "error|Error" "$log/build_all.log" | head -40
    exit $status
fi
"$root/build/tests/openyamm_unit_tests" --test-case='*content mod*,*named mod*,*Named mod*,*AssetFileSystem keeps*,*save*' \
    > "$log/focused_tests.log" 2>&1
status=$?
tail -30 "$log/focused_tests.log"
echo "focused tests exit $status"
exit $status
