#!/usr/bin/env bash
# remote.sh <command...>: on the second machine; while it is full, tries again every 15 s (the memory guard of this PC blocks local jobs for long stretches). LOCAL=1 runs here.
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m170_opus; export TMPDIR=$D/work/tmp
[ -n "$LOCAL" ] && exec bash $D/../opus_wave/heavy3.sh ${GB:-6} "$@"
for i in $(seq 1 ${TRIES:-120}); do bash $D/../opus_wave/on_server.sh "$@"; r=$?; [ $r = 75 ] || exit $r; sleep 15; done; echo "server full for too long"; exit 75
