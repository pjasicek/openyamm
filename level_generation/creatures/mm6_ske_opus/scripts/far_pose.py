"""far_pose.py <name>=<clip>:<frame> ...: test bodies that stand still in one frame of a clip (their Standing clip is that frame), cooked into work/cand_<name>, for ingame.py --cand-dir cand_<name> --lod n: every level is then photographed in the same pose."""
import sys, subprocess, shutil
from pathlib import Path
import numpy as np, clips, export_paint as E, export_far as F
from export import full
P = E.P; R = P.parents[2]; M = 'worlds/mm6/models'; c = {k: full(k, q) for k, q in clips.clips().items()}
for a in sys.argv[1:]:
    n, s = a.split('='); k, f = s.split(':'); r, p = c[k]; d = dict(c); m = len(c['Standing'][0]); d['Standing'] = (np.repeat(r[int(f)][None], m, 0), np.repeat(p[int(f)][None], m, 0)); C = P / f'work/cand_{n}'; (C / 'source' / M).mkdir(parents=True, exist_ok=True); (C / 'cooked' / M).mkdir(parents=True, exist_ok=True); t = C / 'source' / M / 'mm6_ske.glb'; t.unlink(missing_ok=True)
    E.write(d, t); G = F.load(t); F.body(G); G.save(t); w = C / 'source' / M / 'mm6_ske_sword_opus.glb'; w.unlink(missing_ok=True); shutil.copy(P / 'export/mm6_ske_sword_opus.glb', w)
    subprocess.run(['env', 'LOCAL=1', str(P.parent / 'opus_wave/wave_heavy.sh'), 'g', '8', 'python3', '-B', str(R / 'tools/cook_models.py'), '--profile', 'desktop', '--source', str(C / 'source'), '--output', str(C / 'cooked'), '--only', f'{M}/mm6_ske*.glb'], check=True, stdout=subprocess.DEVNULL); y = C / 'cooked' / M / 'actors.yml'; y.unlink(missing_ok=True); shutil.copy(P / 'work/cand/actors_new.yml', y); print(n, 'cooked')
