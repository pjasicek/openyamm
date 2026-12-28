#!/usr/bin/env bash
# leadi_review.sh <model> <round>: lead I's review panel, three separate Astra reviewers (gpt-6.3-astra, xhigh) side by side (user, 27 December 2026: "make the reviewers be astra 6.3 xhigh").
# Run as one background command; ends when all three have finished. Reports: <P>/review/panel<round>/astra{1,2,3}.md. Session ids: <P>/review/astra{1,2,3}_session.txt, resumed in later rounds.
# A reviewer whose report of this round exists is not started again, so the command can be repeated after an interruption.
set -u
W="$(cd "$(dirname "$0")" && pwd)"; C="$(dirname "$W")"; M=$1; N=$2; P="$C/${M}_opus"; Q="$P/review/panel$N"
[ -s "$Q/TASK.md" ] || { echo "missing: $Q/TASK.md" >&2; exit 2; }
cd "$C/../.." || exit 1
O=(-m gpt-6.3-astra -c model_reasoning_effort=xhigh -c approval_policy=never)
one() {
    local R=$1 DEEP=$2 ID="$P/review/$1_session.txt" T r=0
    [ -s "$Q/$R.md" ] && { echo "$R: $(tail -1 "$Q/$R.md") (was there)"; return 0; }
    mkdir -p "$Q/$R"
    T="You are the reviewer '$R', one of three who work alone. Read $W/REVIEW_PANEL.md, section 2, and $Q/TASK.md. Answer all points; A and B come first, after them go deepest into $DEEP (this replaces the names opus1, opus2 and astra on that page). Do not open files or folders of the other reviewers. Review this character, write films and scripts only into $Q/$R/ and your report to $Q/$R.md, change nothing else, then stop."
    if [ -s "$ID" ]; then
        "$C/claude_shared/codex_slot.sh" codex exec resume "$(cat "$ID")" "$T It is a recheck: the merged list of the last round is $P/review/panel$((N-1))/panel.md. Say for every finding 'fixed' or 'still there' with a new picture, and look for new damage around the repairs." "${O[@]}" -c sandbox_mode=danger-full-access -o "$Q/$R/last_message.md" > "$Q/$R/run.log" 2>&1 < /dev/null || r=$?
    else
        "$C/claude_shared/codex_slot.sh" codex exec "${O[@]}" -s danger-full-access -o "$Q/$R/last_message.md" "$T" > "$Q/$R/run.log" 2>&1 < /dev/null || r=$?
        grep -m1 -oiE 'session id: *[0-9a-f-]{36}' "$Q/$R/run.log" | grep -oE '[0-9a-f-]{36}' > "$ID"
    fi
    if [ -s "$Q/$R.md" ]; then echo "$R: $(tail -1 "$Q/$R.md")"; else echo "$R: no report (exit $r), see $Q/$R/run.log" >&2; return 1; fi
}
one astra1 D & a=$!; one astra2 C & b=$!; one astra3 E & c=$!
s=0; wait $a || s=1; wait $b || s=1; wait $c || s=1; exit $s
