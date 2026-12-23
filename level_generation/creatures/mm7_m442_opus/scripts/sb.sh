#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m442_opus/work/tmp      # /tmp is at its quota
# One render job: first on the second machine (one slot for everybody), here when that is busy. sb.sh script.py args...
D=$(dirname "$(realpath "$0")"); s=$1; l="$D/../work/logs/sb_${s%.py}_$$.log"; "$D/../../opus_wave/server_blender.sh" mm7_m442_opus -- --python "$D/$s" -- "${@:2}" > "$l" 2>&1; c=$?
if [[ $c == 75 ]]; then "$D/b.sh" "$*"; else echo "== server: $* -> $c"; grep -v -E '^(Fra:|Saved:|Time:|$)|INFO|DEBUG|Blender' "$l" | tail -${TAIL:-12}; exit $c; fi
