#!/bin/bash
# Run one Kreegfall concept-art batch through Codex image generation: ./run_batch.sh <batch>
set -u
cd /home/pjasicek/github/OpenYAMM
eval "$(python3 level_generation/projects/hesper_hive/concept/kreegfall_art/make_briefs.py --cmd "$1")"
