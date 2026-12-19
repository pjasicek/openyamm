#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(dirname "$s")"
root="$(realpath "$p/../../..")"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$p/work"
review="$p/review/s4"
body="$p/export/mm6_sor1_astra.glb"
staff="$p/export/mm6_sor1_staff_astra.glb"
heavy="$root/tools/heavy.sh"
shared="$p/../claude_shared"
bash "$s/rebuild.sh" wrist "$body" "$review/wrist.csv" > "$review/wrist.txt"
if grep FAIL "$review/wrist.txt"; then exit 1; fi
"$heavy" 6 python3 -B "$shared/postprocess/gait_gate.py" --world mm6 --model mm6_sor1.glb --candidate "$body" \
    --set walking=Walking --set run=Jog --set stride_length=1.560 --set run_stride_length=2.280 > "$review/gait.txt"
grep PASSED "$review/gait.txt"
"$heavy" 6 python3 -B "$shared/texture_quality.py" "$body" --json "$review/uv.json"
for model in "$body" "$staff"; do
    "$heavy" 5 python3 -B "$root/level_generation/decorations/mm8_3d/animated/scripts/check_winding.py" "$model" | tee "$review/$(basename "$model").winding.txt"
done
for name in bulge stride; do "$heavy" 6 python3 -B "$s/$name.py" "$body" > "$review/$name.log"; done
"$heavy" 8 python3 -B "$s/gate4.py"
