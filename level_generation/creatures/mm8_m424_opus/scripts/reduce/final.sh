#!/usr/bin/env bash
# final.sh: the installed reduced model from work/reduce/before/source_mm8_m424.glb (the export of scripts/lods.sh), all steps -> work/reduce/cand/${OUT:-final}/{mm8_m424,mm8_m424_dagger_opus}.glb. Installs nothing (install_reduced.sh does).
# g = budgets and bake; i = the same bake with the linings under the shoulder caps back at LOD3; c = heavier budgets, only its LOD3 shadow is used; t4 = LOD1 (body);
# then LOD1's head by the texture-aware collapse (head1.py, qem.py) and the shadow doubles joined. first.glb is the version installed on 2026-12-23 before those two steps.
set -euo pipefail
S=$(builtin cd "$(dirname "$0")" && pwd); P=$(builtin cd "$S/../.." && pwd); W=$P/work/reduce; PY="$P/../claude_shared/gltf_venv/bin/python -W ignore -B"; K=$W/cand; E=$K/${OUT:-final}; mkdir -p $E $W/build/head; N=M424
bash $S/far.sh g; bash $S/far.sh c; RED=$S/cfg/i.json $P/../lod_repair_claude/venv/bin/python -W ignore -B $S/red_line.py $W/build/g/baked.glb $K/i.glb | grep "LOD[23] [0-9]"
bash $S/lod1.sh t4 $K/i.glb $K/it4.glb
$PY $S/shadow.py $K/it4.glb $W/build/head/first.glb $N 0=$K/i.glb:${N}_LOD2_Shadow 1=$K/i.glb:${N}_LOD2_Shadow 2=$K/i.glb:${N}_LOD3_Shadow 3=$K/c.glb:${N}_LOD3_Shadow
HEADW="hair=2 top=8 face=10 mid=60 nose=150 ear=6" $PY $S/head1.py prepare $W/before/source_mm8_m424.glb $W/build/head/h.glb $W/build/head/w.npz
$PY $S/qem.py $W/build/head/h.glb $N $W/build/head/tris.npz 1322 --weights $W/build/head/w.npz | tail -1; $PY $S/head1.py put $W/build/head/first.glb $W/build/head/tris.npz:1322 $W/build/head/headed.glb
$PY $P/../opus_wave/merge_shadow_doubles.py $W/build/head/headed.glb $E/mm8_m424.glb
$PY $S/red_dagger.py $W/build/dagger m 2 3; cp $W/build/dagger/mm8_m424_dagger_opus.glb $E/; sha256sum $W/build/head/first.glb $E/*.glb
