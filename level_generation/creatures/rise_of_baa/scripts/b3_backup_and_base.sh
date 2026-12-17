#!/usr/bin/env bash
# Lane B3 (T2R): back up each family's installed T export to work/before_t2r/ (rob_<family>_t.glb, plus props), copy
# the base's source GLB from assets_source (never assets_dev) into base/, record sha256, and measure the base UVs with
# texture_quality.py. Read only on assets_source. Usage: b3_backup_and_base.sh [family...]
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
declare -A BASE=([dragon]=worlds/mm7/models/mm7_m182 [drake]=worlds/mm8/models/mm8_m560
                 [skeleton]=worlds/mm7/models/mm7_m398 [earth_elemental]=worlds/mm8/models/mm8_m504
                 [zombie]=worlds/mm7/models/mm7_m438)
fams=("$@")
[[ ${#fams[@]} -eq 0 ]] && fams=(dragon drake skeleton earth_elemental zombie)
for f in "${fams[@]}"; do
    p=$C/rob_${f}_claude
    b=${BASE[$f]}
    s=$(basename "$b")
    mkdir -p "$p/work/before_t2r" "$p/base" "$p/review/uv_base"
    t=$p/work/before_t2r/rob_${f}_t.glb
    [[ -f $t ]] || cp -p "$R/assets_source/engine/models/rob_$f.glb" "$t"
    if [[ $f == zombie ]]; then
        tf=$p/work/before_t2r/rob_zombie_forearm_t.glb
        [[ -f $tf ]] || cp -p "$R/assets_source/engine/models/rob_zombie_forearm.glb" "$tf"
    fi
    for y in "$R/assets_source/engine/models/rob_$f.cook.yml"; do
        [[ -f $y ]] && cp -p "$y" "$p/work/before_t2r/rob_${f}_t.cook.yml"
    done
    [[ -f $p/base/$s.glb ]] || cp -p "$R/assets_source/$b.glb" "$p/base/$s.glb"
    sha256sum "$p/base/$s.glb" "$p/work/before_t2r/"*.glb > "$p/work/before_t2r/SHA256SUMS"
    echo "== $f"
    cat "$p/work/before_t2r/SHA256SUMS"
    python3 "$C/claude_shared/texture_quality.py" "$p/base/$s.glb" --json "$p/review/uv_base/texq_base.json" \
        --heatmap "$p/review/uv_base/base" > "$p/review/uv_base/texq_base.log" 2>&1 || echo "texq failed $f"
    tail -20 "$p/review/uv_base/texq_base.log"
done
