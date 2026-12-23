#!/usr/bin/env bash
# bl.sh <cap GB> <script.py> [args]: one Blender script of this project through the shared gate. Full log in work/logs/.
D=$(dirname "$(realpath "$0")"); export TMPDIR=$(realpath "$D/../work/tmp"); export BLENDER_USER_EXTENSIONS=/home/pjasicek/.config/blender/5.2/extensions; c=$1; s=$2; shift 2; j="$s $*"; l="$D/../work/logs/$(printf %s "$j" | tr -c 'A-Za-z0-9' _ | tail -c 90).log"
r=75; case $s in head.py|skin.py|shot.py|tshot.py|repaint_views.py|strips_np.py|garments.py|low.py|rig.py|gate.py|holes.py|see_through.py) for k in $(seq "${TRIES:-40}"); do "$D/../../opus_wave/server_blender.sh" mm8_lizardman_peasant_opus -- --python "$D/$s" -- "$@" > "$l" 2>&1; r=$?; [[ $r == 75 ]] || break; sleep 8; done;; esac      # pictures: the second machine first
[[ $r == 75 ]] && { "$D/../../opus_wave/heavy3.sh" "$c" timeout "${LIMIT:-600}" /snap/bin/blender --background --factory-startup ${GPU:+--gpu-backend $GPU} --threads 6 --python-exit-code 1 --python "$D/$s" -- "$@" > "$l" 2>&1; r=$?; }
echo "== $j -> $r"; grep -v -E '^(Fra:|Saved:|Time:|$)|INFO|DEBUG|^[0-9:.]+ +(render|blend)|Blender (quit|5)' "$l" | tail -"${TAIL:-12}"; exit $r
