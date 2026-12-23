"""red_lod1.py -- <lod0.glb> <out.glb> --mesh-node M424: scripts/build_lod1.py with the ratios and the parts kept whole of env RED ("lod1": {"body": .53, "head": .53, "keep": [...], "seam": true})."""
import json, os, sys; from pathlib import Path
P = Path(__file__).resolve().parents[2]; c = json.loads(Path(os.environ['RED']).read_text())['lod1']; s = (P / 'scripts/build_lod1.py').read_text().replace('Path(__file__)', f"Path({str(P / 'scripts/build_lod1.py')!r})")
def sub(a, b):
    global s
    assert a in s, a; s = s.replace(a, b)
sub("['Belt', 'Skirt_band', 'Lapel', 'Collar']", repr(c.get('keep', ['Belt', 'Skirt_band', 'Lapel', 'Collar']))); r = c['body']; sub('ratios=(.53, .18, .06)', f"ratios=({r}, .1, .06), material_ratios={{'M424Head': ({c['head']}, .1, .06)}}")
if not c.get('seam', True): sub('v = np.r_[v, np.unique(X[seam], axis=0)]', 'v = v')
if c.get('weight'):      # how readily each part gives way: 1 as before, less = stays denser
    import types, numpy as np; from mathutils.kdtree import KDTree
    f = Path('/home/pjasicek/github/OpenYAMM/tools/build_actor_lods.py'); t = f.read_text(); old = "allowance.add(list(range(len(obj.data.vertices))), 1.0, 'REPLACE')"; assert old in t; t = t.replace(old, "[allowance.add([v.index], GIVE(obj.matrix_world @ v.co), 'REPLACE') for v in obj.data.vertices]")
    g = np.load(P / 'work/frozen/rig.npz'); pn = np.array([str(x) for x in g['parts']])[g['part']]; T = KDTree(len(pn)); [T.insert(x, i) for i, x in enumerate(g['v'])]; T.balance()
    def GIVE(p): n = pn[T.find(p)[1]]; return next((w for k, w in c['weight'].items() if n.startswith(k)), 1.)
    m = types.ModuleType('build_actor_lods'); m.__file__ = str(f); m.GIVE = GIVE; exec(compile(t, str(f), 'exec'), m.__dict__); sys.modules['build_actor_lods'] = m
exec(compile(s, 'build_lod1.py', 'exec'), dict(__name__='__main__'))
