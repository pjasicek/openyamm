"""froz.py <glb> <clip> <second> <tag> [lods, 0,1,2,3]: one frame of a clip written into the Standing clip of a test copy, filmed in the game per forced LOD, front, side and back at once
-> work/froz/<tag>/, review/ingame/fz_<tag>_L<lod>. Every shot is the same picture, only the LOD differs. Installs nothing."""
import json, os, struct, subprocess, sys; from concurrent.futures import ThreadPoolExecutor; from pathlib import Path; import numpy as np
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; M = 'worlds/mm6/models'; os.environ['TMPDIR'] = str(P / 'work/tmp')
glb, clip, sec, tag = sys.argv[1:5]; sec = float(sec); lods = (sys.argv + ['0,1,2,3'])[5].split(','); raw = Path(glb).read_bytes(); n = struct.unpack('<I', raw[12:16])[0]; doc = json.loads(raw[20:20 + n]); b = bytearray(raw[28 + n:]); NC = dict(SCALAR=1, VEC3=3, VEC4=4)
def read(i): a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126 and 'byteStride' not in v; return np.frombuffer(b, '<f4', a['count'] * NC[a['type']], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, NC[a['type']]).copy()
def add(x, ty):
    b.extend(bytes(-len(b) % 4)); x = np.asarray(x, '<f4'); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=x.nbytes)); b.extend(x.tobytes()); doc['accessors'].append(dict(bufferView=len(doc['bufferViews']) - 1, componentType=5126, count=len(x), type=ty, min=x.min(0).tolist(), max=x.max(0).tolist())); return len(doc['accessors']) - 1
A = {a['name']: a for a in doc['animations']}; time = add([[0.], [1.]], 'SCALAR'); out = []
for s in A[clip]['samplers']: t, x = read(s['input'])[:, 0], read(s['output']); q = x[min(np.searchsorted(t, sec - 1e-4), len(x) - 1)]; out.append(dict(input=time, output=add([q, q], doc['accessors'][s['output']]['type']), interpolation='LINEAR'))
A['Standing']['samplers'], A['Standing']['channels'] = out, json.loads(json.dumps(A[clip]['channels'])); b.extend(bytes(-len(b) % 4)); doc['buffers'][0]['byteLength'] = len(b); j = json.dumps(doc, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4)
D = P / 'work/froz' / tag; [(D / k / M).mkdir(parents=True, exist_ok=True) for k in ('source', 'cooked')]; (D / 'source' / M / 'mm6_lch.glb').write_bytes(struct.pack('<III', 0x46546c67, 2, 28 + len(j) + len(b)) + struct.pack('<II', len(j), 0x4e4f534a) + j + struct.pack('<II', len(b), 0x4e4942) + b)
subprocess.run([str(P.parent / 'opus_wave/heavy3.sh'), '8', 'python3', '-B', str(R / 'tools/cook_models.py'), '--profile', 'desktop', '--source', str(D / 'source'), '--output', str(D / 'cooked'), '--only', M + '/mm6_lch.glb'], check=True, stdout=subprocess.DEVNULL)
def film(l):
    for _ in range(3):
        r = subprocess.run(['timeout', '300', 'python3', '-B', str(P / 'scripts/ingame.py'), str(P), f'fz_{tag}_L{l}', '--world', 'mm6', '--ids', '568,569,570', '--mount', str(D / 'cooked'), '--lod', l, '--turn=0,80,180'], capture_output=True, text=True)
        if r.returncode == 0: break
    return f'{tag} LOD{l} ' + (r.stdout.strip().splitlines() or [r.stderr[-200:]])[-1][:60]
with ThreadPoolExecutor(2) as e: [print(x, flush=True) for x in e.map(film, lods)]
