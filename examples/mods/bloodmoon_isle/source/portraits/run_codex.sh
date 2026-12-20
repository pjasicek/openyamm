#!/bin/bash
# One Codex image job of the moon hunter's portraits (portraits.py run <job>: identity, A or B), retried on transient
# Codex failures (model at capacity, rate limits, dropped connections). With no argument: identity, then A, then B,
# each only when its output is missing. Run it in the background.
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)" || exit 1
declare -A OUTPUT=([identity]=identity.png [A]=raw_A.png [B]=raw_B.png)
JOBS=("$@")
[ ${#JOBS[@]} -eq 0 ] && JOBS=(identity A B)

for job in "${JOBS[@]}"; do
  [ -f "$HERE/${OUTPUT[$job]}" ] && continue
  for attempt in 1 2 3 4 5 6; do
    python3 "$HERE/portraits.py" run "$job" && break
    if ! grep -qE "at capacity|Reconnecting|stream disconnected|error sending request|429|Too Many Requests|rate limit" \
        "$HERE/codex_run_$job.log"; then
      echo "Codex failed on $job without output; see $HERE/codex_run_$job.log"
      exit 1
    fi
    cp "$HERE/codex_run_$job.log" "$HERE/codex_run_$job.log.retry_$attempt"
    sleep $((60 * attempt))
  done
  [ -f "$HERE/${OUTPUT[$job]}" ] || { echo "Codex still failing on $job"; exit 1; }
done
echo "done: ${JOBS[*]}"
