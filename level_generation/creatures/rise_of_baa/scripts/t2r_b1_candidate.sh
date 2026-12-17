#!/usr/bin/env bash
# T -> R phase, lane B1: a family's R candidate from its finished paints (t2r_b1_paint.sh, l6_head_paint.sh) to the
# review: t2r_b1_build.sh (body 2K + 1K head set) -> l6_lod.sh (far LODs, through heavyslot 16) -> t2r_viewer.py
# (viewer from the export while the composite row still says installed) -> t2r_before_shots.py after (shots with the
# T version's specs, before/after sheets) -> l6_gates.sh (through heavyslot 16) -> clips_unchanged against the T export.
# Each step's output in work/t2r_candidate_<label>.log.
# Usage: t2r_b1_candidate.sh <family> <label> "<paints>" <a> <b> <c> [<head a> <head b> <head c>]
set -uo pipefail
f=$1; label=$2; shift 2
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_${f}_claude
tok=$(cut -d' ' -f5 "$P/work/before_t2r/lease_t2r.txt")
L=$P/work/t2r_candidate_$label.log
: > "$L"
step() { echo "== $* $(date +%H:%M:%S)" | tee -a "$L"; }
step build
bash "$S/t2r_b1_build.sh" "$f" "$@" >> "$L" 2>&1 || { echo "build failed" | tee -a "$L"; exit 1; }
step lod
bash "$S/heavyslot.sh" 16 bash "$S/l6_lod.sh" "$f" >> "$L" 2>&1 || { echo "lod failed" | tee -a "$L"; exit 1; }
step viewer
python3 "$S/t2r_viewer.py" "$f" >> "$L" 2>&1 || { echo "viewer failed" | tee -a "$L"; exit 1; }
step shots
python3 "$S/t2r_before_shots.py" "$f" after >> "$L" 2>&1 || { echo "shots failed" | tee -a "$L"; exit 1; }
step gates
bash "$S/heavyslot.sh" 16 bash "$S/l6_gates.sh" "$f" "$tok" >> "$L" 2>&1
step clips
for t in "$P"/work/before_t2r/rob_${f}*_t.glb; do
    python3 "$S/clips_unchanged.py" "$t" "$P/export/rob_$f.glb" > "$P/review/gates/final/clips_vs_t.txt" 2>&1
    echo "clips_unchanged vs $(basename "$t") rc $?" | tee -a "$L"
    tail -3 "$P/review/gates/final/clips_vs_t.txt" | tee -a "$L"
done
step done
sha256sum "$P/export/rob_$f.glb" | tee -a "$L"
