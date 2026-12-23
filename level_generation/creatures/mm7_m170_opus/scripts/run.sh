#!/usr/bin/env bash
# run.sh "script args" ... : a chain of Blender scripts ("py:script args" = plain Python) in one slot of the second machine. Stops at the first error.
D=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m170_opus; mkdir -p $D/work/tmp
CAP=${CAP:-4} exec bash "$D/scripts/remote.sh" env LIMIT=${LIMIT:-900} TAIL=${TAIL:-14} IN_SLOT=1 TMPDIR=$D/work/tmp bash "$D/scripts/seq.sh" "$@" 2> >(grep -v "server busy" >&2)
