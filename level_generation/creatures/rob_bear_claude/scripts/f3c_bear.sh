#!/usr/bin/env bash
# F3c uses the existing F3b UV blend with the right heel cap, F3b fur and v6
# animations. Rebuild under the current bear lease. Do not install here.
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
c=$(dirname "$p")
if [[ ${F3_BEAR_SLOT:-0} != 1 ]]; then
    exec "$c/rise_of_baa/scripts/heavyslot.sh" 16 env F3_BEAR_SLOT=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 bash "$0" "$@"
fi
w=$p/work/f3c
g=$p/review/gates
cmp "$p/textures/bear_basecolor.png" "$w/bear_basecolor_f3b.png"
if [[ ${1:-} != --gates-only ]]; then
    bash "$s/build_runtime.sh" "$p/work/uv_f3.blend" "$p/work/anim_v6.blend" > "$w/build.log" 2>&1
fi
grep -E 'WRISTS|ROUND|LADDER|WINDING|escaping|stretching|CORPSE|corpse' "$w/build.log" | cut -c1-160
bash "$s/gates.sh"
"$c/claude_shared/gltf_venv/bin/python" "$c/rise_of_baa/scripts/graft_seam_gate.py" "$p/export/rob_bear.glb" \
    --zone L_wrist:ForeArm_L,FrontPaw_L --zone R_wrist:ForeArm_R,FrontPaw_R \
    --zone L_heel:Shin_L,HindPaw_L --zone R_heel:Shin_R,HindPaw_R > "$g/graft_seam.txt" 2>&1
echo '== graft seam (F3c)' >> "$g/summary.txt"
grep '^SEAM' "$g/graft_seam.txt" >> "$g/summary.txt"
cp "$g/summary.txt" "$g/summary_f3c.txt"
python3 "$s/f3c_check.py" | tee "$w/check.log"
sha256sum "$p/export/rob_bear.glb"

