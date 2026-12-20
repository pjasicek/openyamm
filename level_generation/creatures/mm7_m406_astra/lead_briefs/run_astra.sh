#!/usr/bin/env bash
# Lead launcher: run_astra.sh <round> "<prompt>" [session id]. Without a session id it starts the first round;
# with one it resumes that session. Waits until Astra ends; the PID is in astra_<round>.pid.
set -euo pipefail
cd /home/pjasicek/github/OpenYAMM
P=$PWD/level_generation/creatures/mm7_m406_astra
export P ROUND=$1 PROMPT=$2 SESSION=${3-}
setsid nohup bash -c '
echo $$ > "$P/astra_$ROUND.pid"
if [ -z "$SESSION" ]; then
  exec level_generation/creatures/claude_shared/codex_slot.sh codex exec -m gpt-6.3-astra \
    -c model_reasoning_effort=xhigh -c approval_policy=never -s danger-full-access \
    -o "$P/astra_last_message_$ROUND.md" "$PROMPT"
else
  exec level_generation/creatures/claude_shared/codex_slot.sh codex exec resume "$SESSION" "$PROMPT" -m gpt-6.3-astra \
    -c model_reasoning_effort=xhigh -c approval_policy=never -c sandbox_mode=danger-full-access \
    -o "$P/astra_last_message_$ROUND.md"
fi' > "$P/astra_run_$ROUND.log" 2>&1 < /dev/null &
until [ -s "$P/astra_$ROUND.pid" ]; do sleep 0.2; done
tail --pid="$(cat "$P/astra_$ROUND.pid")" -f /dev/null
echo "round $ROUND ended"; tail -5 "$P/astra_run_$ROUND.log"
