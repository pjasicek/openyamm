#!/usr/bin/env bash
# clay.sh <out png, relative to the project> <part files> <options of clay.py>: grey picture.
D="$(cd "$(dirname "$0")" && pwd)"; LOCAL=1 "$D/../../opus_wave/wave_heavy.sh" g 4 /snap/bin/blender -b --factory-startup -t 3 --python-exit-code 1 -P "$D/clay.py" -- "$@" 2>&1 | grep -E "PICTURE|Error|TRI|line"
