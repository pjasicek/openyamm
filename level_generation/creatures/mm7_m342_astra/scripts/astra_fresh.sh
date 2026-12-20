#!/bin/bash
# Lead: start a NEW Astra session for one round (the main session's thread was taken over by the Codex app, 2026-12-19).
# Usage: astra_fresh.sh <round tag> <brief path relative to P>
set -u
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/mm7_m342_astra
TAG=$1
BRIEF=$P/$2
cd "$R"
export P TAG BRIEF
rm -f "$P/astra_$TAG.pid"
setsid nohup bash -c 'echo $$ > "$P/astra_$TAG.pid"; exec level_generation/creatures/claude_shared/codex_slot.sh \
  codex exec "You are Astra, the worker on the MM7 peasant woman model in $P (lead: Claude). Earlier rounds ran in another session; \
read $P/README.md, $P/BRIEF.md and $P/NOTES.md for the project state, then read $BRIEF and do it, then stop. Follow AGENTS.md." \
  -m gpt-6.3-astra -c model_reasoning_effort=xhigh \
  -c approval_policy=never -c sandbox_mode=danger-full-access -o "$P/astra_last_message_$TAG.md"' \
  > "$P/astra_run_$TAG.log" 2>&1 < /dev/null &
until [ -s "$P/astra_$TAG.pid" ]; do sleep 0.2; done
PID=$(cat "$P/astra_$TAG.pid")
echo "started $TAG pid $PID"
tail --pid="$PID" -f /dev/null
echo "ASTRA_${TAG}_ENDED"
ls -la "$P/astra_last_message_$TAG.md"
