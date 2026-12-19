#!/bin/bash
# One Astra round, run as a single background command:
#   lead_round.sh <round> <brief file, relative to the project> [session id to resume]
# Saves the worker's PID in astra_<round>.pid and returns when that worker has ended.
set -eu
cd "$(dirname "$0")/../../../.."
export P=$PWD/level_generation/creatures/mm6_sor1_astra
export R=$1 B=$2 S=${3:-}
if [ -e "$P/astra_$R.pid" ]; then echo "round $R was already started"; exit 1; fi
setsid nohup bash -c '
echo $$ > "$P/astra_$R.pid"
slot=level_generation/creatures/claude_shared/codex_slot.sh
common=(-m gpt-6.3-astra -c model_reasoning_effort=xhigh -c approval_policy=never -o "$P/astra_last_message_$R.md")
if [ -n "$S" ]; then
    exec $slot codex exec resume "$S" "Read $P/$B and do it, then stop." "${common[@]}" -c sandbox_mode=danger-full-access
fi
exec $slot codex exec "${common[@]}" -s danger-full-access "You are Astra. Read $P/$B and do stage 1 completely, then stop."
' > "$P/astra_run_$R.log" 2>&1 < /dev/null &
until [ -s "$P/astra_$R.pid" ]; do sleep 0.2; done
tail --pid="$(cat "$P/astra_$R.pid")" -f /dev/null
echo "round $R ended"
grep -m1 -i 'session id' "$P/astra_run_$R.log" || true
tail -c 3000 "$P/astra_last_message_$R.md" 2>/dev/null || tail -c 2000 "$P/astra_run_$R.log"
