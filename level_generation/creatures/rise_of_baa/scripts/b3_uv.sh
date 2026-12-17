#!/usr/bin/env bash
# Lane B3 (T2R prep): new layouts with the project's texpass toolkit (scripts/uv.py: uv_atlas PartUV + seam pass +
# sparrow at 2048, defaults), headless Blender through heavyslot, then layout_check.py numbers. A layout whose npz
# exists is skipped (locked). The lease token is read from <project>/work/lease_t2r.txt.
# Usage: b3_uv.sh <family>:<texpass json>:<out name>[:extra uv_atlas k=v,...] [...]
#   e.g. b3_uv.sh drake:texpass.json:uv_rob1 dragon:texpass_wings.json:uv_wings1
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
cd "$R"
for arg in "$@"; do
    IFS=: read -r f cfg out extra <<< "$arg"
    p=$C/rob_${f}_claude
    tok=$(python3 -c "import json; print(json.load(open('$p/work/lease_t2r.txt'))['token'])")
    if [[ -f $p/work/$out.npz ]]; then
        echo "== $f $cfg: $out exists (locked), skipped"
    else
        echo "== $f $cfg: uv $out ${extra:-}"
        opts=()
        [[ -n ${extra:-} ]] && IFS=, read -ra opts <<< "$extra"
        TEXPASS=$cfg "$C/rise_of_baa/scripts/heavyslot.sh" 16 tools/run_creature_blender.sh --token "$tok" \
            "level_generation/creatures/rob_${f}_claude/scripts/uv.py" out="$out" "${opts[@]}" > "$p/work/$out.log" 2>&1
        echo "exit $?"
        log=$(grep -o "/tmp/openyamm-creature-blender-[A-Za-z0-9]*.log" "$p/work/$out.log" || true)
        [[ -n $log ]] && cp "$log" "$p/work/${out}_blender.log"
        [[ -n $log ]] && { grep -E "UV_ATLAS FALLBACK|UPLOAD|Error|error" "$log" | cut -c1-300 | tail -8 || true; }
    fi
    [[ -f $p/work/$out.npz ]] || { echo "no layout for $f $out"; continue; }
    (cd "$p/scripts" && TEXPASS=$cfg python3 layout_check.py "$p/work/$out.npz")
    python3 -c "import json; r = json.load(open('$p/work/${out}_report.json')); print({k: r.get(k) for k in ('charts_used', 'packer_used', 'fallbacks', 'charts', 'use', 'size', 'stretch_p90', 'fragments')})"
done
