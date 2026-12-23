#!/usr/bin/env bash
export TMPDIR=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m246_opus/work/tmp
# chain.sh <cap GB> "<script args>" ...: a chain of Blender steps in one wave slot
D=$(dirname "$(realpath "$0")"); c=$1; shift; exec "$D/../../opus_wave/heavy3.sh" "$c" bash "$D/chain_inner.sh" "$@"
