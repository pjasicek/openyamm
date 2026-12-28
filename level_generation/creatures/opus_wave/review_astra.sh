#!/usr/bin/env bash
# review_astra.sh <model> <round>: Astra as the third reviewer (REVIEW_PANEL.md). Waits until the review is finished; run it as one background command.
# Report: <P>/review/panel<round>/astra.md. The session id is kept in <P>/review/astra_session.txt and resumed in later rounds.
set -u
W="$(cd "$(dirname "$0")" && pwd)"; C="$(dirname "$W")"; M=$1; N=$2; P="$C/${M}_opus"; [ -d "$P" ] || P="$C/${M}_astra"
Q="$P/review/panel$N"; ID="$P/review/astra_session.txt"; [ -s "$Q/TASK.md" ] || { echo "missing: $Q/TASK.md" >&2; exit 2; }
T="You are the reviewer 'astra'. Read $W/REVIEW_PANEL.md, section 2, and $Q/TASK.md. Review this character, write your report to $Q/astra.md, change nothing else, then stop."
O=(-m gpt-6.3-astra -c model_reasoning_effort=xhigh -c approval_policy=never); cd "$C/../.." || exit 1; mkdir -p "$Q/astra"
if [ -s "$ID" ]; then
    "$C/claude_shared/codex_slot.sh" codex exec resume "$(cat "$ID")" "$T It is a recheck: the merged list of the last round is $P/review/panel$((N-1))/panel.md." "${O[@]}" -c sandbox_mode=danger-full-access -o "$Q/astra/last_message.md" > "$Q/astra/run.log" 2>&1 < /dev/null
else
    "$C/claude_shared/codex_slot.sh" codex exec "${O[@]}" -s danger-full-access -o "$Q/astra/last_message.md" "$T" > "$Q/astra/run.log" 2>&1 < /dev/null
fi
r=$?; [ -s "$ID" ] || grep -m1 -oiE 'session id: *[0-9a-f-]{36}' "$Q/astra/run.log" | grep -oE '[0-9a-f-]{36}' > "$ID"
if [ -s "$Q/astra.md" ]; then tail -1 "$Q/astra.md"; else echo "no report (exit $r), see $Q/astra/run.log" >&2; exit 1; fi
