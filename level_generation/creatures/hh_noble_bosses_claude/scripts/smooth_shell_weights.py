"""V-C2b-court2 (lead ruling 6, after weld_shell.py): the shell's remaining 3-9x stretched triangles come from old skin
weights. Each round, every LOD0 shell triangle stretched over 3x at one of the sample poses pulls its three vertices'
skins halfway to the triangle's mean skin (dense over all joints, then the 4 largest kept, renormalised). Positions,
normals and UVs do not change. Stops when no sampled triangle is over 3x.

    smooth_shell_weights.py <in.glb> <out.glb> <max rounds> <clip>@<t> [...]
"""
import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/hh_noble_bosses_claude/scripts')
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import weld_shell as W, glb_pose, numpy as np
src, dst, rounds = sys.argv[1], sys.argv[2], int(sys.argv[3]); poses = [(a.split('@')[0], float(a.split('@')[1])) for a in sys.argv[4:]]
g = glb_pose.Glb(src); mesh = g.json['meshes'][0]
si = next(i for i, p in enumerate(mesh['primitives']) if g.json['materials'][p['material']].get('name', '').endswith('_Shell') or (p.get('extras', {}).get('name', '').endswith('_Shell')))
at = mesh['primitives'][si]['attributes']
J = W.raw(g, at['JOINTS_0']); Wt = W.raw(g, at['WEIGHTS_0']); nj = len(g.json['skins'][0]['joints'])
def dense():
    D = np.zeros((len(J), nj)); np.add.at(D, (np.repeat(np.arange(len(J)), 4), J.reshape(-1).astype(int)), Wt.reshape(-1).astype(float)); return D
def write(D):
    top = np.argsort(-D, 1)[:, :4]; w = np.take_along_axis(D, top, 1); w /= w.sum(1, keepdims=True)
    J[:] = top.astype(J.dtype); Wt[:] = w.astype(Wt.dtype) if Wt.dtype == np.float32 else np.round(w * np.iinfo(Wt.dtype).max).astype(Wt.dtype)
for r in range(rounds + 1):
    g.write(dst)
    m = glb_pose.Model(glb_pose.Glb(dst))
    bad = set(); msg = []
    for c, t in poses:
        tri, worst = W.stretched(m, si, c, t, 3.0); bad |= set(map(tuple, tri[worst > 3.0])); msg.append(f'{c[6:]}@{t} {int((worst>3).sum())}/{worst.max():.1f}')
    print('round', r, ' '.join(msg))
    if r == rounds or not bad: break
    D = dense(); N = D.copy()
    for t in bad:
        avg = D[list(t)].mean(0)
        for v in t: N[v] = 0.5 * N[v] + 0.5 * avg
    write(N)
