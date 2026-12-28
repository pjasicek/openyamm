#!/usr/bin/env bash
# One lead F wrapper invocation, at most two single-threaded checks.
set -eu
S="$(dirname "$0")"
P="$(dirname "$S")"

timeout 360 /snap/bin/blender --background --factory-startup --threads 6 --python-exit-code 1 --python "$S/sculpt.py" > "$P/work/tmp/sculpt.log"

python3 "$S/export.py"
python3 "$S/a4.py"
timeout 360 /snap/bin/blender --background --factory-startup --threads 3 --python-exit-code 1 --python "$S/contact.py"
