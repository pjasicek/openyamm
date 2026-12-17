#!/usr/bin/env bash
# Lane L6: the 1K head layout of a family (texpass_head.json), once: staged head split (l6_head_split.py on
# work/before_texpass/<stem>.glb), dump (work/head_before.npz), uv_atlas at 1024 (work/uv_head1.npz, upload
# texturing/uv_head1_body_upload.glb), layout numbers (scripts/layout_check.py), head AO at 1024
# (textures/tp_head_ao_1k.png, reach texpass_head.json ao_reach). Blender steps headless through heavyslot.sh 16.
# LOCK: the layout is skipped when work/uv_head1.npz exists (a head paint belongs to it once submitted); the split and
# dump are skipped then too (they must stay the ones the layout was made on).
# Usage: l6_head_layout.sh <family> <lease token>
set -euo pipefail
f=$1; tok=$2
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
S=$C/rise_of_baa/scripts
P=$C/rob_${f}_claude
stem=$(python3 -c "import json; print(json.load(open('$P/texpass.json'))['targets'][0][1])")
export TEXPASS=texpass_head.json
if [[ -f $P/work/uv_head1.npz ]]; then
    echo "== $f: head layout exists (locked), split/dump/uv skipped"
else
    python3 "$S/l6_head_split.py" "$f" "$P/work/before_texpass/$stem.glb" "$P/work/before_texpass/${stem}_headsplit.glb" | tail -1
    python3 "$P/scripts/dump.py" | tail -1
    "$S/heavyslot.sh" 16 "$R/tools/run_creature_blender.sh" --token "$tok" \
        "level_generation/creatures/rob_${f}_claude/scripts/uv.py" out=uv_head1 size=1024 > "$P/work/uv_head1.log" 2>&1
    log=$(grep -o "/tmp/openyamm-creature-blender-[A-Za-z0-9]*.log" "$P/work/uv_head1.log" || true)
    [[ -n $log ]] && { grep -E "UPLOAD|Error" "$log" | cut -c1-300 | tail -4 || true; }
fi
python3 "$P/scripts/layout_check.py" "$P/work/uv_head1.npz"
python3 -c "import json; r = json.load(open('$P/work/uv_head1_report.json')); print({k: r.get(k) for k in ('charts_used', 'packer_used', 'charts', 'use', 'size', 'margin_px', 'stretch_p90', 'fragments')})"
if [[ -f $P/textures/tp_head_ao_1k.png ]]; then
    echo "== $f: head AO exists, skipped"
else
    "$S/heavyslot.sh" 16 "$R/tools/run_creature_blender.sh" --token "$tok" \
        "level_generation/creatures/rob_${f}_claude/scripts/bake_ao.py" "$P/work/uv_head1.npz" \
        "$P/textures/tp_head_ao_1k.png" 0.012 1024 > "$P/work/head_ao.log" 2>&1
    log=$(grep -o "/tmp/openyamm-creature-blender-[A-Za-z0-9]*.log" "$P/work/head_ao.log" || true)
    [[ -n $log ]] && { grep -E "BAKED|Error" "$log" | tail -2 || true; }
    ls -la "$P/textures/tp_head_ao_1k.png"
fi
