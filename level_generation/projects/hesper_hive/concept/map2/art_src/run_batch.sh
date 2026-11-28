#!/bin/bash
# Run one Vharakesh concept-art batch through Codex image generation: ./run_batch.sh <batch>
set -u
cd /home/pjasicek/github/OpenYAMM
eval "$(python3 level_generation/projects/hesper_hive/concept/map2/art_src/make_briefs.py --cmd "$1")"
