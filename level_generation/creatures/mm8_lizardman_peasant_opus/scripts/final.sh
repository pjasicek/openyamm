#!/usr/bin/env bash
# final.sh: GLB, checks on it, candidate for the game (installs nothing)
P=$(dirname "$(dirname "$(readlink -f "$0")")"); export TMPDIR=$P/work/tmp; G=$P/export/mm8_lizardman_peasant.glb
bash $P/scripts/build.sh nomaps || exit 1
$P/../claude_shared/gltf_venv/bin/python -B $P/../opus_wave/check_glb.py $G 2>&1 | tail -25
$P/../claude_shared/gltf_venv/bin/python -B $P/scripts/verify_glb.py $G 2>&1 | tail -9
bash $P/scripts/candidate.sh
