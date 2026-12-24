#!/usr/bin/env bash
# make_final.sh: builds work/reduce/cand/final/ (body, bow, arrow) from work/lod, work/lod0.glb and work/reduce/before. Installs nothing. Plain lods.py + assemble.py give the older, heavier far levels and shadows back.
set -euo pipefail; S=$(builtin cd "$(dirname "$0")" && pwd); W=$(builtin cd "$S/../../work/reduce" && pwd)
SHADOWS=$W/build/s1 FEET=12 bash "$S/build.sh" final '{"Tunic":[580,330,226],"Boot":[300,124,70],"Thighs":[60,48,26],"Mail":[100,70,36],"Cuff":[90,44,22],"Pauldron":[120,60,36]}' "l=1" "200 0 0" "52 0 0"
