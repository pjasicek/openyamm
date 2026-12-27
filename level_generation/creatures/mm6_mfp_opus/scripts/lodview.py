"""lodview.py: work/tmp/level1..3.glb = the export with that level as the shown mesh, for tview.py (LOD=<n>)"""
import json, struct; from pathlib import Path
P = Path(__file__).resolve().parents[1]; b = (P / 'export/mm6_mfp_opus.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); rest = b[20 + n:]
node = next(x for x in d['nodes'] if x.get('name') == 'PeasantF3'); L = d['meshes'][node['mesh']]['extras']['openyamm_lods']
for i, m in enumerate(L, 1):
    e = json.loads(json.dumps(d)); next(x for x in e['nodes'] if x.get('name') == 'PeasantF3')['mesh'] = m; e['meshes'][m]['name'] = 'PeasantF3'; e['meshes'][node['mesh']]['name'] = 'old'; j = json.dumps(e).encode(); j += b' ' * (-len(j) % 4)
    (P / f'work/tmp/level{i}.glb').write_bytes(struct.pack('<4sII', b'glTF', 2, 20 + len(j) + len(rest)) + struct.pack('<I4s', len(j), b'JSON') + j + rest); print(i, d['meshes'][m]['name'])
