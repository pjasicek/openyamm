#!/usr/bin/env bash
# One lead F wrapper invocation, at most two single-threaded checks.
set -eu
S="$(dirname "$0")"
P="$(dirname "$S")"
# Rebuild from the frozen charts, preserved paintovers and the A4 mesh.
timeout 360 /snap/bin/blender --background --factory-startup --threads 5 --python-exit-code 1 --python "$S/relief.py"
python3 "$S/stencils.py"
python3 "$S/sample.py" head body club
python3 "$S/project.py" head body club > "$P/review/stopB2/registration.txt"
python3 "$S/paint.py" head body club
python3 "$S/export.py" --painted
bash "$S/game.sh"
bash "$S/tables.sh"
bash "$S/evidence.sh"
bash "$S/gates.sh"
