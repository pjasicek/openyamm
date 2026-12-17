#!/usr/bin/env bash
# Resume tiers A and C of build <tag> from their LOD stage (their LOD1 loops had run beside B's on one lease and
# failed): after B's LOD1 loop is over (export/rob_plate_woman_b_lods_shadowfix.glb newer than its lod0), A's tail;
# after A's LOD1 loop, C's tail. Logs work/tail_<t>_<tag>.log. Usage: TOKEN=<lease> scripts/resume_ac_pw.sh <tag>
set -uo pipefail
here="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"; X="$here/export"; tag="$1"
loop_done() { [[ "$X/$1_lods_shadowfix.glb" -nt "$X/$1_lod0.glb" ]] || ! pgrep -f "lod1_seam_loop.sh $X/$1_lod0.glb" > /dev/null; }
until loop_done rob_plate_woman_b; do sleep 15; done
bash "$here/scripts/build_tail_pw.sh" a "$tag" > "$here/work/tail_a_$tag.log" 2>&1 &
pa=$!
sleep 20
until loop_done rob_plate_woman; do sleep 15; done
bash "$here/scripts/build_tail_pw.sh" c "$tag" > "$here/work/tail_c_$tag.log" 2>&1 &
pc=$!
wait "$pa"; echo "tail a exit $?"; wait "$pc"; echo "tail c exit $?"
