"""froz.py <glb> <tag> [lods 0,1,2,3] : nine frozen frames (two of the run, the blow, three of the fall, two of the walk, the hit) as one-pose clips in a test copy, bound as Standing to the three tiers in three mounts,
each filmed alone in the game with every LOD forced (front, oblique, side, back; HUD off) -> review/ingame/fz_<tag>_<frame>_L<lod>/. Installs nothing. (After mm7_m274_opus/scripts/froz.py.)"""
import json, os, re, struct, subprocess, sys; from concurrent.futures import ThreadPoolExecutor; from pathlib import Path; import numpy as np
R = Path('/home/pjasicek/github/OpenYAMM'); P = R / 'level_generation/creatures/mm8_m620_opus'; M = 'worlds/mm8/models'; os.environ['TMPDIR'] = str(P / 'work/tmp'); H = str(P / '../opus_wave/heavy3.sh')
FR = [('run1', 'Running', .26, 0), ('blow', 'Attack', .90, 0), ('fall1', 'Death', .50, 0), ('run2', 'Running', .62, 1), ('fall2', 'Death', .80, 1), ('fall3', 'Death', 1.45, 1), ('walk1', 'Walking', .30, 2), ('walk2', 'Walking', .90, 2), ('hit', 'Hit', .30, 2)]
src = Path(sys.argv[1]).read_bytes(); tag = sys.argv[2]; lods = (sys.argv[3] if len(sys.argv) > 3 else '0,1,2,3').split(','); only = sys.argv[4].split(',') if len(sys.argv) > 4 else [f[0] for f in FR]
n = struct.unpack('<I', src[12:16])[0]; doc = json.loads(src[20:20 + n]); b = bytearray(src[28 + n:]); NC = dict(SCALAR=1, VEC3=3, VEC4=4)
def arr(i): a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126 and 'byteStride' not in v; return np.frombuffer(bytes(b), '<f4', a['count'] * NC[a['type']], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, NC[a['type']]).copy()
def add(x, ty):
    while len(b) % 4: b.append(0)
    x = x.astype('<f4'); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=x.nbytes)); b.extend(x.tobytes()); doc['accessors'].append(dict(bufferView=len(doc['bufferViews']) - 1, componentType=5126, count=len(x), type=ty, min=x.min(0).tolist(), max=x.max(0).tolist())); return len(doc['accessors']) - 1
an = {x['name']: x for x in doc['animations']}; tm = add(np.array([[0.], [1.]]), 'SCALAR')
for name, clip, sec, _ in FR:
    sm = []
    for s in an[clip]['samplers']: t = arr(s['input'])[:, 0]; x = arr(s['output']); q = x[min(np.searchsorted(t, sec - 1e-4), len(x) - 1)]; sm.append(dict(input=tm, output=add(np.array([q, q]), doc['accessors'][s['output']]['type']), interpolation='LINEAR'))
    doc['animations'].append(dict(name='Fz_' + name, samplers=sm, channels=json.loads(json.dumps(an[clip]['channels']))))
while len(b) % 4: b.append(0)
doc['buffers'][0]['byteLength'] = len(b); j = json.dumps(doc, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); out = struct.pack('<III', 0x46546c67, 2, 28 + len(j) + len(b)) + struct.pack('<II', len(j), 0x4e4f534a) + j + struct.pack('<II', len(b), 0x4e4942) + bytes(b)
live = (R / 'assets_dev' / M / 'actors.yml').read_text(); C = [P / f'work/dash/{tag}_{k}' for k in (0, 1, 2)]; S = P / f'work/dash/{tag}_src'; (S / M).mkdir(parents=True, exist_ok=True); (S / M / 'mm8_m620.glb').write_bytes(out)
for k in (0, 1, 2):
    (C[k] / M).mkdir(parents=True, exist_ok=True); subprocess.run([H, '8', 'python3', '-B', str(R / 'tools/cook_models.py'), '--profile', 'desktop', '--source', str(S), '--output', str(C[k]), '--only', M + '/mm8_m620.glb'], check=True, stdout=subprocess.DEVNULL)
    parts = re.split(r'(?m)^(?=- descriptor: )', live)
    for t, f in zip('ABC', [f for f in FR if f[3] == k]):
        i, = [i for i, x in enumerate(parts) if x.startswith(f'- descriptor: Bedraggled Human (peasant) {t}\n')]; parts[i], z = re.subn(r'(?m)^    (standing|fidget|walking): .*$', rf'    \1: Fz_{f[0]}', parts[i]); assert z == 3
    (C[k] / M / 'actors.yml').write_text(''.join(parts))
def shoot(a):
    (name, _, _, k), l = a; run = f'fz_{tag}_{name}_L{l}'; i = 166 + [f[0] for f in FR if f[3] == k].index(name)
    for _ in range(3):
        r = subprocess.run(['timeout', '400', 'python3', '-B', str(P / 'scripts/ingame.py'), str(P), run, '--world', 'mm8', '--ids', str(i), '--around', 'low' if name in ('fall2', 'fall3') else 'up', '--mount', str(C[k]), '--lod', l], capture_output=True, text=True)
        if r.returncode == 0: break
    print(run, (r.stdout.strip().splitlines() or [r.stderr[-200:]])[-1][-160:], flush=True)
with ThreadPoolExecutor(4) as ex: list(ex.map(shoot, [(f, l) for f in FR if f[0] in only for l in lods]))
