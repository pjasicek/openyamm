#!/usr/bin/env bash
# T -> R phase, lane B1: after a paint touch-up (head_touch.json, l6_head_paint/finalize), a quick before/after for
# review, then the full candidate: saves the previous candidate's shots (review/t2r/shots -> work/before/<label>_prev_shots),
# t2r_b1_build.sh -> t2r_viewer.py -> t2r_before_shots.py after (LOD0 shots) -> t2r_touch_pairs.py (sheets
# review/t2r/touch_<label>_<t>.png), then t2r_b1_candidate.sh <label> (LOD repair, shots again, gates, clips).
# PREV=<dir> uses an earlier saved shots folder as the "before" instead (a second touch-up round).
# Usage: t2r_b1_touch_review.sh <family> <label> "<tiers>" <build args...>
set -uo pipefail
f=$1; label=$2; tiers=$3; shift 3
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_${f}_claude
prev=${PREV:-$P/work/before/${label}_prev_shots}
mkdir -p "$prev"
[ -n "${PREV:-}" ] || cp -p "$P"/review/t2r/shots/*.png "$prev"/
echo "== quick build $(date +%H:%M:%S)"
bash "$S/t2r_b1_build.sh" "$f" "$@" > "$P/work/t2r_touch_$label.log" 2>&1 || { echo "build failed"; exit 1; }
python3 "$S/t2r_viewer.py" "$f" >> "$P/work/t2r_touch_$label.log" 2>&1 || { echo "viewer failed"; exit 1; }
echo "== quick shots $(date +%H:%M:%S)"
python3 "$S/t2r_before_shots.py" "$f" after >> "$P/work/t2r_touch_$label.log" 2>&1 || { echo "shots failed"; exit 1; }
python3 "$S/t2r_touch_pairs.py" "$f" "$prev" "$label" "${tiers// /}" head
echo "== candidate $label $(date +%H:%M:%S)"
bash "$S/t2r_b1_candidate.sh" "$f" "$label" "$@"
grep -E "^==|failed|rc |IDENTICAL|DIFFER" "$P/work/t2r_candidate_$label.log"
