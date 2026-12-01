#!/usr/bin/env bash
# LOD1-3 of a rigid attachment as mpqem.py steps from the installed LOD0 (vertex subsets: UVs exact), each level with
# its own rest distance cap. Usage: rigid_lods.sh <stem suffix> <node> <r1> <r2> <r3>  (caps 6 / 15 / 30 mm; texture guard off unless MP_TEX=1: the far levels are judged by outline)
set -euo pipefail
cd "$(dirname "$0")/.."; s=$1; n=$2; G="../claude_shared/gltf_venv/bin/python -W ignore"
for spec in "$3:0.006:l1" "$4:0.015:l2" "$5:0.030:l3"; do
  IFS=: read r cap tag <<< "$spec"
  SETS=$s MP_RIGID=1 MP_UV0_FREE=1 MP_TEX=${MP_TEX:-0} MP_QMIN=${MP_QMIN:-0.05} MP_DMAX=$cap timeout 1500 $G scripts/mpqem.py work/before/xeen_archer_$s.glb $n $r ${s}_$tag 2>&1 | grep -E "^STEP"
done
