#!/bin/bash
# Contact strips of the clips, as in the game (sword in his left hand). films.sh [clip ...]
S=$(dirname "$(realpath "$0")"); PY=$S/../../claude_shared/gltf_venv/bin/python; f() { $PY $S/film.py "$@" > /dev/null; }
for c in ${@:-Walking Running Sprint Attack Hit Fidget Death}; do case $c in
Walking) f Walking 0-31/4 front,left h=360 wide=2.4 ;; Running|Sprint) f $c 0-19/2 front,left h=330 wide=2.5 ;; Attack) f Attack 0-47/3 front,left,right h=330 wide=2.9 z=1.05 ;; Hit) f Hit 0-24/3 front,left h=360 wide=2.5 ;; Fidget) f Fidget 0-90/7 front,left h=360 wide=2.3 ;; Death) f Death 0-63/5 front,left h=330 wide=3.6 z=.8 ;; esac & done; wait
