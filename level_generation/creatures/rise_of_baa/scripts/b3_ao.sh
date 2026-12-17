#!/usr/bin/env bash
# Lane B3 (T2R prep): short-range AO of a locked layout (the project's scripts/bake_ao.py, Cycles CPU), headless Blender
# through heavyslot; skipped when the PNG exists. Token from <project>/work/lease_t2r.txt.
# Usage: b3_ao.sh <family>:<texpass json>:<layout npz in work/>:<out png in textures/>:<size> [...]
#   e.g. b3_ao.sh drake:texpass.json:uv_rob1:tp_ao_2k:2048
set -uo pipefail
R=/home/pjasicek/github/OpenYAMM
C=$R/level_generation/creatures
cd "$R"
for arg in "$@"; do
    IFS=: read -r f cfg lay png size <<< "$arg"
    p=$C/rob_${f}_claude
    if [[ -f $p/textures/$png.png ]]; then
        echo "== $f $png exists, skipped"
        continue
    fi
    [[ -f $p/work/$lay.npz ]] || { echo "== $f: no layout $lay"; continue; }
    tok=$(python3 -c "import json; print(json.load(open('$p/work/lease_t2r.txt'))['token'])")
    reach=$(python3 -c "import json; print(json.load(open('$p/$cfg')).get('ao_reach', 0.03))")
    echo "== $f $cfg: ao $png reach $reach size $size"
    TEXPASS=$cfg "$C/rise_of_baa/scripts/heavyslot.sh" 16 tools/run_creature_blender.sh --token "$tok" \
        "level_generation/creatures/rob_${f}_claude/scripts/bake_ao.py" "$p/work/$lay.npz" "$p/textures/$png.png" \
        "$reach" "$size" > "$p/work/${png}_bake.log" 2>&1
    echo "exit $?"
    ls -la "$p/textures/$png.png" 2>&1 | tail -1
done
