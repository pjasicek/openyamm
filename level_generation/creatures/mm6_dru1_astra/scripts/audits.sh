#!/usr/bin/env bash
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(realpath "$s/..")"
shared="$(realpath "$p/../claude_shared")"
root="$(realpath "$p/../../..")"
export OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 TMPDIR="$p/work"
m="${3:-$p/export/mm6_dru1_astra.glb}"
out="$p/review/${2:-s4b}"
case "$1" in
    wrist) bash "$s/rebuild.sh" wrist "$m" "$out/wrist.csv" > "$out/wrist.txt" ;;
    look) "$root/tools/heavy.sh" 16 timeout 480 /snap/bin/blender --background --factory-startup --threads 4 \
        --python-exit-code 1 --python "$shared/look_check.py" -- "$m" "$out/look.png" \
        --variant dru1_a --turns '0,0;45,0;-45,0;45,-20;-45,20;60,0;45,20;-45,-20' --size 480 --cols 4 > "$out/look.log" ;;
    gait) "$root/tools/heavy.sh" 16 python3 -B "$shared/postprocess/gait_gate.py" --world mm6 --model mm6_dru1.glb \
        --candidate "$m" --set walking=Walking --set run=Jog --set stride_length=1.22 --set run_stride_length=2.17 > "$out/gait.txt" ;;
esac
