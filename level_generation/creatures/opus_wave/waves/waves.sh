#!/usr/bin/env bash
# waves.sh run | start <g|h|i|j> | status : starts the leads G and H, waits until both have written state/done_<x>.md, then starts I and J.
# Each lead is an interactive Claude session (account of the alias claude3d, user, 27 Dec; Opus 5.6, effort high) in its own window of the tmux session "work".
# state/resume_<x> with a session id: that conversation is continued instead of a new one.
# A lead that was started once (state/started_<x>) is never started again. "run" can be repeated after a reboot: it goes on where it was.
set -u
D="$(cd "$(dirname "$0")" && pwd)"; R="$(cd "$D/../../../.." && pwd)"; S="${STATE:-$D/state}"; mkdir -p "$S"
LOG="$S/waves.log"; T="${TMUX_SESSION:-work}"; MIN_GB="${MIN_GB:-25}"
say() { echo "$(date '+%F %T') $*" | tee -a "$LOG"; }
note() { say "$*"; notify-send -u critical "Creature waves" "$*" 2>/dev/null || true; }
start() {
    local x=$1 prompt="${PROMPT:-Read level_generation/creatures/opus_wave/waves/lead_$1.md and do it.}"
    [ -e "$S/started_$x" ] && { say "lead $x was started before"; return 0; }
    local resume=
    if [ -s "$S/resume_$x" ]; then resume="--resume $(cat "$S/resume_$x")"; prompt="Read level_generation/creatures/opus_wave/waves/RESUME_20261227.md and go on with your work as lead ${x^^}."; fi
    tmux has-session -t "=$T" 2>/dev/null || tmux new-session -d -s "$T" -c "$R"
    local pane
    pane=$(tmux new-window -d -P -F '#{pane_id}' -t "=$T:" -n "lead-$x" -c "$R" \
        "bash -ic 'CLAUDE_CONFIG_DIR=/home/pjasicek/.claude-pjasicek2 ${CLAUDE_CMD:-claude} $resume --dangerously-skip-permissions --model claude-opus-5-6 --effort high -n \"Lead ${x^^} creatures\" \"$prompt\"; exec bash'") \
        || { note "lead $x could NOT be started"; return 1; }
    echo "$pane" > "$S/started_$x"; note "lead ${x^^} started (tmux $T, window lead-$x)"
}
pair() {
    local free told=
    while free=$(df --output=avail -BG /home | tail -1 | tr -dc 0-9); [ "$free" -lt "$MIN_GB" ]; do
        [ -n "$told" ] || note "leads $1 and $2 wait: only $free GB free, $MIN_GB needed"; told=1; sleep 300
    done
    local ok=0; start "$1" || ok=1; sleep "${GAP:-20}"; start "$2" || ok=1; return $ok
}
finished() { [ -s "$S/done_$1.md" ]; }
case "${1:-}" in
    start) start "$2" ;;
    status) for x in g h i j; do echo "lead $x: started $([ -e "$S/started_$x" ] && echo yes || echo no), finished $(finished $x && echo yes || echo no)"; done; tail -5 "$LOG" 2>/dev/null ;;
    run)
        exec 9>"$S/run.lock"; flock -n 9 || { echo "already running"; exit 1; }
        pair g h 9>&- || exit 1
        gone=
        until finished g && finished h; do
            for x in g h; do
                finished $x && continue
                if ! tmux list-panes -a -F '#{pane_id}' 2>/dev/null | grep -qxF "$(cat "$S/started_$x")"; then
                    [[ $gone == *$x* ]] || note "the window of lead ${x^^} is gone and it has not finished; leads I and J keep waiting"; gone+=$x
                fi
            done
            sleep "${POLL:-60}" 9>&-
        done
        say "leads G and H have finished"; pair i j 9>&- ;;
    *) sed -n 2,6p "$0"; exit 2 ;;
esac
