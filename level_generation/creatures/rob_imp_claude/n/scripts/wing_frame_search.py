"""Which donor flight frame holds the wings most like our bind: runs fit_imp.py with wing_clip/wing_time set to every
key of the given clips and prints the summed wing aim angle (smaller = closer). Args: <fit config json> <clip,...>"""
import sys, json, subprocess
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model
N = Path(__file__).resolve().parents[1]
DON = N / 'donor/lomm_gargoyle_m/lomm_gargoyle.glb'
m = Model(Glb(DON))
cfg = json.load(open(sys.argv[1]))
res = []
for clip in sys.argv[2].split(','):
    for t in m.clip_times(clip):
        c = dict(cfg, wing_clip=clip, wing_time=t)
        json.dump(c, open(N / 'work/_wsearch_cfg.json', 'w'))
        subprocess.run([sys.executable, str(N / 'scripts/fit_imp.py'), str(DON), str(N / 'work/_wsearch_cfg.json'),
                        str(N / 'work/_wsearch_fit.json')], capture_output=True)
        s = json.load(open(N / 'work/_wsearch_fit.json'))['wing_aim_sum']
        res.append((s, clip, t))
for s, clip, t in sorted(res)[:8]:
    print('WING %-10s t %.3f  aim sum %.1f' % (clip, t, s))
