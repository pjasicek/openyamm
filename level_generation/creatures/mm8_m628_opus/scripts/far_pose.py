"""far_pose.py <name>=<clip>:<frame> ...: test bodies that stand still in one frame of a clip (their Standing clip is that frame), from the finished export/mm8_m628.glb with its far levels, cooked into work/cand_<name>, for ingame_far.py --cand-dir cand_<name> --lod n: every level is then photographed in the same pose."""
import sys, subprocess, shutil
from pathlib import Path
import numpy as np
from export_far import load
P = Path(__file__).resolve().parents[1]; R = P.parents[2]; M = 'worlds/mm8/models'
def data(G, i):
    a = G.d['accessors'][i]; v = G.d['bufferViews'][a['bufferView']]; o = v.get('byteOffset', 0) + a.get('byteOffset', 0); k = {'SCALAR': 1, 'VEC3': 3, 'VEC4': 4}[a['type']]; return np.frombuffer(bytes(G.b[o:o + 4 * k * a['count']]), '<f4').reshape(-1, k)
for x in sys.argv[1:]:
    n, s = x.split('='); k, f = s.split(':'); G = load(P / 'export/mm8_m628.glb'); src = next(a for a in G.d['animations'] if a['name'] == k); S = [] ; ch = []; T = G.acc(np.array([0., 2.]), 'SCALAR', mm=True)
    for c in src['channels']:
        q = src['samplers'][c['sampler']]; t = data(G, q['input']).ravel(); y = data(G, q['output']); i = np.searchsorted(t, int(f) / 30 - 1e-6); i = min(i, len(t) - 1); S.append(dict(input=T, output=G.acc(np.repeat(y[i:i + 1], 2, 0), {3: 'VEC3', 4: 'VEC4'}[y.shape[1]]), interpolation='LINEAR')); ch.append(dict(sampler=len(S) - 1, target=c['target']))
    st = next(a for a in G.d['animations'] if a['name'] == 'Standing'); st['samplers'], st['channels'] = S, ch; C = P / f'work/cand_{n}'; (C / 'source' / M).mkdir(parents=True, exist_ok=True); (C / 'cooked' / M).mkdir(parents=True, exist_ok=True); o = C / 'source' / M / 'mm8_m628.glb'; o.unlink(missing_ok=True); G.save(o)
    subprocess.run(['env', 'LOCAL=1', str(P.parent / 'opus_wave/wave_heavy.sh'), 'g', '8', 'python3', '-B', str(R / 'tools/cook_models.py'), '--profile', 'desktop', '--source', str(C / 'source'), '--output', str(C / 'cooked'), '--only', f'{M}/mm8_m628.glb'], check=True, stdout=subprocess.DEVNULL); y = C / 'cooked' / M / 'actors.yml'; y.unlink(missing_ok=True); shutil.copy(P / 'work/cand/actors_new.yml', y); print(n, 'cooked')
