"""robe_wobble.py of opus_wave on a scratch copy of the final GLB that carries LOD0 again as _LOD1 and names the cloth joints as that tool expects (back apron Skirt, front apron Front, head cloth Lock). wobble.py -> work/gates/fin_wobble.txt"""
import json, struct, subprocess, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; b = (P / 'export/mm7_m254_opus.glb').read_bytes(); n = struct.unpack('<I', b[12:16])[0]; d = json.loads(b[20:20 + n]); m = json.loads(json.dumps(d['meshes'][0])); m['name'] = 'Golem_LOD1'; d['meshes'].append(m); d['meshes'][0].setdefault('extras', {})['openyamm_lods'] = ['Golem_LOD1']
for x in d['nodes']: x['name'] = x['name'].replace('B_ApronB', 'SkirtB').replace('B_ApronF', 'FrontF').replace('B_Cloth_', 'Lock_') if 'name' in x else None
j = json.dumps(d).encode(); j += b' ' * (-len(j) % 4); r = b[20 + n:]; o = P / 'work/tmp/wobble.glb'; o.write_bytes(struct.pack('<4sII', b'glTF', 2, 20 + len(j) + len(r)) + struct.pack('<I4s', len(j), b'JSON') + j + r)
q = subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P.parent / 'opus_wave/motion_trace/robe_wobble.py'), str(o), 'Walk2', 'Running', 'Sprint', 'Attack', 'Fidget', 'Death'], capture_output=True, text=True); (P / 'work/gates/fin_wobble.txt').write_text(q.stdout + q.stderr); print((q.stdout + q.stderr)[-3500:])
