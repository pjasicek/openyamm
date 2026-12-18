#!/usr/bin/env bash
# Record a map load on a private virtual display (software rendering), so the loading screen can be seen: the
# game's own screenshots start only after the loading overlay has closed.
#   tools/heavy.sh 6 level_generation/ui/loading_hires_20261218/capture_loading.sh \
#       <world> <map> <out.mkv> [seconds] [run_game.py options]
# An empty <map> starts on the map of a save given with --save.
set -uo pipefail
world="$1"; map="$2"; out="$3"; seconds="${4:-90}"; extra=("${@:5}")
[[ -n "$map" ]] && extra+=(--map "$map")
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/../../.." && pwd)"
export SDL_AUDIODRIVER=dummy SDL_VIDEODRIVER=x11 LIBGL_ALWAYS_SOFTWARE=1
pids=()
cleanup()
{
    trap - EXIT INT TERM HUP
    for pid in "${pids[@]}"; do
        kill "$pid" 2>/dev/null
    done
    wait 2>/dev/null
}
trap cleanup EXIT
trap 'cleanup; exit 130' INT TERM HUP

# Xvfb picks a free display itself, so parallel recordings never share one, and reports it once it is ready.
coproc xvfb { exec Xvfb -displayfd 1 -screen 0 1600x1200x24 -nolisten tcp 2> /dev/null; }
pids+=("$xvfb_PID")
read -r -t 20 number <&"${xvfb[0]}" || { echo "Xvfb did not start"; exit 1; }
export DISPLAY=":$number"
ffmpeg -y -loglevel error -f x11grab -framerate 10 -video_size 1600x1200 -i "$DISPLAY" -t "$seconds" \
    -c:v libx264 -preset ultrafast -qp 12 "$out" < /dev/null &
ffmpeg_pid=$!
pids+=($ffmpeg_pid)
cd "$root"
timeout -k 10 "$seconds" ./tools/run_game.sh --isolated "loadcap_$world" --world "$world" --visible \
    --seconds 3 --warmup 1 "${extra[@]}" > "${out%.*}.log" 2>&1
echo "game exit $?"
# Let the recording finish its file.
kill -INT "$ffmpeg_pid" 2>/dev/null
wait "$ffmpeg_pid" 2>/dev/null
exit 0
