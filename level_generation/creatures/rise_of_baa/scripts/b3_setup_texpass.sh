#!/usr/bin/env bash
# Lane B3 (T2R prep, 2026-12-12): copy the texpass toolkit (rob_prophet_claude/scripts, = rob_soldier's texpass-2) into
# each family project, stage the layout source in work/before_texpass/<stem>.glb and dump the layout meshes for every
# texpass*.json the project has (the configs are written by hand beforehand).
# Layout source: the base copy (base/<stem>.glb), except the zombie: its T export (work/before_t2r/rob_zombie_t.glb),
# whose LOD0 mesh equals mm7_m438's but whose nodes and clips carry the 2026-12-11 fist and the Rise clip.
# Usage: b3_setup_texpass.sh [family...]
set -euo pipefail
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
src=$C/rob_prophet_claude/scripts
declare -A STEM=([dragon]=mm7_m182 [drake]=mm8_m560 [skeleton]=mm7_m398 [earth_elemental]=mm8_m504 [zombie]=mm7_m438)
fams=("$@")
[[ ${#fams[@]} -eq 0 ]] && fams=(dragon drake skeleton earth_elemental zombie)
for f in "${fams[@]}"; do
    p=$C/rob_${f}_claude
    s=${STEM[$f]}
    mkdir -p "$p/scripts" "$p/work/before_texpass" "$p/texturing" "$p/textures" "$p/meshy" "$p/requests" "$p/export"
    for x in apply.py bake_ao.py dump.py glb.py glb_diff.py layout_check.py lod_check.py normal_carry.py resample.py \
             texlib.py tp.py uv.py; do
        [[ -f $p/scripts/$x ]] || cp -p "$src/$x" "$p/scripts/$x"
    done
    stage=$p/work/before_texpass/$s.glb
    if [[ ! -f $stage ]]; then
        if [[ $f == zombie ]]; then cp -p "$p/work/before_t2r/rob_zombie_t.glb" "$stage"
        else cp -p "$p/base/$s.glb" "$stage"; fi
    fi
    sha256sum "$stage"
    for cfg in "$p"/texpass*.json; do
        name=$(basename "$cfg")
        before=$(python3 -c "import json; print(json.load(open('$cfg')).get('before', 'work/lod0_before.npz'))")
        if [[ -f $p/$before ]]; then
            echo "== $f $name: $before exists, kept"
            continue
        fi
        echo "== $f $name: dump"
        TEXPASS=$name python3 "$p/scripts/dump.py"
    done
done
