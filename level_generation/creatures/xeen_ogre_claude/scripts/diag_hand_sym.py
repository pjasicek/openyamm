"""Diagnostic: how symmetric are the two hands (nearest distance of each L-hand vertex to the mirrored R hand), and the
fitted finger chains of both sides (fingers_fit.json) mirrored against each other. Args: -- <rig blend>"""
import bpy, sys, os, json
import numpy as np
from mathutils.kdtree import KDTree
blend = sys.argv[sys.argv.index('--') + 1]
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
body = bpy.data.objects['Body']; me = body.data
J = json.load(open(os.path.join(HERE, 'work', 'joints_final.json')))['joints']
co = np.array([tuple(body.matrix_world @ v.co) for v in me.vertices])
PV = np.zeros(len(me.vertices), np.int32); me.attributes['piece'].data.foreach_get('value', PV)
sel = {}
for s in 'LR':
    wr = np.array(J[f'{s}_Hand']); sel[s] = np.where((PV == 0) & (np.linalg.norm(co - wr, axis=1) < 0.28) & (np.sign(co[:, 0]) == np.sign(wr[0])) & (co[:, 2] < wr[2] + 0.02))[0]
R = co[sel['R']] * np.array([-1, 1, 1]); kd = KDTree(len(R))
for i, p in enumerate(R): kd.insert(p, i)
kd.balance()
d = np.array([kd.find(co[i])[2] for i in sel['L']])
print('SYM L hand to mirrored R hand: verts', len(d), 'median cm', round(float(np.median(d)) * 100, 2), 'p90', round(float(np.percentile(d, 90)) * 100, 2), 'max', round(float(d.max()) * 100, 2))
F = json.load(open(os.path.join(HERE, 'work', 'fingers_fit.json')))
for n in F['R']:
    r = np.array(F['R'][n]) * np.array([-1, 1, 1]); l = np.array(F['L'][n])
    print('SYM', n, 'R tip', np.round(r[-1], 3).tolist(), 'L tip', np.round(l[-1], 3).tolist(), 'knuckle R', np.round(r[0], 3).tolist(), 'L', np.round(l[0], 3).tolist())
