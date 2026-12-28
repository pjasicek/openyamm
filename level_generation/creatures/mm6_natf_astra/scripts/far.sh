set -eu
S="$(dirname "$(realpath "$0")")"
D="$S/../review/stop_a"
C="$S/../.."
"$C/claude_shared/meshlab_venv/bin/python" "$S/far.py" "$@" > "$S/../work/far.log"
"$C/lod_repair_claude/venv/bin/python" "$S/far_uv.py" "$@" >> "$S/../work/far.log"
