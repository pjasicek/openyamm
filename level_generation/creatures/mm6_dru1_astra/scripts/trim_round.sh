#!/usr/bin/env bash
# Round 6 (far trim): build, then contact check against v7, locking the vertices of new contacts, until none are new.
# Then the identity / deviation / chart verification. Usage: bash trim_round.sh [max rounds, default 6]
set -euo pipefail
s="$(dirname "$(realpath "$0")")"
p="$(realpath "$s/..")"
root="$(realpath "$p/../../..")"
work="$p/work/s6"
source_glb="$root/assets_source/worlds/mm6/models/mm6_dru1.glb"
v7="$p/export/mm6_dru1_astra_v7.glb"
candidate="$work/candidate.glb"
export PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1
mkdir -p "$work"
cmp "$source_glb" "$v7"
rm -f "$work"/contacts_*.json
locks=()
for round in $(seq 1 "${1:-6}"); do
    "$root/tools/heavy.sh" 8 python3 -B "$s/trim_build.py" "${locks[@]}" "$source_glb" "$candidate" > "$work/build_$round.log"
    "$root/tools/heavy.sh" 16 timeout 900 /snap/bin/blender --background --factory-startup --threads 4 --python-exit-code 1 \
        --python "$s/trim_contacts.py" -- "$v7" "$candidate" "$work/contacts_$round.json" > "$work/contacts_$round.log" 2>&1
    grep -E '^LOD[23]: new gated contact pairs' "$work/contacts_$round.log"
    new=$(python3 -c "import json,sys; d=json.load(open(sys.argv[1])); print(d['LOD2']['new_pairs'] + d['LOD3']['new_pairs'])" \
        "$work/contacts_$round.json")
    echo "round $round: new limb and leg contact pairs $new"
    if [[ "$new" == 0 ]]; then
        break
    fi
    locks+=(--lock "$work/contacts_$round.json")
done
python3 -B "$s/trim_verify.py" "$source_glb" "$candidate" --json "$work/verify.json" > /dev/null
python3 -c "import json,sys; r=json.load(open(sys.argv[1])); print('totals', r['totals']); [print(l, k, v) for l in ('LOD2', 'LOD3') for k, v in r[l].items()]" \
    "$work/candidate.json"
python3 -c "import json,sys; r=json.load(open(sys.argv[1])); print('identity problems', r['identity_problems']); [print(k, v) for k, v in r['deviation_p50_p95_p99_max'].items()]; [print(k, v) for k, v in r['uv_charts'].items()]" \
    "$work/verify.json"
