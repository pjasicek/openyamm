#!/usr/bin/env bash
# job.sh <server cap GB> <log> <command...>: on the second machine, asking again every 15 s while it is full (20 minutes at most)
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m274_opus; export TMPDIR=$D/work/tmp CAP=$1; l=$2; shift 2
for i in $(seq 80); do $D/../opus_wave/on_server.sh env TMPDIR=$TMPDIR "$@" > "$l" 2>&1; c=$?; [[ $c == 75 ]] || exit $c; sleep 15; done; exit 75
