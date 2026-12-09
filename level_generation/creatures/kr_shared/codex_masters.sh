#!/usr/bin/env bash
# Lane C: run the HD-master Codex worker for one project, in a shared Codex slot.
#
#     kr_shared/codex_masters.sh <project dir> <image> [<image> ...]
#
# The images are attached in the order given (the brief's "Inputs" order); the brief is
# <project>/references_hd/CODEX_BRIEF.md and the log <project>/references_hd/codex_run.log.
# The prompt goes through stdin ("-"), so a list of -i images cannot swallow it (the
# Archivist's first run, 2026-12-05 18:45, lost its prompt that way).
set -euo pipefail
repo=/home/pjasicek/github/OpenYAMM
project=$(realpath "${1%/}")
shift
rel=${project#"$repo"/}
args=()
for image in "$@"; do
    args+=(-i "$(realpath "$image")")
done
cd "$repo"
printf 'Follow the brief in %s/references_hd/CODEX_BRIEF.md exactly. The attached images are its inputs in order. Produce the five reference images with your built-in image generation tool and save them as specified.\n' "$rel" \
    | level_generation/creatures/claude_shared/codex_slot.sh codex exec -C "$repo" -s workspace-write \
        "${args[@]}" - > "$rel/references_hd/codex_run.log" 2>&1
echo "CODEX_MASTERS_DONE $rel"
