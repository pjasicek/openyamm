#!/bin/bash
# Run Kore intended-view batches through Codex image generation, all at once (codex_slot.sh holds it to sixteen
# Codex sessions across the PC). With no arguments every batch whose images are not all there yet runs.
#
#     views/run_batches.sh [batch ...]
set -u
cd /home/pjasicek/github/OpenYAMM
MV=level_generation/projects/web_world2/kore/views/make_views.py
if [ $# -eq 0 ]; then
    set -- $(python3 "$MV" --pending)
fi
pids=()
for b in "$@"; do
    cmd="$(python3 "$MV" --cmd "$b")"
    bash -c "$cmd" &
    pids+=($!)
    echo "started $b ($!)"
done
fail=0
for p in "${pids[@]}"; do
    wait "$p" || fail=$((fail + 1))
done
echo "done: $# batches, $fail failed"
python3 "$MV" --pending | sed 's/^/still missing: /'
