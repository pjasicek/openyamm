#!/bin/bash
# Frame cost of Time Stop's screen: a visible run at New Sorpigal's gate (tours/perf.yml: 10 s without, then a 10 s
# stop at skill 35 with its creation and shatter), the per-second FPS printed by --show-fps. Pass extra --set options
# (e.g. every post effect off) after a label: run_perf.sh <label> [--set ...].
R=/home/pjasicek/github/OpenYAMM
D=$R/level_generation/ui/arcane_school_20261207/time_stop_vfx
label=${1:-default}
shift
export TMPDIR=$R/build/tmp_arcane/vfx/tmp
mkdir -p "$TMPDIR" "$D/captures/perf"
"$R/tools/heavy.sh" 6 "$R/tools/run_game.sh" --isolated "timestop_perf_$label" --visible --show-fps \
    --world mm6 --map oute3.odm --position -9728 -11319 161 --yaw-radians 1.5708 --pitch-degrees -6 \
    --set "debug.menu_input_tour_path=$D/tours/perf.yml" "$@" --seconds 40 > "$D/captures/perf/$label.log" 2>&1
echo "exit $?"
grep -n "FPS\|fps\|Menu tour" "$D/captures/perf/$label.log" | head -80
