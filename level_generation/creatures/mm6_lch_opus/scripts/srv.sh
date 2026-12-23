#!/bin/bash
# srv.sh <script.py> [args]: a Blender step on the second machine, here if it is busy; CAP=GB
P=/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm6_lch_opus; W=$P/../opus_wave; export TMPDIR=$P/work/tmp; s=$1; shift; C=(/snap/bin/blender --background --factory-startup --threads 6 --python $P/scripts/$s -- "$@")
CAP=${CAP:-6} $W/on_server.sh env TMPDIR=$P/work/tmp "${C[@]}"; rc=$?; [ $rc = 75 ] && { $W/heavy3.sh ${CAP:-6} "${C[@]}"; rc=$?; }; exit $rc
