"""Bile Bloat: scale the Smart Topology mesh, fit the sac sphere, find the tentacles and trace their chains.

Args: <meshy glb> <out json> <render prefix>
Size: total height H (claw tips to spike tips) = 1.90 m; claw tips on the floor (z = 0); front -Y (Meshy's front).
Sac sphere: least-squares fit to the main piece's vertices above the fitted centre (the tentacles hang below).
Tentacles: main-piece vertices outside 1.06 x the sac radius and below the sac centre + 0.15 R, split into connected
pieces; each piece's chain = centroids of geodesic-distance bands from its root (the vertices nearest the sac).
"""
import json
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import numpy as np
from common import args, out, reset, import_glb, mesh_objects, components, verts, clay_render

H = 1.90
NB = 4
glb, out_json, prefix = args()[:3]
reset()
import_glb(glb)
obj = mesh_objects()[0]
bpy.context.view_layer.objects.active = obj
obj.select_set(True)
bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
co = verts(obj)
s = H / np.ptp(co[:, 2])
co = co * s
co[:, 0] -= (co[:, 0].max() + co[:, 0].min()) / 2
co[:, 1] -= (co[:, 1].max() + co[:, 1].min()) / 2
co[:, 2] -= co[:, 2].min()
comps = components(obj)
main = comps[0]
is_main = np.zeros(len(co), bool)
is_main[main] = True


def fit_sphere(p):
    A = np.c_[2 * p, np.ones(len(p))]
    b = (p ** 2).sum(1)
    x = np.linalg.lstsq(A, b, rcond=None)[0]
    c = x[:3]
    return c, float(np.sqrt(x[3] + c @ c))


p = co[main]
c, r = fit_sphere(p[p[:, 2] > np.percentile(p[:, 2], 40)])
for _ in range(3):
    d = np.linalg.norm(p - c, axis=1)
    sel = (np.abs(d - r) < 0.12 * r) & (p[:, 2] > c[2] - 0.2 * r)
    c, r = fit_sphere(p[sel])
out('sac centre', c.round(3), 'radius', round(r, 3), 'scale', round(s, 4))
dist = np.linalg.norm(co - c, axis=1)
tent = is_main & (dist > 1.06 * r) & (co[:, 2] < c[2] + 0.15 * r)

# Connected pieces of the tentacle vertex set (edges within it).
me = obj.data
ev = np.zeros(len(me.edges) * 2, np.int64)
me.edges.foreach_get('vertices', ev)
ev = ev.reshape(-1, 2)
keep = tent[ev[:, 0]] & tent[ev[:, 1]]
e = ev[keep]
n = len(co)
adj = [[] for _ in range(n)]
for a, b in e:
    ww = float(np.linalg.norm(co[a] - co[b]))
    adj[a].append((b, ww))
    adj[b].append((a, ww))
lab = np.arange(n)
seen = np.zeros(n, bool)
for v0 in np.nonzero(tent)[0]:
    if seen[v0]:
        continue
    stack = [v0]
    seen[v0] = True
    while stack:
        u = stack.pop()
        lab[u] = v0
        for b, _ in adj[u]:
            if not seen[b]:
                seen[b] = True
                stack.append(b)
import heapq


def dijkstra_from(roots):
    D = np.full(n, np.inf)
    h = []
    for r0 in roots:
        D[r0] = 0.0
        h.append((0.0, int(r0)))
    heapq.heapify(h)
    while h:
        d0, u = heapq.heappop(h)
        if d0 > D[u]:
            continue
        for b, ww in adj[u]:
            if d0 + ww < D[b]:
                D[b] = d0 + ww
                heapq.heappush(h, (D[b], b))
    return D


# Roots: tentacle vertices that touch the sac (an edge to a non-tentacle main vertex).
border = np.zeros(n, bool)
for x, y in ev:
    if tent[x] != tent[y] and is_main[x] and is_main[y]:
        border[x if tent[x] else y] = True
D = np.full(n, np.inf)
pred = np.full(n, -1)
h = [(0.0, int(v)) for v in np.nonzero(border)[0]]
for _, v in h:
    D[v] = 0.0
heapq.heapify(h)
while h:
    d0, u = heapq.heappop(h)
    if d0 > D[u]:
        continue
    for b2, ww in adj[u]:
        if d0 + ww < D[b2]:
            D[b2] = d0 + ww
            pred[b2] = u
            heapq.heappush(h, (D[b2], b2))
# Claw tips, read from the automatic candidates and the coloured renders (the other candidates were knuckle rings):
# 8 tentacles, two long ones (front-left, back-right) reach the floor.
TIPS = [(-0.77, -0.08, 0.62), (-0.67, -0.19, 0.31), (-0.22, -0.35, 0.01), (0.26, -0.23, 0.12), (0.65, -0.12, 0.31),
        (0.70, 0.05, 0.56), (0.76, -0.18, 0.93), (0.25, 0.47, 0.0)]
tv = np.nonzero(tent & np.isfinite(D))[0]
tips = [int(tv[np.argmin(np.linalg.norm(co[tv] - np.array(p), axis=1))]) for p in TIPS]
pieces = []
chains = []
for t in tips:
    path = [t]
    while pred[path[-1]] >= 0:
        path.append(pred[path[-1]])
    path = path[::-1]
    P = co[path]
    seg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    cum = np.r_[0, np.cumsum(seg)]
    L = float(cum[-1])
    # The path runs on the surface: shift each sample to the local cross-section centroid (tentacle verts within
    # 0.07 m of the sample and of similar D).
    J = []
    for i in range(NB + 1):
        q = np.array([np.interp(L * i / NB, cum, P[:, k]) for k in range(3)])
        if 0 < i < NB:
            near = tent & (np.linalg.norm(co - q, axis=1) < 0.09) & (np.abs(D - L * i / NB) < 0.05)
            if near.sum() >= 4:
                q = co[near].mean(0)
        J.append(q)
    J[0] = J[0] + (c - J[0]) * 0.18
    J = np.array(J)
    az = float(np.degrees(np.arctan2(J[0][1] - c[1], J[0][0] - c[0])))
    pieces.append(np.array(path))
    chains.append({'joints': J.round(4).tolist(), 'length': round(L, 3), 'tip': co[t].round(4).tolist(),
                   'azimuth': round(az, 1), 'lowest': round(float(co[t][2]), 3)})
out('tips', len(tips))
chains.sort(key=lambda ch: ch['azimuth'])
for k, ch in enumerate(chains):
    out('chain', k, 'az', ch['azimuth'], 'len', ch['length'], 'tipz', ch['lowest'],
        'root', np.round(ch['joints'][0], 2).tolist(), 'tip', np.round(ch['tip'], 2).tolist())
# Ownership preview: nearest chain within 0.14 m.
own = np.full(n, -1)
best = np.full(n, np.inf)
for k, ch in enumerate(chains):
    J = np.array(ch['joints'])
    for i in range(NB):
        ab = J[i + 1] - J[i]
        tt = np.clip(((co - J[i]) @ ab) / (ab @ ab), 0, 1)
        dd = np.linalg.norm(co - (J[i] + tt[:, None] * ab), axis=1)
        m = tent & (dd < best) & (dd < 0.14)
        own[m] = k
        best[m] = dd[m]
out('owned', [int((own == k).sum()) for k in range(len(chains))], 'tentacle verts unowned', int((tent & (own < 0)).sum()))
pieces = [np.nonzero(own == k)[0] for k in range(len(chains))]
loose = []
for comp in comps[1:]:
    q = co[comp]
    loose.append({'n': int(len(comp)), 'centre': q.mean(0).round(4).tolist(), 'lo': q.min(0).round(4).tolist(),
                  'hi': q.max(0).round(4).tolist()})
json.dump({'scale': s, 'height': H, 'sac_centre': c.round(4).tolist(), 'sac_radius': round(r, 4),
           'bounds': [co.min(0).round(4).tolist(), co.max(0).round(4).tolist()], 'chains': chains, 'loose': loose},
          open(out_json, 'w'), indent=1)
# Colour the tentacle pieces for a bottom / front render.
from common import set_verts
set_verts(obj, co)
cols = obj.data.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
import colorsys
pal = np.array([colorsys.hsv_to_rgb(k / max(len(pieces), 1), 0.9, 0.9) for k in range(len(pieces))])
arr = np.tile([0.8, 0.8, 0.8, 1.0], (n, 1))
for k, v in enumerate(pieces):
    arr[v, :3] = pal[k]
cols.data.foreach_set('color', arr.ravel())
bpy.context.scene.display.shading.color_type = 'VERTEX'
sc = bpy.context.scene
sc.render.engine = 'BLENDER_WORKBENCH'
sc.display.shading.color_type = 'VERTEX'
for v in ('front', 'side', 'low'):
    clay_render(prefix + '_tent', [obj], views=(v,), res=(1000, 1000), color='vertex', extent=2.1,
                look_at=(0, 0, 0.95))
out('done')
