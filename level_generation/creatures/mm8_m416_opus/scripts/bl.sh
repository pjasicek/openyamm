#!/bin/bash
# bl.sh <cap GB> <script.py> [args]: a Blender step on the server, else here
P=$(cd "$(dirname "$0")/.." && pwd); O=$P/../opus_wave; export TMPDIR=$P/work/tmp; c=$1; s=$2; shift 2; C="/snap/bin/blender --background --factory-startup --python-exit-code 1 --python $P/scripts/$s -- $*"
CAP=$c bash $O/on_server.sh $C; r=$?; if [ $r = 75 ]; then bash $O/heavy3.sh $c $C; r=$?; fi; exit $r
