#!/usr/bin/env bash
# Lane E's "nothing else changed" proof for a C++ change (lanes/E.md section 6, "Any C++"), on a built binary set:
# the unit tests (without the three SoloTalentTests cases that fail on the baseline: another session's missing table),
# the runtime tests, the release scenarios on the no-Kore root (run_without_kore.sh), Hesper's own two scenarios, and
# tools/xeen/regressions.sh (MM6 to MM9 and Xeen; two scenarios at a time, so its slot holds cap 12). Every part holds
# one of Kore's heavy slots.
#
#   level_generation/projects/web_world2/kore/tests/engine/proof.sh <label> [game] [unit tests] [runtime tests]
#
# Defaults: build-kore's binaries. Logs in output/kore/E/proof/<label>/. Prints a line per part; exit 0 when all pass.
set -uo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
REPO="$(cd "$HERE/../../../../../.." && pwd)"
LABEL="${1:?label}"
GAME="$(realpath "${2:-$REPO/build-kore/game/openyamm}")"
UNIT="$(realpath "${3:-$REPO/build-kore/tests/openyamm_unit_tests}")"
RUNTIME="$(realpath "${4:-$(dirname "$UNIT")/openyamm_runtime_tests}")"
SLOT="$REPO/level_generation/projects/web_world2/kore/orchestrator/heavy_slot.sh"
OUT="$REPO/output/kore/E/proof/$LABEL"
mkdir -p "$OUT"
status=0
part() {  # <name> <exit code>
  if [ "$2" -eq 0 ]; then echo "PASS $1"; else echo "FAIL $1 ($OUT)"; status=1; fi
}

( cd "$OUT" && "$SLOT" 6 "$UNIT" --test-case-exclude='solo talents*,solo run*,solo archetypes*' ) > "$OUT/unit.log" 2>&1
rc=$?
part "unit tests: $(grep -E '^\[doctest\] test cases' "$OUT/unit.log" | tail -1)" $rc
( cd "$OUT" && "$SLOT" 6 "$RUNTIME" ) > "$OUT/runtime.log" 2>&1
rc=$?
part "runtime tests: $(grep -E '^\[doctest\] test cases' "$OUT/runtime.log" | tail -1)" $rc
"$HERE/run_without_kore.sh" "$GAME" > "$OUT/release_no_kore.log" 2>&1
rc=$?
part "release scenarios without Kore: $(grep -c 'exit 0' "$OUT/release_no_kore.log") passed" $rc
for scenario in weather_and_sky web_of_worlds; do
  run="$OUT/hesper_$scenario"
  mkdir -p "$run"
  ( cd "$run" && SDL_AUDIODRIVER=dummy "$SLOT" 6 "$GAME" --user-data "$run/user" --headless-run-scenario \
      "$REPO/level_generation/projects/hesper_hive/tests/$scenario.yml" --scenario-no-color ) > "$run.log" 2>&1
  part "hesper $scenario" $?
done
# tools/xeen/regressions.sh's scenarios (MM6 to MM9 and Xeen), read from its list; its unit and runtime tests are the
# parts above and its Xeen data checks (python) test no C++, so they are left out. Two at a time in one slot (cap 12).
mapfile -t XEEN_SCENARIOS < <(sed -n '/^scenarios=(/,/^)/p' "$REPO/tools/xeen/regressions.sh" | grep -E '^\s+\S+\.yml' \
  | sed 's/^ *//')
printf '%s\n' "${XEEN_SCENARIOS[@]}" > "$OUT/xeen_scenarios.txt"
cat > "$OUT/xeen_run.sh" <<RUN
#!/usr/bin/env bash
cd "$REPO"
run_one() {
  name="\$(basename "\$1" .yml)"
  mkdir -p "$OUT/xeen/\$name"
  if timeout 900 "$GAME" --user-data "$OUT/xeen/\$name" --headless-run-scenario "$REPO/\$1" --scenario-quiet \\
      --scenario-no-color > "$OUT/xeen/\$name.log" 2>&1; then echo "PASS \$1"; else echo "FAIL \$1"; fi
}
export -f run_one
xargs -P 2 -I{} bash -c 'run_one {}' < "$OUT/xeen_scenarios.txt"
RUN
chmod +x "$OUT/xeen_run.sh"
mkdir -p "$OUT/xeen"
( SDL_AUDIODRIVER=dummy "$SLOT" 12 "$OUT/xeen_run.sh" ) > "$OUT/xeen_regressions.log" 2>&1
failedRegressions="$(grep -c '^FAIL' "$OUT/xeen_regressions.log")"
part "xeen regression scenarios ($(grep -c '^PASS' "$OUT/xeen_regressions.log") of ${#XEEN_SCENARIOS[@]} passed)" \
  "$failedRegressions"
exit $status
