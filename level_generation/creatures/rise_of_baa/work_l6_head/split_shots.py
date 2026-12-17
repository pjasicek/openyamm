"""One-off: move the viewer/check/shots tail of l6_head_dryrun.sh into l6_head_review_shots.sh (re-runnable without a
rebuild); l6_head_dryrun.sh calls it."""
from pathlib import Path

S = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/scripts')
p = S / 'l6_head_dryrun.sh'
lines = p.read_text().splitlines(keepends=True)
start = next(i for i, l in enumerate(lines) if l.startswith('python3 "$S/l6_head_dryrun_viewer.py"'))
tail = lines[start:]
head = lines[:start]
assert tail[-1].startswith('echo "SHEET')
shots = S / 'l6_head_review_shots.sh'
shots.write_text('''#!/usr/bin/env bash
# Lane L6: scratch viewer, check_viewer.mjs, head shots, neck close-ups (l6_neck_shots.py) and a sheet for a head side
# build already in <project>/work/<sub>/export/rob_<f>.glb (l6_head_dryrun.sh calls this; re-runnable on its own).
# Usage: l6_head_review_shots.sh <family> <head_dryrun|head_review>
set -euo pipefail
f=$1; SUB=$2
MODE=$([ "$SUB" = head_review ] && echo meshy || echo standin)
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_${f}_claude
D=$P/work/$SUB
mkdir -p "$D/shots"
''' + ''.join(tail))
shots.chmod(0o755)
p.write_text(''.join(head) + 'bash "$S/l6_head_review_shots.sh" "$f" "$SUB"\n')
print('split', len(tail), 'lines')
