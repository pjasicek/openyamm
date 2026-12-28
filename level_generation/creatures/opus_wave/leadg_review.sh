#!/usr/bin/env bash
# leadg_review.sh <model> <round>: lead G's panel: three separate Astra reviewers (user, 27 December 2026: "make the reviewers be astra 6.3 xhigh"), side by side.
# Waits until all three are finished; run it as one background command. Reports: <P>/review/panel<round>/astra{1,2,3}.md.
# Each has its own session (<P>/review/astra<k>_session.txt), resumed in later rounds. Copy of review_astra.sh with a name per reviewer.
set -u
W="$(cd "$(dirname "$0")" && pwd)"; C="$(dirname "$W")"; M=$1; N=$2; P="$C/${M}_opus"; Q="$P/review/panel$N"
[ -s "$Q/TASK.md" ] || { echo "missing: $Q/TASK.md" >&2; exit 2; }
cd "$C/../.." || exit 1
DEEP=([1]="D (head, body shape, limb thickness)" [2]="C (every other clip)" [3]="E (paint and overall impression)")
one() {
    local k=$1 n="astra$1" id="$P/review/astra$1_session.txt" r
    local t="You are the reviewer '$n', one of three separate reviewers. Read $W/REVIEW_PANEL.md, section 2, and $Q/TASK.md. Where section 2 names reviewers by other names, this holds for you: A and B first and with most of the time, then go deepest into ${DEEP[$k]}. Your folder for films and scripts is $Q/$n/. Never read files or folders of the other reviewers. Review this character, write your report to $Q/$n.md, change nothing else, then stop."
    local o=(-m gpt-6.3-astra -c model_reasoning_effort=xhigh -c approval_policy=never); mkdir -p "$Q/$n"
    if [ -s "$id" ]; then
        "$C/claude_shared/codex_slot.sh" codex exec resume "$(cat "$id")" "$t It is a recheck: the merged list of the last round is $P/review/panel$((N-1))/panel.md. Say for every finding in it 'fixed' or 'still there' with a new picture, and look for new damage around the repairs." "${o[@]}" -c sandbox_mode=danger-full-access -o "$Q/$n/last_message.md" > "$Q/$n/run.log" 2>&1 < /dev/null
    else
        "$C/claude_shared/codex_slot.sh" codex exec "${o[@]}" -s danger-full-access -o "$Q/$n/last_message.md" "$t" > "$Q/$n/run.log" 2>&1 < /dev/null
    fi
    r=$?; [ -s "$id" ] || grep -m1 -oiE 'session id: *[0-9a-f-]{36}' "$Q/$n/run.log" | grep -oE '[0-9a-f-]{36}' > "$id"
    if [ -s "$Q/$n.md" ]; then echo "$n: $(tail -1 "$Q/$n.md")"; else echo "$n: no report (exit $r), see $Q/$n/run.log" >&2; return 1; fi
}
pids=(); for k in 1 2 3; do one $k & pids+=($!); done
r=0; for p in "${pids[@]}"; do wait "$p" || r=1; done
if [ -s "$Q/candidate/sha256.txt" ]; then (cd "$Q/candidate" && sha256sum -c --quiet sha256.txt && echo "candidate unchanged") || r=1; fi
exit $r
