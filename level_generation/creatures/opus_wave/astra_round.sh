#!/usr/bin/env bash
# astra_round.sh <model> <round> <prompt file>: one round of lead E's Codex worker for <model>, in the project <model>_astra/.
# Round 1 starts a new session and later rounds resume the id in work/session_id. Returns when the round ends. PID: astra_s<round>.pid
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures
export P="$C/$1_astra" N="$2" T; T="$(cat "$3")" || exit 1
[ -d "$P" ] && [ ! -e "$P/astra_s$N.pid" ] || { echo "no project, or round $N was started before"; exit 1; }
export S=""; [ "$N" = 1 ] || S="$(cat "$P/work/session_id")" || exit 1
cd /home/pjasicek/github/OpenYAMM || exit 1
O=(-m gpt-6.3-astra -c model_reasoning_effort=xhigh -c approval_policy=never)
if [ "$N" = 1 ]; then A=(codex exec "${O[@]}" -s danger-full-access -o "$P/astra_last_message_s$N.md" "$T")
else A=(codex exec resume "$S" "$T" "${O[@]}" -c sandbox_mode=danger-full-access -o "$P/astra_last_message_s$N.md"); fi
setsid nohup bash -c 'echo $$ > "$P/astra_s$N.pid"; exec "$@"' _ "$C/claude_shared/codex_slot.sh" "${A[@]}" > "$P/astra_run_s$N.log" 2>&1 < /dev/null &
until [ -s "$P/astra_s$N.pid" ]; do sleep 0.2; done
if [ "$N" = 1 ]; then
  for _ in $(seq 600); do
    S="$(grep -m1 -oiP 'session id: \K[0-9a-f-]{36}' "$P/astra_run_s1.log")" && { echo "$S" > "$P/work/session_id"; break; }
    kill -0 "$(cat "$P/astra_s1.pid")" 2>/dev/null || break; sleep 1
  done
fi
tail --pid="$(cat "$P/astra_s$N.pid")" -f /dev/null
echo "round $N of $1 ended; session $(cat "$P/work/session_id" 2>/dev/null)"; tail -c 6000 "$P/astra_last_message_s$N.md"
