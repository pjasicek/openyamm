#!/bin/bash
# Lead: resume the one Astra session for a round. Usage: astra_round.sh <round tag> <brief path relative to P>
set -u
R=/home/pjasicek/github/OpenYAMM
P=$R/level_generation/creatures/mm7_m342_astra
SID=01a28d6c-6aa6-7072-9f94-4e8396fced86
TAG=$1
BRIEF=$P/$2
cd "$R"
export P TAG BRIEF SID
setsid nohup bash -c 'echo $$ > "$P/astra_$TAG.pid"; exec level_generation/creatures/claude_shared/codex_slot.sh \
  codex exec resume "$SID" "Read $BRIEF and do it, then stop." -m gpt-6.3-astra -c model_reasoning_effort=xhigh \
  -c approval_policy=never -c sandbox_mode=danger-full-access -o "$P/astra_last_message_$TAG.md"' \
  > "$P/astra_run_$TAG.log" 2>&1 < /dev/null &
until [ -s "$P/astra_$TAG.pid" ]; do sleep 0.2; done
PID=$(cat "$P/astra_$TAG.pid")
echo "started $TAG pid $PID"
tail --pid="$PID" -f /dev/null
echo "ASTRA_${TAG}_ENDED"
ls -la "$P/astra_last_message_$TAG.md"
