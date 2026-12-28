#!/usr/bin/env bash
# board.sh <group> <out name> <views> <cell w> <cell h> <rows, comma separated or all> <frames relative to the hit, comma separated; or "even:N">: film of audition candidates -> review/stop0b/<out name>.png (OUT=review/... for another folder)
set -eu
P="$(cd "$(dirname "$0")/.." && pwd)"; T="$P/work/tmp/board_$2"
python3 "$P/scripts/board_spec.py" "$1" "$T.json" "$6" "$7"
LOCAL=1 "$P/../opus_wave/wave_heavy.sh" g 4 /snap/bin/blender -b --factory-startup -t 3 --python-exit-code 1 -P "$P/scripts/board.py" -- "${GLB:-$P/work/film/proxy_$1.glb}" "$T.json" "$P/${OUT:-review/stop0b}/$2.png" "$3" "$4" "$5" 2>&1 | grep -E 'SHEET|Error|line' | cut -c1-200
python3 "$P/scripts/board_text.py" "$P/${OUT:-review/stop0b}/$2.png"
