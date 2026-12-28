#!/usr/bin/env bash
# leadf_review.sh <model> <scope 1-3> <pass 1-3>: one final reviewer of lead F as Astra (Codex gpt-6.3-astra, xhigh; user, 27 Dec 2026: "make the reviewers be astra 6.3 xhigh").
# Blocks until the review ends; run it as one background command, the three scopes at once. Brief REVIEWER_BRIEF.md, scopes FINAL_REVIEW.md.
# Report <P>/review/final/reviewer_<scope>.md (pass 1) or reviewer_<scope>_pass<n>.md. The session is kept per scope and resumed in the next pass.
set -u
W="$(cd "$(dirname "$0")" && pwd)"; C="$(dirname "$W")"; M=$1; S=$2; N=$3; P="$C/${M}_astra"; F="$P/review/final"; K="$P/work/final/astra_r$S"
case "$M:$S:$N" in mm6_mer1:[123]:[123]|mm7_m470:[123]:[123]|mm7_m430:[123]:[123]|mm7_m438:[123]:[123]|mm8_m440:[123]:[123]) ;; *) echo "usage: leadf_review.sh <model of lead F> <scope 1-3> <pass 1-3>" >&2; exit 2 ;; esac
report() { if [ "$1" = 1 ]; then echo "$F/reviewer_$S.md"; else echo "$F/reviewer_${S}_pass$1.md"; fi; }
R="$(report "$N")"; E="$F/r${S}_pass$N"; ID="$K/session_id"; mkdir -p "$K/tmp" "$E"; export TMPDIR="$K/tmp"
[ -s "$P/ready/$M.glb" ] || { echo "no candidate $P/ready/$M.glb" >&2; exit 2; }
[ ! -e "$R" ] || { echo "report exists already: $R" >&2; exit 2; }
T="You are reviewer $S of three for the creature $M, scope $S. Read $W/REVIEWER_BRIEF.md and $W/FINAL_REVIEW.md completely and follow them; project folder $P, candidate $P/ready/. This is pass $N. Look yourself at every picture at full size, step through the clips frame by frame, and compare single sprite frames with single model frames. Only these differ from the brief: write the report to $R, evidence pictures to $E/, scratch to $K/. Do the work alone: start no agent and no further codex exec. Change nothing else, then stop."
[ "$N" = 1 ] || T="$T It is a recheck of a changed model: the earlier report of your scope is $(report $((N-1))). Say for each of its findings whether it is fixed, partly fixed or open, then look again at everything in your scope for what the changes broke or what was missed. Judge the new pictures, not the old verdict."
O=(-m gpt-6.3-astra -c model_reasoning_effort=xhigh -c approval_policy=never -o "$K/last_message_$N.md"); cd "$C/../.." || exit 1
if [ -s "$ID" ]; then "$C/claude_shared/codex_slot.sh" codex exec resume "$(cat "$ID")" "$T" "${O[@]}" -c sandbox_mode=danger-full-access > "$K/run_$N.log" 2>&1 < /dev/null
else "$C/claude_shared/codex_slot.sh" codex exec "${O[@]}" -s danger-full-access "$T" > "$K/run_$N.log" 2>&1 < /dev/null; fi
r=$?; [ -s "$ID" ] || grep -m1 -oiE 'session id: *[0-9a-f-]{36}' "$K/run_$N.log" | grep -oE '[0-9a-f-]{36}' > "$ID"
if [ -s "$R" ]; then echo "$M scope $S pass $N done: $R"; cat "$K/last_message_$N.md"; else echo "no report (exit $r), see $K/run_$N.log" >&2; exit 1; fi
