#!/bin/bash
# Lane L1: run one Codex image-generation job for a family's masters through the shared Codex slots.
#
#     l1_codex.sh <project> <subdir|.> <label> <message> <input image>...
#
# Writes codex_run_<label>.log and codex_last_message_<label>.md into <project>/references_hd/<subdir>/.
set -u
REPO=/home/pjasicek/github/OpenYAMM
PROJECT=$1
SUB=$2
LABEL=$3
MSG=$4
shift 4
OUT="$REPO/level_generation/creatures/$PROJECT/references_hd/$SUB"
mkdir -p "$OUT/raw"
ARGS=()
for f in "$@"; do
    case "$f" in
        /*) ARGS+=(-i "$f") ;;
        *) ARGS+=(-i "$REPO/$f") ;;
    esac
done
"$REPO/level_generation/creatures/claude_shared/codex_slot.sh" codex exec "$MSG" \
    -c model_reasoning_effort=medium \
    -C "$REPO" -s workspace-write --add-dir "$HOME/.codex/generated_images" \
    -o "$OUT/codex_last_message_$LABEL.md" \
    "${ARGS[@]}" \
    < /dev/null > "$OUT/codex_run_$LABEL.log" 2>&1
status=$?
echo "codex $PROJECT/$SUB $LABEL exit $status"
ls -la "$OUT"
exit $status
