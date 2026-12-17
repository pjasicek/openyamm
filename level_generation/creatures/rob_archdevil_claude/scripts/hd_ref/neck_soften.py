"""Neck weights spread over a longer span (motion audit: head region 21 % bad in Fidget2 and Death2, hotspot Bip01 Head_h,
against MM9's 15-16 %): the head was rigid above the chin-nape plane with a 9 cm ramp, so MM9's head turns and nods
stretched and squashed a thin band of throat and nape faces. Every bone weight (helpers included) is relaxed by
neighbour averaging in a band from BAND_LO under the plane to BAND_HI over it, the vertices outside the band fixed
(the skull stays rigid, the shoulders keep theirs); the beard (part 4), tusks (fpart 5) and pauldron plates (fpart 8)
are left as they were. UVs and the painted faces are untouched. Args: <in blend> <out blend> [iterations]"""
import bpy, sys, json
import numpy as np
a = sys.argv[sys.argv.index('--') + 1:]
IN, OUT = a[:2]; ITS = int(a[2]) if len(a) > 2 else 24
BAND_LO, BAND_HI = -0.15, 0.035
bpy.ops.wm.open_mainfile(filepath=IN)
body = bpy.data.objects['Body']; me = body.data; n = len(me.vertices)
P = np.array([v.co[:] for v in me.vertices])
C = np.array([0, -0.02, 0.74]); N = np.array([0, -0.35, 0.937]); N /= np.linalg.norm(N)
d = (P - C) @ N
nf = len(me.polygons)
part = np.zeros(nf, np.int32); me.attributes['part'].data.foreach_get('value', part)
fpart = np.zeros(nf, np.int32); me.attributes['fpart'].data.foreach_get('value', fpart)
keep = np.zeros(n, bool)
for p, pa, fp in zip(me.polygons, part, fpart):
    if pa == 4 or fp in (5, 8):
        keep[list(p.vertices)] = True
band = (d > BAND_LO) & (d < BAND_HI) & (np.abs(P[:, 0]) < 0.22) & ~keep
gn = [g.name for g in body.vertex_groups]
W = np.zeros((n, len(gn)))
for v in me.vertices:
    for g in v.groups: W[v.index, g.group] = g.weight
nbr = [[] for _ in range(n)]
for e in me.edges:
    x, y = e.vertices; nbr[x].append(y); nbr[y].append(x)
ids = np.nonzero(band)[0]
hi = gn.index('Bip01 Head')
before = W[ids, hi].copy()
for _ in range(ITS):
    W[ids] = 0.5 * W[ids] + 0.5 * np.array([W[nbr[i]].mean(0) if nbr[i] else W[i] for i in ids])
order = np.argsort(-W, axis=1)
for i in ids:
    k4 = order[i, :4]; row = np.zeros(len(gn)); row[k4] = W[i, k4]; row[row < 0.015] = 0
    W[i] = row / max(row.sum(), 1e-9)
for j, g in enumerate(body.vertex_groups):
    g.remove([int(i) for i in ids])
    for i in ids:
        if W[i, j] > 0: g.add([int(i)], float(W[i, j]), 'REPLACE')
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print('NECK ' + json.dumps({'band_vertices': int(len(ids)), 'iterations': ITS,
                            'head_weight_mean_before': round(float(before.mean()), 3), 'after': round(float(W[ids, hi].mean()), 3)}))
