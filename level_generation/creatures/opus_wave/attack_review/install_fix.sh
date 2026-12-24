#!/usr/bin/env bash
# install_fix.sh <model> <world> <old impact> <new impact>: the repaired animations. Backup -> <model>_opus/work/before_attack_install/ ; run through ../shared.sh
set -euo pipefail
m=$1; w=$2; R=/home/pjasicek/github/OpenYAMM; C=$R/level_generation/creatures; P=$C/${m}_opus; NEW=$P/work/attack_fix/$m.glb; LIVE=$R/assets_source/worlds/$w/models/$m.glb; Y=$R/assets_dev/worlds/$w/models/actors.yml; B=$P/work/before_attack_install
[[ ! -e $B ]] || { echo "backup exists"; exit 1; }
python3 - "$LIVE" "$NEW" <<'PY'
import json, struct, sys
def rd(p):
    b = open(p, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; return json.loads(b[20:20 + n]), b[28 + n:]
(a, A), (b, B) = rd(sys.argv[1]), rd(sys.argv[2])
def view(j, d, i): v = j['bufferViews'][i]; o = v.get('byteOffset', 0); return d[o:o + v['byteLength']]
def blob(j, d):
    out = {'nodes': j['nodes'], 'meshes': [], 'skins': [], 'images': [view(j, d, x['bufferView']) for x in j['images']], 'materials': j['materials'], 'textures': j.get('textures')}
    def acc(i): q = j['accessors'][i]; v = j['bufferViews'][q['bufferView']]; o = q.get('byteOffset', 0); s = view(j, d, q['bufferView']); return (q['componentType'], q['type'], q['count'], s if not v.get('byteStride') else (s, o))
    for me in j['meshes']: out['meshes'].append([(sorted((k, acc(v)) for k, v in p['attributes'].items()), acc(p['indices']), p.get('material')) for p in me['primitives']])
    for s in j.get('skins', []): out['skins'].append((s['joints'], acc(s['inverseBindMatrices'])))
    return out
x, y = blob(a, A), blob(b, B)
for k in x: assert x[k] == y[k], 'differs from the live file: ' + k
assert [q['name'] for q in a['animations']] == [q['name'] for q in b['animations']]; print('only animations differ')
PY
mkdir -p "$B"; cp "$Y" "$B/actors.yml"; python3 -B "$C/mm8_m656_opus/scripts/reduce/backup_model.py" "$w" "$m" "$B" "$P/export/$m.glb"
"$C/opus_wave/heavy3.sh" 8 python3 "$R/tools/install_model.py" "$NEW" --world "$w" 2>&1 | tail -n 3
cmp "$NEW" "$LIVE" && echo "source = test version"; python3 "$C/opus_wave/attack_review/impact.py" "$Y" "worlds/$w/models/$m.glb" "$3" "$4"; diff "$B/actors.yml" "$Y" || true
