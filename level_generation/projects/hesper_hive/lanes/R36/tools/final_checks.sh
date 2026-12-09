#!/usr/bin/env bash
# Lane R36: the game checks on the final tree's check checkout (output/r36/tree/src, synced to the last tree of the
# split) with its own binaries (output/r36/tree/build). Two queues, each one game at a time through tools/heavy.sh 6.
#   final_checks.sh a   release scenarios + the MM6 new game, the parity tours, tools/xeen/regressions.sh
#   final_checks.sh b   tests/scenarios/coop/run.sh without and with COOP_LINE, the Hesper suite
# Logs: output/r36/logs/final/.
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM
S=$R/output/r36/tree/src
B=$R/output/r36/tree/build
GAME=$B/game/openyamm
OUT=$R/output/r36/logs/final
mkdir -p "$OUT"
queue=$1
if [ "$queue" = a ]; then
  # release scenarios and the MM6 new game, on the check tree's assets
  REL=$OUT/release; mkdir -p "$REL/user"
  { grep -v '^\s*\(#\|$\)' "$S/tests/scenarios/release/scenarios.txt"; echo mm6/smoke_new_game_letter.yml; } > "$REL/list.txt"
  while read -r scenario; do
    name=$(echo "$scenario" | tr '/' '_')
    ( cd "$REL" && SDL_AUDIODRIVER=dummy "$R/tools/heavy.sh" 6 timeout 900 "$GAME" --user-data "$REL/user" \
        --asset-root "$S/assets_dev" --headless-run-scenario "$S/tests/scenarios/$scenario" --scenario-no-color ) \
        > "$REL/$name.log" 2>&1
    echo "$scenario exit $?"
  done < "$REL/list.txt" > "$REL/summary.txt"
  echo "release done $(date +%T): $(grep -c 'exit 0' "$REL/summary.txt")/$(wc -l < "$REL/list.txt")" >> "$OUT/queue_a.txt"
  # parity: KI's MM7 and Xeen tours (lane ES's parity.sh) with this binary on the check tree's assets
  K=$R/output/hesper_hive/KI/captures
  P=$OUT/parity
  M="150,105,264,131 280,117,559,151 380,828,1219,857"
  one() {
    local name=$1 tour=$2; shift 2
    local out=$P/$name; mkdir -p "$out"
    sed "s#^output_dir:.*#output_dir: $out#" "$K/$tour" > "$out/tour.yml"
    ( cd "$R" && SDL_AUDIODRIVER=dummy "$R/tools/heavy.sh" 6 python3 tools/run_game.py "r36_${name}" --binary "$GAME" \
        --assets "$S/assets_dev" --set "debug.menu_input_tour_path=$out/tour.yml" "$@" ) > "$out/run.log" 2>&1
  }
  one mm7_char  tour_charscreen.yml      --world mm7  --save $K/saves/mm7.oysav  --seconds 25 --warmup 0
  one xeen_char tour_charscreen_xeen.yml --world xeen --save $K/saves/xeen.oysav --seconds 25 --warmup 0
  one party_mm7  tour_party_mm7.yml  --world mm7  --menu --set debug.new_game_god_lich=false --seconds 25 --warmup 0
  one party_xeen tour_party_xeen.yml --world xeen --menu --set debug.new_game_god_lich=false --seconds 25 --warmup 0
  one inn_xeen2  tour_inn.yml        --world xeen --save $K/saves/xeen_inn2.oysav --seconds 25 --warmup 0
  one inn_mm7    tour_inn_mm7.yml    --world mm7  --save $K/saves/mm7_inn.oysav --seconds 25 --warmup 0
  for run in mm7_char xeen_char party_mm7 party_xeen inn_xeen2 inn_mm7; do
    for shot in $K/before/$run/*.png; do
      name=$(basename "$shot"); masks=""; case $run in party_*) masks=$M;; esac
      echo "$run/$name: vs BEFORE $(python3 $K/cmp.py "$shot" "$P/$run/$name" $masks 2>&1 | tail -1)"
    done
  done > "$P/summary.txt"
  echo "parity done $(date +%T)" >> "$OUT/queue_a.txt"
  # Xeen regressions, from the check tree (its root is the check tree)
  ( cd "$S" && TMPDIR=$OUT bash "$S/tools/xeen/regressions.sh" "$GAME" "$B/tests/openyamm_unit_tests" ) > "$OUT/xeen_regressions.log" 2>&1
  echo "xeen regressions exit $? $(date +%T)" >> "$OUT/queue_a.txt"
else
  ( cd "$S" && OPENYAMM_BIN=$GAME bash tests/scenarios/coop/run.sh ) > "$OUT/coop.log" 2>&1
  echo "coop exit $? $(date +%T)" >> "$OUT/queue_b.txt"
  ( cd "$S" && OPENYAMM_BIN=$GAME COOP_LINE="40 10 0" bash tests/scenarios/coop/run.sh ) > "$OUT/coop_line.log" 2>&1
  echo "coop line exit $? $(date +%T)" >> "$OUT/queue_b.txt"
  ES_ROOT=$S/assets_dev ES_SUITE=R36_final bash "$S/level_generation/projects/hesper_hive/lanes/ES/hesper_suite.sh" "$GAME" \
    > "$OUT/hesper_suite.log" 2>&1
  echo "hesper suite exit $? $(date +%T)" >> "$OUT/queue_b.txt"
fi
