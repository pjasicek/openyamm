#!/bin/bash
# Starts the five second-round Astra reviews (Codex gpt-6.3-astra, reasoning high, read-only sandbox) in the
# background through the shared Codex slots. Each writes its final message to review_<n>.md and its log to
# review_<n>.log beside this script.
set -u
here="$(cd "$(dirname "$0")" && pwd)"
repo="$(cd "$here/../../../.." && pwd)"
slot="$repo/level_generation/creatures/claude_shared/codex_slot.sh"
for n in 1 2 3 4 5; do
    prompt="You are reviewer $n of 5 in a second review round. Read $here/BRIEF.md (the rules and the report format) \
and, in $here/FOCUS.md, only the section '## $n.'. Then do the review. The repository is $repo."
    nohup "$slot" codex exec -m gpt-6.3-astra -c model_reasoning_effort=high -c approval_policy=never \
        -s read-only -C "$repo" -o "$here/review_$n.md" "$prompt" > "$here/review_$n.log" 2>&1 &
    echo "reviewer $n: pid $!"
done
