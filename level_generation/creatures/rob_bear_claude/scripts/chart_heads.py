"""Per UV chart of the bear: 3D area, Head-weighted share, Neck1 share, centre (to see whether the head has its own
charts). Reads a UV'd blend, changes nothing.

    chart_heads.py -- <uv.blend>
"""
import bpy
import sys

import numpy as np

bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index('--') + 1])
mesh = bpy.data.objects['Bear']
me = mesh.data
uvl = me.uv_layers['UVMap'].data
n = len(me.polygons)
# union-find on faces sharing an edge with identical UVs
parent = list(range(n))


def find(a):
    while parent[a] != a:
        parent[a] = parent[parent[a]]
        a = parent[a]
    return a


edge_owner = {}
for p in me.polygons:
    for k, li in enumerate(p.loop_indices):
        lj = p.loop_indices[(k + 1) % len(p.loop_indices)]
        a, b = me.loops[li].vertex_index, me.loops[lj].vertex_index
        ua, ub = tuple(np.round(uvl[li].uv, 6)), tuple(np.round(uvl[lj].uv, 6))
        key = (min(a, b), max(a, b))
        val = (ua, ub) if a < b else (ub, ua)
        if key in edge_owner and edge_owner[key][1] == val:
            ra, rb = find(p.index), find(edge_owner[key][0])
            parent[ra] = rb
        else:
            edge_owner.setdefault(key, (p.index, val))
lab = np.array([find(i) for i in range(n)])
gi = {g.name: g.index for g in mesh.vertex_groups}


def wsum(name):
    return np.array([sum(g.weight for g in v.groups if g.group == gi[name]) for v in me.vertices])


wh, wn = wsum('Head'), wsum('Neck1')
area = np.array([p.area for p in me.polygons])
fh = np.array([wh[list(p.vertices)].mean() for p in me.polygons])
fn = np.array([wn[list(p.vertices)].mean() for p in me.polygons])
cen = np.array([p.center[:] for p in me.polygons])
rows = []
for c in np.unique(lab):
    m = lab == c
    a = area[m].sum()
    hs = (area[m] * (fh[m] >= 0.5)).sum() / a
    if (area[m] * fh[m]).sum() > 0.002 or hs > 0.2:
        rows.append((a, hs, (area[m] * fn[m]).sum() / a, cen[m].mean(0), m.sum()))
rows.sort(key=lambda r: -r[0])
print('CHARTS', len(np.unique(lab)), 'total area %.3f m2, head-weighted area %.3f' % (area.sum(), (area * (fh >= .5)).sum()))
for a, hs, ns, c, k in rows[:20]:
    print('CHART area %.4f faces %4d head %.2f neck %.2f centre %s' % (a, k, hs, ns, np.round(c, 2)))
