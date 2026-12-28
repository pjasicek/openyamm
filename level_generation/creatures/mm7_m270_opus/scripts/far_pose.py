"""far_pose.py <name>=<clip>:<frame> ...: test bodies whose Standing clip is one frozen frame of another clip, from export/ (with far levels), cooked into work/cand_<name>/cooked, for ingame.py --mount work/cand_<name>/cooked --lod n: every level is then photographed in the same pose. gltf_venv."""
import sys, subprocess, shutil, os
import numpy as np
from export_far import Glb, P
R = P.parents[2]; M = 'worlds/mm7/models'
for a in sys.argv[1:]:
    n, s = a.split('='); k, f = s.split(':'); G = Glb(P / 'export/mm7_m270.glb'); A = {x['name']: x for x in G.d['animations']}; S, Q = A['Standing'], A[k]
    def read(i): c = G.d['accessors'][i]; v = G.d['bufferViews'][c['bufferView']]; w = dict(SCALAR=1, VEC3=3, VEC4=4)[c['type']]; return np.frombuffer(bytes(G.b), '<f4', c['count'] * w, v['byteOffset']).reshape(-1, w)
    T = next(x['input'] for x in S['samplers'] if G.d['accessors'][x['input']]['count'] > 1); m = G.d['accessors'][T]['count']; t = float(f) / 30; new = dict(name='Standing', channels=[], samplers=[])
    for c in Q['channels']:
        x = Q['samplers'][c['sampler']]; i, o = read(x['input'])[:, 0], read(x['output']); y = o[np.abs(i - t).argmin()]; new['samplers'].append(dict(input=T, output=G.acc(np.repeat(y[None], m, 0), {1: 'SCALAR', 3: 'VEC3', 4: 'VEC4'}[o.shape[1]]), interpolation='LINEAR')); new['channels'].append(dict(sampler=len(new['samplers']) - 1, target=c['target']))
    G.d['animations'][G.d['animations'].index(S)] = new; C = P / f'work/cand_{n}'; (C / 'source' / M).mkdir(parents=True, exist_ok=True); (C / 'cooked' / M).mkdir(parents=True, exist_ok=True); G.save(C / 'source' / M / 'mm7_m270.glb'); w = C / 'source' / M / 'mm7_m270_staff_opus.glb'; w.unlink(missing_ok=True); shutil.copy(P / 'export/mm7_m270_staff_opus.glb', w)
    subprocess.run([str(P.parent / 'opus_wave/wave_heavy.sh'), 'g', '8', 'python3', '-B', str(R / 'tools/cook_models.py'), '--profile', 'desktop', '--source', str(C / 'source'), '--output', str(C / 'cooked'), '--only', f'{M}/mm7_m270*.glb'], check=True, stdout=subprocess.DEVNULL, env={**os.environ, 'LOCAL': '1', 'TMPDIR': str(P / 'work/tmp')}); y = C / 'cooked' / M / 'actors.yml'; y.unlink(missing_ok=True); shutil.copy(P / 'work/cand/actors_new.yml', y); print(n, k, f, 'cooked', flush=True)
