#!/usr/bin/env bash
# holes_all.sh: opus_wave/see_through.py on every LOD of the export, clips in groups, on the second machine (waits for a free place there), then the sums
P=$(dirname "$(dirname "$(readlink -f "$0")")"); W=$P/../opus_wave; L=${HL:-$P/work/logs/holes}; mkdir -p $L; export TMPDIR=$P/work/tmp; G=$P/export/mm8_lizardman_peasant.glb; G=${GLB:-$G}
one() { for k in $(seq 90); do $W/on_server.sh timeout 1200 /snap/bin/blender --background --factory-startup --threads 2 --python-exit-code 1 --python $W/see_through.py -- $G "$1" "${@:3}" > $L/$1_$2.log 2>&1; r=$?; [[ $r == 75 ]] || break; sleep 9; done; echo "$1 $2 exit $r"; }
for l in ${LODS:-LOD0 LOD1 LOD2 LOD3}; do one $l a Standing Walk Run Sprint Fidget & one $l b Attack Hit Death Dead & done; wait; grep -hE "HOLES|rays" $L/*.log | cut -c1-260
