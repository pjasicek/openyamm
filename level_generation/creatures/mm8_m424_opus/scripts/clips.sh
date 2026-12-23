#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m424_opus/work/tmp; D=$(dirname "$(realpath "$0")"); "$D/../../claude_shared/gltf_venv/bin/python" -W ignore "$D/clips.py" 2>&1 | tail -${TAIL:-30} | cut -c1-520
