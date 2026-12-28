#!/usr/bin/env bash
# run.sh <cap GB> "script.py args" ["script.py args" ...]: Blender steps of scripts/paint at the same time, through the lead's queue
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m440_astra; cap=$1; shift
exec $P/../opus_wave/leadf_heavy.sh mm8_m440 $cap bash $P/scripts/paint/par.sh "$@"
