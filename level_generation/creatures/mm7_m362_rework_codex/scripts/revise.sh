#!/usr/bin/env bash
set -eu
python3 scripts/contact.py
python3 ../mm9_peasantm1_claude/scripts/jitter_gate.py export/mm7_m362.glb work/06_clips.glb review/gates/jitter.json --side 'L= L ' --side 'R= R ' >review/gates/jitter.log
grep -qx 'JITTER fails 0' review/gates/jitter.log
python3 scripts/view.py
python3 scripts/stage.py >work/stage.log 2>&1
