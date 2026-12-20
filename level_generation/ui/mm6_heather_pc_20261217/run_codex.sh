#!/bin/bash
# One Codex image job, retried on transient failures (capacity, rate limits, dropped connections).
#   run_codex.sh <job folder, repo-relative> <brief file name> <file that marks success> <input image>...
# Inputs are paths relative to the job folder. Run from anywhere; logs go into the job folder.
REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")" && git rev-parse --show-toplevel)" || exit 1
cd "$REPO" || exit 1
JOB="$1"; BRIEF="$2"; DONE="$3"; shift 3
inputs=()
for image in "$@"; do inputs+=(-i "$JOB/$image"); done
LOG="$JOB/codex_run_${BRIEF%.md}.log"
TRANSIENT="at capacity|Reconnecting|stream disconnected|error sending request|429|Too Many Requests|rate limit"
for attempt in 1 2 3 4 5 6; do
  codex exec "Follow the brief in $JOB/$BRIEF exactly. The attached images are its inputs in order. \
Produce the image(s) with your built-in image generation tool and save them as specified." \
    -c model_reasoning_effort=medium -C "$REPO" -s workspace-write --add-dir "$HOME/.codex/generated_images" \
    -o "$JOB/codex_last_message_${BRIEF%.md}.md" "${inputs[@]}" < /dev/null > "$LOG" 2>&1
  [ -f "$JOB/$DONE" ] && exit 0
  if ! grep -qE "$TRANSIENT" "$LOG"; then
    echo "Codex failed without output; see $LOG"; exit 1
  fi
  cp "$LOG" "$LOG.retry_$attempt"
  sleep $((60 * attempt))
done
echo "Codex still failing after 6 attempts"; exit 1
