"""Per family: export sha256, triangles per colour LOD, base-colour image sizes of LOD0's body and head materials,
check_viewer's last line, vs_base summary, grip row. Usage: report_rows.py"""
import hashlib
import json
import struct
from pathlib import Path

C = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures')
for f in ('servant', 'devotee', 'prophet', 'recruit', 'crossbowman'):
    P = C / f'rob_{f}_claude'
    E = P / 'export' / f'rob_{f}.glb'
    raw = E.read_bytes()
    n = struct.unpack('<I', raw[12:16])[0]
    doc = json.loads(raw[20:20 + n])
    facts = json.loads((P / 'review' / 'facts.json').read_text())
    sizes = {}
    for m in doc['materials']:
        nm = m.get('name', '')
        if 'LOD' in nm or not nm.endswith('_A'):
            continue
        t = m.get('pbrMetallicRoughness', {}).get('baseColorTexture')
        if t is None:
            continue
        img = doc['images'][doc['textures'][t['index']]['source']]
        bv = doc['bufferViews'][img['bufferView']]
        data = raw[20 + n + 8 + bv.get('byteOffset', 0):][:bv['byteLength']]
        w, h = struct.unpack('>II', data[16:24])
        sizes[nm] = f'{w}x{h}'
    G = P / 'review' / 'gates' / 'final'
    cv = [x for x in (G / 'check_viewer.log').read_text().splitlines() if x.strip()][-1][:160]
    grip = C / 'rise_of_baa' / 'grip_audit' / 'runs' / f'{f}.txt'
    print(f'== {f}')
    print('  sha256', hashlib.sha256(raw).hexdigest())
    print('  triangles', facts['triangles'])
    print('  base colour', sizes, 'export MB', round(len(raw) / 2**20, 1))
    print('  vs_base', facts.get('vs_base'))
    print('  grip', grip.read_text().splitlines()[-1] if f != 'prophet' else '-')
    print('  check_viewer', cv)
    print('  credits', facts['credits'], 'head jobs', facts.get('meshy_head_jobs'))
