"""Diagnostic: the depth split of each hand (component sizes and centroids per depth). Args: -- <rig blend>"""
import bpy, sys, os, json
import numpy as np
blend = sys.argv[sys.argv.index('--') + 1]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
body = bpy.data.objects['Body']; me = body.data
J = json.load(open(os.path.join(HERE, 'work', 'joints_final.json')))['joints']
co = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
PV = np.zeros(len(me.vertices), np.int32); me.attributes['piece'].data.foreach_get('value', PV)
E = np.array([tuple(e.vertices) for e in me.edges])
def components(mask):
    idx = np.where(mask)[0]; s = set(idx.tolist()); adj = {i: [] for i in idx}
    for a, b in E:
        if a in s and b in s: adj[a].append(b); adj[b].append(a)
    seen, out = set(), []
    for i in idx:
        if i in seen: continue
        st, c = [i], []
        while st:
            x = st.pop()
            if x in seen: continue
            seen.add(x); c.append(x); st.extend(adj[x])
        out.append(np.array(c))
    return out
for side in 'LR':
    wr = np.array(J[f'{side}_Hand']); fa = np.array(J[f'{side}_Forearm']); d = (wr - fa) / np.linalg.norm(wr - fa)
    hand = (PV == 0) & (np.linalg.norm(co - wr, axis=1) < 0.3) & ((co - wr) @ d > -0.01) & (np.sign(co[:, 0]) == np.sign(wr[0]))
    dep = (co - wr) @ d
    print('DIAG', side, 'dep max', round(float(dep[hand].max()), 3))
    for cut in np.arange(0.10, 0.30, 0.01):
        cs = [c for c in components(hand & (dep > cut)) if len(c) >= 8]
        print('DIAG', side, round(cut, 2), [(len(c), np.round(co[c].mean(0), 2).tolist()) for c in cs])
