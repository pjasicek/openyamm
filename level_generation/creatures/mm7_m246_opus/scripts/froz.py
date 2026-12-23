"""froz.py <glb> <clip> <second> <tag> [lods 0,1,2,3] [view]: one frame of a clip written into the Standing clip of a test copy (all LODs as they are), filmed in the game per forced LOD, HUD off: the three tiers turned
0 (front), 90 (side) and 180 degrees (back) -> review/ingame/fz_<tag>_L<lod>/. After mm7_m274_opus/scripts/froz.py. Installs nothing."""
import json, struct, subprocess, sys, os; from pathlib import Path; import numpy as np
from concurrent.futures import ThreadPoolExecutor
R = Path('/home/pjasicek/github/OpenYAMM'); P = R / 'level_generation/creatures/mm7_m246_opus'; M = 'worlds/mm7/models'; os.environ['TMPDIR'] = str(P / 'work/tmp')
glb, clip, sec, tag = sys.argv[1:5]; sec = float(sec); lods = (sys.argv[5] if len(sys.argv) > 5 else '0,1,2,3').split(','); src = Path(glb).read_bytes(); n = struct.unpack('<I', src[12:16])[0]; doc = json.loads(src[20:20 + n]); b = bytearray(src[28 + n:]); NC = dict(SCALAR=1, VEC3=3, VEC4=4)
def arr(i): a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; return np.frombuffer(b, '<f4', a['count'] * NC[a['type']], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, NC[a['type']]).copy()
def add(x, ty):
    while len(b) % 4: b.append(0)
    x = x.astype('<f4'); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=x.nbytes)); b.extend(x.tobytes()); doc['accessors'].append(dict(bufferView=len(doc['bufferViews']) - 1, componentType=5126, count=len(x), type=ty, min=x.min(0).tolist(), max=x.max(0).tolist())); return len(doc['accessors']) - 1
an = {x['name']: x for x in doc['animations']}; de, st = an[clip], an['Standing']; tm = add(np.array([[0.], [1.]]), 'SCALAR'); sm = []
for s in de['samplers']: t = arr(s['input'])[:, 0]; x = arr(s['output']); q = x[min(np.searchsorted(t, sec - 1e-4), len(x) - 1)]; sm.append(dict(input=tm, output=add(np.array([q, q]), doc['accessors'][s['output']]['type']), interpolation='LINEAR'))
st['samplers'] = sm; st['channels'] = json.loads(json.dumps(de['channels']))
while len(b) % 4: b.append(0)
doc['buffers'][0]['byteLength'] = len(b); j = json.dumps(doc, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); out = struct.pack('<III', 0x46546c67, 2, 12 + 8 + len(j) + 8 + len(b)) + struct.pack('<II', len(j), 0x4e4f534a) + j + struct.pack('<II', len(b), 0x4e4942) + bytes(b)
c = P / f'work/bend/fz_{tag}'; (c / 'source' / M).mkdir(parents=True, exist_ok=True); (c / 'cooked' / M).mkdir(parents=True, exist_ok=True); (c / 'source' / M / 'mm7_m246.glb').write_bytes(out)
subprocess.run([str(P / '../opus_wave/heavy3.sh'), '8', 'python3', '-B', str(R / 'tools/cook_models.py'), '--profile', 'desktop', '--source', str(c / 'source'), '--output', str(c / 'cooked'), '--only', M + '/mm7_m246.glb'], check=True, stdout=subprocess.DEVNULL)
s = (P / 'scripts/ingame.py').read_text()
for x, y in (("'work/cand/cooked'", f"'work/bend/fz_{tag}/cooked'"), ("(('close', -230, -0.02), ('near', 0, -0.08), ('mid', 1400, -0.04))", "(('close', -190, -0.32), ('near', 40, -0.2))" if clip == 'Death' else "(('close', -190, -0.10), ('near', 40, -0.12))"),
             ("for monster, side in zip(ids, sides):\n        x, y = ahead(520 * args.size, side)\n        setup", "for monster, side, turn in zip(ids, sides, (0, 90, 180)):\n        x, y = ahead(520 * args.size, side)\n        setup"), ("f'yawDegrees={facing},hostile=false}} assert(c==1)', 'actor", "f'yawDegrees={(facing + turn) % 360},hostile=false}} assert(c==1)', 'actor")): assert s.count(x) == 1, x; s = s.replace(x, y)
f = P / f'scripts/ig_tmp_{tag}.py'; f.write_text(s)
def film(l):
    for k in range(3):
        r = subprocess.run(['timeout', '500', 'python3', '-B', str(f), str(P), f'fz_{tag}_L{l}', '--world', 'mm7', '--ids', '271,272,273', '--cand', '--lod', l], capture_output=True, text=True)
        if r.returncode == 0: break
    print(tag, l, (r.stdout.strip().splitlines() or [r.stderr[-200:]])[-1][:140], flush=True)
with ThreadPoolExecutor(2) as ex: list(ex.map(film, lods))
f.unlink()
