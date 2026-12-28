#!/usr/bin/env bash
# leadf_run.sh <model> <round> <brief file>: one round of lead F's Astra worker (Codex gpt-6.3-astra, xhigh). The first round starts the session and writes
# its id to <P>/work/session_id; later rounds resume it. Blocks until the round ends. Log <P>/astra_run_s<round>.log, PID <P>/astra_s<round>.pid,
# answer <P>/astra_last_message_s<round>.md. Interrupt: check the PID with ps, then SIGINT to that Codex process only.
set -eu
M=$1; N=$2; B=$3; R=/home/pjasicek/github/OpenYAMM; P=$R/level_generation/creatures/${M}_astra; S=$P/work/session_id
[ -f "$B" ] || { echo "no brief $B" >&2; exit 2; }
cd "$R"; export TMPDIR=$P/work/tmp; mkdir -p "$TMPDIR"
export PIDFILE=$P/astra_s$N.pid; : > "$PIDFILE"
F=(-m gpt-6.3-astra -c model_reasoning_effort=xhigh -c approval_policy=never -o "$P/astra_last_message_s$N.md")
if [ -s "$S" ]; then A=(codex exec resume "$(cat "$S")" "Read $B and do it, then stop." "${F[@]}" -c sandbox_mode=danger-full-access)
else A=(codex exec "${F[@]}" -s danger-full-access "You are Astra. Read $B and do it completely up to the stop it names, then stop."); fi
setsid nohup bash -c 'echo $$ > "$PIDFILE"; exec level_generation/creatures/claude_shared/codex_slot.sh "$@"' _ "${A[@]}" > "$P/astra_run_s$N.log" 2>&1 < /dev/null &
until [ -s "$PIDFILE" ]; do sleep 0.2; done
if [ ! -s "$S" ]; then
    for _ in $(seq 120); do I=$(sed -n 's/^session id: *//p' "$P/astra_run_s$N.log" | head -1); [ -n "$I" ] && { echo "$I" > "$S"; break; }; sleep 1; done
fi
tail --pid="$(cat "$PIDFILE")" -f /dev/null
echo "$M round $N ended"; tail -c 1500 "$P/astra_last_message_s$N.md" 2>/dev/null || tail -c 1500 "$P/astra_run_s$N.log"
