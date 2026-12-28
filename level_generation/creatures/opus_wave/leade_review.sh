#!/usr/bin/env bash
# leade_review.sh <model> <scope 1|2|3> <pass>: one of lead E's three final reviewers, Astra (gpt-6.3-astra, xhigh; user, 27 December 2026).
# Scopes: FINAL_REVIEW.md. Needs <P>/review/final/TASK.md (facts only, no opinions). Start all three at once, each as one background command.
# Pass 1 starts a fresh session per scope; later passes resume it (id in <P>/review/final/session_<scope>.txt).
# Report: <P>/review/final/reviewer_<scope>.md, later passes reviewer_<scope>_pass<pass>.md. Fails if there is no report or if ready/ was changed.
set -u
C=/home/pjasicek/github/OpenYAMM/level_generation/creatures; W="$C/opus_wave"
[ $# = 3 ] || { echo "usage: leade_review.sh <model> <scope 1|2|3> <pass>" >&2; exit 2; }
M=$1 S=$2 N=$3; P="$C/${M}_astra"; Q="$P/review/final"; ID="$Q/session_$S.txt"; L="$P/work/final/r$S"
[ -s "$Q/TASK.md" ] || { echo "missing: $Q/TASK.md" >&2; exit 2; }
R="$Q/reviewer_$S.md"; [ "$N" = 1 ] || R="$Q/reviewer_${S}_pass$N.md"
[ ! -e "$R" ] || { echo "report exists already: $R" >&2; exit 2; }
mkdir -p "$L" "$Q/r$S"
sums() { find "$P/ready" -type f -print0 | sort -z | xargs -0 sha256sum; }
sums > "$L/ready_before_$N.txt"
T="You are final reviewer $S of three for the creature $M, project folder $P. Read $W/REVIEWER_BRIEF.md, $W/FINAL_REVIEW.md (your scope is number $S) and $Q/TASK.md, and follow them. \
Differences from the brief: use SET=leade instead of SET=leadf; run heavy jobs (Blender, game) only through $W/lane_e.sh server|local <cap GB> <command>, and call leadf_film.py through it directly instead of leadf_film.sh. \
Scratch goes to $L, proof pictures to $Q/r$S/. Start no other agents or codex sessions. Do not read the reports of the other reviewers. Open every picture you judge at full size. Change nothing in the model. Write your report to $R, then stop."
[ "$N" = 1 ] || T="$T This is pass $N: the model was repaired. The lead's merged list of the last pass is $Q/merged_$((N-1)).md. For each finding of your own scope say fixed or still there, with a NEW picture, then look for anything the repair broke and for faults you missed."
O=(-m gpt-6.3-astra -c model_reasoning_effort=xhigh -c approval_policy=never); cd /home/pjasicek/github/OpenYAMM || exit 1
if [ "$N" != 1 ]; then
    [ -s "$ID" ] || { echo "no session to resume: $ID" >&2; exit 2; }
    "$C/claude_shared/codex_slot.sh" codex exec resume "$(cat "$ID")" "$T" "${O[@]}" -c sandbox_mode=danger-full-access -o "$L/last_message_$N.md" > "$L/run_$N.log" 2>&1 < /dev/null
else
    "$C/claude_shared/codex_slot.sh" codex exec "${O[@]}" -s danger-full-access -o "$L/last_message_1.md" "$T" > "$L/run_1.log" 2>&1 < /dev/null
fi
r=$?
[ -s "$ID" ] || grep -m1 -oiE 'session id: *[0-9a-f-]{36}' "$L/run_1.log" | grep -oE '[0-9a-f-]{36}' > "$ID"
sums | cmp -s - "$L/ready_before_$N.txt" || { echo "WARNING: ready/ changed during the review of $M, scope $S" >&2; exit 3; }
[ -s "$R" ] || { echo "no report (exit $r), see $L/run_$N.log" >&2; exit 1; }
echo "$M scope $S pass $N: $R"; tail -c 3000 "$L/last_message_$N.md"
