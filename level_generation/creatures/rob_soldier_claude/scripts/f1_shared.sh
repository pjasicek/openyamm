#!/usr/bin/env bash
# Compare the installed v4 and the new candidate using the two bound rig configurations.
set -euo pipefail
s=$(dirname "$(realpath "$0")")
p=$(dirname "$s")
r=$(realpath "$p/../../..")
if [[ ${F1_SOLDIER_SLOT:-0} != 1 ]]; then
    exec "$p/../rise_of_baa/scripts/heavyslot.sh" 16 env F1_SOLDIER_SLOT=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 bash "$0" "$@"
fi
token=${CREATURE_TOKEN:?expected current Soldier lease}
version=${1:-v8}
g=$p/review/gates/f1
mkdir -p "$g"
for config in thrust glaive; do
    for v in v4 "$version"; do
        source=$p/export/rob_soldier_$v.glb
        out=$g/${v}_$config
        if [[ -s $out/gates.json ]] && jq -e --arg sha "$(sha256sum "$source" | cut -d' ' -f1)" \
          '.assets[0].sha256 == $sha and .error == null' "$out/gates.json" >/dev/null; then continue; fi
        "$r/tools/run_creature_blender.sh" --token "$token" level_generation/creatures/rob_soldier_claude/scripts/gates_blender.py \
            "$source" --config "$p/gates_$config.json" --out "$out" > "$out.log" 2>&1 ||
            grep -q '^\*\*FAIL' "$out/gates.md"
        jq -e --arg sha "$(sha256sum "$source" | cut -d' ' -f1)" \
          '.assets[0].sha256 == $sha and .error == null' "$out/gates.json" >/dev/null
        sed -n 3p "$out/gates.md"
    done
    python3 "$s/f1_compare.py" "$g/v4_$config/gates.json" "$g/${version}_$config/gates.json" \
      | tee "$g/${version}_$config.diff"
done

