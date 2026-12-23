"""froz.py <glb> <clip> <second> <tag> <lods, 0,1,2,3> <turn,turn,turn>: one frame of a clip written into the Standing clip of a test copy (all LODs as they are), filmed in the game from the front spot -> review/ingame/fz_<tag>_L<lod>"""
import json, struct, subprocess, sys, shutil, os; from pathlib import Path; import numpy as np
R = Path('/home/pjasicek/github/OpenYAMM'); P = R / 'level_generation/creatures/mm7_m312_opus'; M = 'worlds/mm7/models'; os.environ['TMPDIR'] = str(P / 'work/tmp')
glb, clip, sec, tag, lods, turn = sys.argv[1:7]; sec = float(sec); src = Path(glb).read_bytes(); n = struct.unpack('<I', src[12:16])[0]; doc = json.loads(src[20:20 + n]); b = bytearray(src[28 + n:]); NC = dict(SCALAR=1, VEC3=3, VEC4=4)
def arr(i): a = doc['accessors'][i]; v = doc['bufferViews'][a['bufferView']]; assert a['componentType'] == 5126 and 'byteStride' not in v; return np.frombuffer(b, '<f4', a['count'] * NC[a['type']], v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, NC[a['type']]).copy()
def add(x, ty):
    while len(b) % 4: b.append(0)
    x = x.astype('<f4'); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=x.nbytes)); b.extend(x.tobytes()); doc['accessors'].append(dict(bufferView=len(doc['bufferViews']) - 1, componentType=5126, count=len(x), type=ty, min=x.min(0).tolist(), max=x.max(0).tolist())); return len(doc['accessors']) - 1
an = {x['name']: x for x in doc['animations']}; de, st = an[clip], an['Standing']; tm = add(np.array([[0.], [1.]]), 'SCALAR'); sm = []
for s in de['samplers']: t = arr(s['input'])[:, 0]; x = arr(s['output']); q = x[min(np.searchsorted(t, sec - 1e-4), len(x) - 1)]; sm.append(dict(input=tm, output=add(np.array([q, q]), doc['accessors'][s['output']]['type']), interpolation='LINEAR'))
st['samplers'] = sm; st['channels'] = json.loads(json.dumps(de['channels'])); doc['buffers'][0]['byteLength'] = len(b)
while len(b) % 4: b.append(0)
j = json.dumps(doc, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); out = struct.pack('<III', 0x46546c67, 2, 12 + 8 + len(j) + 8 + len(b)) + struct.pack('<II', len(j), 0x4e4f534a) + j + struct.pack('<II', len(b), 0x4e4942) + bytes(b)
c = P / f'work/dash/fz_{tag}'; (c / 'source' / M).mkdir(parents=True, exist_ok=True); (c / 'cooked' / M).mkdir(parents=True, exist_ok=True); (c / 'source' / M / 'mm7_m312.glb').write_bytes(out)
subprocess.run([str(P / '../opus_wave/heavy3.sh'), '8', 'python3', '-B', str(R / 'tools/cook_models.py'), '--profile', 'desktop', '--source', str(c / 'source'), '--output', str(c / 'cooked'), '--only', M + '/mm7_m312.glb'], check=True, stdout=subprocess.DEVNULL)
s = (P / 'scripts/ingame.py').read_text(); s = s.replace("'work/cand/cooked'", f"'work/dash/fz_{tag}/cooked'"); q = "(('close', -230, -0.02), ('near', 0, -0.08), ('mid', 1400, -0.04))"; assert q in s; s = s.replace(q, "(('close', -190, -0.12), ('near', 40, -0.16))"); f = P / f'scripts/ig_tmp_{tag}.py'; f.write_text(s)
for l in lods.split(','):
    for k in range(3):
        r = subprocess.run(['timeout', '240', 'python3', '-B', str(f), str(P), f'fz_{tag}_L{l}', '--world', 'mm7', '--ids', '313,316,319', '--cand', '--lod', l, '--turn=' + turn], capture_output=True, text=True)
        if r.returncode == 0: break
    print(tag, l, (r.stdout.strip().splitlines() or [r.stderr[-200:]])[-1][:140], flush=True)
f.unlink()
