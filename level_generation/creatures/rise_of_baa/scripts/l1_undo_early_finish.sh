#!/bin/bash
# Lane L1, 2026-12-10: l1_r_finish.py ran on devotee and prophet while their Codex RUN 2 was still running (the
# watcher had timed out). Put the unfitted files back and remove the finish outputs, so the finish runs again
# cleanly after Codex's own selection.
set -eu
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
D=$C/rob_devotee_claude/references_hd
P=$C/rob_prophet_claude/references_hd
cp "$D/raw/prefit/04_right.png" "$D/04_right.png"
rm -f "$D/raw/prefit/04_right.png" "$D/outline_fit.json" "$D/gate_sheet.png" "$D/raw/outline_fit_overlay.png"
for v in 01_front 02_back 03_left 04_right; do
    cp "$P/raw/prefit/$v.png" "$P/$v.png"
    rm -f "$P/raw/prefit/$v.png"
done
rm -f "$P/outline_fit.json" "$P/gate_sheet.png" "$P/raw/outline_fit_overlay.png"
rmdir "$D/raw/prefit" "$P/raw/prefit"
echo restored
