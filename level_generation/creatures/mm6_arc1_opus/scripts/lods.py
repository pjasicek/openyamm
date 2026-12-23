"""LOD1-3 with the shared tools/build_actor_lods.py: lods.py -- <lod0.glb> <out.glb>.
LOD1: half the triangles, collapsed group by group, UVs of LOD0. LOD2 and LOD3: a budget per group (BUDGET) and only the SHAPE here; far_maps.py gives them UVs and maps of their own, so their UVs
are only a code: u = (number of the family + .5) / 32. Before the collapse: hidden faces go, a layer under another steps back, the arrows are thinned as pieces (never collapsed as a bunch).
Head, bow hand and the outline of the hair get their triangles first. Four influences only (opus_wave/see_through.py reads one set of joints)."""
import sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parents[2] / 'tools')); import build_actor_lods as b
import bpy, bmesh, numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
a = sys.argv[sys.argv.index('--') + 1:]; g = np.load(P / 'work/rig_split.npz'); V, F, FAM, INN = g['v'], g['f'], g['fam'].astype(str), g['inner'].astype(bool); PN = np.array([str(x) for x in g['parts']])[g['part'][F[:, 0]]]; NM = [str(x) for x in g['names']]
CODE = ['Face', 'Hair', 'Eye', 'Skin', 'Bodice', 'Trim', 'Cap', 'Sleeve', 'Frill', 'Trousers', 'Boot', 'Sole', 'Strap', 'Buckle', 'Quiver', 'Bracer', 'Choker', 'String', 'Shaft', 'Nock', 'Vane']      # far_maps.py reads the same list
def group(i):
    f, p = FAM[i], PN[i]; s = p[-1] if p[-2:] in ('.L', '.R') else {'L': 'L', 'R': 'R'}.get(p[5:6], '') if f in ('Boot', 'Sole') else ''
    if f == 'Skin': return 'Arm' + s if p.startswith('Arm') else 'Chest'
    if f == 'Sleeve': return 'Shirt' if p.startswith(('Shirt', 'Skin')) else 'Sleeve' + s
    if f == 'Trim': return 'Bodice' if p == 'Bodice' else 'Rim' + s
    return p if f in ('Shaft', 'Nock', 'Vane') else f + s
GR = np.array([group(i) for i in range(len(F))], dtype='<U12'); GR[(GR == 'Shirt') & (FAM == 'Skin')] = 'Chest'; GR[len(F) - int(g['wisps']) if 'wisps' in g else len(F):] = 'Wisp'      # the single thin locks of head_fix.py: whole on LOD1, gone after it
T0 = KDTree(len(F)); [T0.insert(x, i) for i, x in enumerate(V[F].mean(1))]; T0.balance()
BUDGET = {2: dict(Face=490, Hair=400, EyeL=18, EyeR=18, ArmL=255, ArmR=240, Chest=76, Bodice=300, RimL=16, RimR=16, CapL=24, CapR=24, Shirt=92, SleeveL=80, SleeveR=80, FrillL=26, FrillR=26, Trousers=120, BootL=145, BootR=145, Strap=32, Buckle=0, Quiver=36, Bracer=22, Choker=40, String=12),
          3: dict(Face=290, Hair=190, EyeL=8, EyeR=8, ArmL=160, ArmR=146, Chest=46, Bodice=165, RimL=0, RimR=0, CapL=14, CapR=14, Shirt=58, SleeveL=48, SleeveR=48, FrillL=16, FrillR=16, Trousers=70, BootL=84, BootR=84, Strap=20, Quiver=22, Bracer=16, Choker=28, String=12)}
MOUTH = 1.5325; TUBES = ('RimL', 'RimR', 'Shirt', 'SleeveL', 'SleeveR', 'FrillL', 'FrillR')
# Binding, shirt, sleeve and frill of an arm on LOD2 and LOD3: ONE closed tube from LOD0's own rings (part, row; all have the same 20 columns), from under the leather of the armhole over the hem of the frill to its inner ring,
# closed there by a fan round the arm. Collapsed one by one they tore apart, and one saw the landscape through the raised arm (Attack). COLS: every n-th column.
PARTS = [str(x) for x in g['parts']]; ROWS = lambda n: V[np.nonzero(g['part'] == PARTS.index(n))[0]].reshape(-1, 20, 3)
TUBE = {2: [('Trim', 0), ('Trim', 2), ('Shirt', 0), ('Shirt', 2), ('Sleeve', 0), ('Sleeve', 2), ('Sleeve', 4), ('Sleeve', 6), ('Sleeve', 8), ('Frill', 1), ('Frill', 2), ('Frill', 4), ('Frill', 5)],
        3: [('Trim', 0), ('Shirt', 0), ('Shirt', 2), ('Sleeve', 0), ('Sleeve', 4), ('Sleeve', 7), ('Frill', 1), ('Frill', 2), ('Frill', 5)]}; COLS = {2: 2, 3: 2}; TUCK = .009; CREASE = (('Trim', 0), ('Frill', 2), ('Frill', 5))      # rows with two sets of vertices, or the normals of the two sides cancel out: black dots along the hem
def tube(q, s, level):
    """q: a bmesh of the whole LOD0; back comes the tube of side s, each face with its family in the layer 'fam'"""
    kd = KDTree(len(q.verts)); [kd.insert(v.co, v.index) for v in q.verts]; kd.balance(); q.verts.ensure_lookup_table(); R = []; rows = TUBE[level]; lay = q.faces.layers.int.new('fam'); old = list(q.faces); mat = None
    def at(x): c, i, d = kd.find(x); assert d < 1e-4, d; return q.verts[i]
    near = np.nonzero(np.isin(GR, ['Rim' + s, 'Shirt', 'Sleeve' + s, 'Frill' + s]))[0]
    mat = q.faces[T0Q(q, near[0])].material_index
    for n, r in rows: R.append([at(x) for x in ROWS(f'{n}.{s}')[r][::COLS[level]]])
    m = len(R[0]); new = lambda e, co: q.verts.new(co, e); T = [[new(v, v.co) for v in r] for r in R]; ax = lambda r: sum((v.co for v in r), Vector()) / m
    low = [new(v, v.co + (v.co - ax(R[0])).normalized() * TUCK - Vector((.007 if s == 'L' else -.007, 0, 0))) for v in R[0]]      # under the leather, so that its coarse edge may wander
    U = [[new(v, v.co) for v in r] if x in CREASE else t for r, x, t in zip(R, rows, T)]; T.insert(0, low); U.insert(0, low); names = ['Trim'] + [n for n, _ in rows]; made = []
    def face(vs, n): f = q.faces.new(vs); f[lay] = CODE.index(n) + 1; f.material_index = mat; f.smooth = True; made.append(f)
    for a_ in range(len(T) - 1):
        n = names[a_ + 1]; n = ('Trim' if names[a_] == 'Trim' else 'Sleeve') if n == 'Shirt' else n
        for k in range(m):
            j = (k + 1) % m; w, x, y, z = U[a_][k], U[a_][j], T[a_ + 1][j], T[a_ + 1][k]
            for t in (((w, x, y), (w, y, z)) if (w.co - y.co).length < (x.co - z.co).length else ((w, x, z), (x, y, z))): face(t, n)
    c = new(R[-1][0], ax(R[-1])); d = q.verts.layers.deform.active; c[d].clear()
    for v in R[-1]:
        for k, x in v[d].items(): c[d][k] = c[d].get(k, 0) + x / m
    for k in range(m): face((U[-1][k], U[-1][(k + 1) % m], c), 'Frill')
    i = 4; f = next(f for f in made if T[i + 2][0] in f.verts and U[i + 1][0] in f.verts); f.normal_update()
    if f.normal.dot(f.calc_center_median() - ax(T[i + 1])) < 0: bmesh.ops.reverse_faces(q, faces=made)
    bmesh.ops.delete(q, geom=old, context='FACES'); bmesh.ops.delete(q, geom=[v for v in q.verts if not v.link_faces], context='VERTS'); q.normal_update()
ALLCOL = np.concatenate([ROWS('Trim.' + s)[0] for s in 'LR']); HOLD = np.concatenate([ROWS('Trim.' + s)[0][::2] for s in 'LR'])      # the leather ends on the tube's own columns
def hem_ring(q):
    kd = KDTree(len(q.verts)); [kd.insert(v.co, v.index) for v in q.verts]; kd.balance(); q.verts.ensure_lookup_table(); at = lambda x: q.verts[kd.find(x)[1]]; tm = {}
    for s in 'LR':
        X = ROWS('Trim.' + s)[0]
        for i in range(1, 20, 2): a_, b_ = at(X[i]), at(X[i - 1]); assert (a_.co - Vector(X[i])).length < 1e-4; tm[a_] = b_
    bmesh.ops.weld_verts(q, targetmap=tm); bmesh.ops.dissolve_degenerate(q, edges=q.edges[:], dist=1e-6)
def snap(r):
    """after the collapse: the open edge of the leather back onto the held columns"""
    e = {}
    for x in r.polygons:
        for k in x.edge_keys: e[k] = e.get(k, 0) + 1
    b_ = np.array(sorted({v for k, c in e.items() if c == 1 for v in k})); X = np.array([r.vertices[i].co for i in b_]); lost = 0; moved = []
    for h in HOLD: d = np.linalg.norm(X - h, axis=1); lost += d.min() > 1e-4
    for i, x in zip(b_, X):
        side = HOLD[:10] if x[0] > 0 else HOLD[10:]; A, B = side, np.roll(side, -1, 0); t = np.clip(((x - A) * (B - A)).sum(1) / ((B - A) ** 2).sum(1), 0, 1); y = A + t[:, None] * (B - A); d = np.linalg.norm(y - x, axis=1); k = d.argmin()
        if 1e-5 < d[k] < .02: r.vertices[i].co = y[k]; moved.append(d[k] * 1000)
    print('armhole edge: columns lost', int(lost), 'edge corners moved', len(moved), 'mm', np.round(moved, 1).tolist())
def T0Q(q, i):
    c = Vector(V[F[i]].mean(0)); return min(q.faces, key=lambda f: (f.calc_center_median() - c).length_squared).index
RANK = dict(Skin=0, Face=0, Trousers=1, Sleeve=1, Frill=2, Choker=2, Bracer=2, Boot=2, Trim=2, Bodice=2, Cap=3, Hair=3, Strap=4); OVER = {r: BVHTree.FromPolygons(V.tolist(), F[np.isin(FAM, [k for k, v in RANK.items() if v > r]) & ~INN].tolist()) for r in range(4)}
CHOKER = BVHTree.FromPolygons(V.tolist(), F[FAM == 'Choker'].tolist()); BRACER = BVHTree.FromPolygons(V.tolist(), F[(FAM == 'Bracer') & ~INN].tolist()); CAPS = BVHTree.FromPolygons(V.tolist(), F[(FAM == 'Cap') & ~INN].tolist()); weld = b.weld_skin_seams; calls = []; GROUPS = []
def openness():
    """share of the half sphere over each face of LOD0 that nothing covers within 25 cm (far_maps.py reads hair and face only from what one sees)"""
    t = BVHTree.FromPolygons(V.tolist(), F.tolist()); r = np.random.default_rng(0).normal(size=(96, 3)); r /= np.linalg.norm(r, axis=1)[:, None]; X = V[F]; N = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; out = np.ones(len(F))
    for i in range(len(F)):
        c = X[i].mean(0) + N[i] * 5e-4; d = [x for x in r if x @ N[i] > .15]; out[i] = np.mean([t.ray_cast(Vector(c), Vector(x), .25)[0] is None for x in d])
    np.savez(Path(a[1]).parent / 'open.npz', centre=X.mean(1), open=out); return out
OPEN = openness()
def shells():
    """faces that may go before the collapse: linings (the same piece lies within 9 mm behind them and has more sky) and covered faces more than 3.5 cm away from anything open"""
    X = V[F]; c = X.mean(1); N = np.cross(X[:, 1] - X[:, 0], X[:, 2] - X[:, 0]); N /= np.maximum(np.linalg.norm(N, axis=1), 1e-12)[:, None]; lin, far = np.zeros(len(F), bool), np.zeros(len(F), bool)
    key = np.unique(np.round(V, 5), axis=0, return_inverse=True)[1].ravel()[F]; ed = {}; nb = [[] for _ in F]
    for i, t in enumerate(key):
        for x in range(3): ed.setdefault((GR[i], *sorted((t[x], t[(x + 1) % 3]))), []).append(i)
    for x in ed.values(): [nb[i].append(j) for i in x for j in x if i != j and N[i] @ N[j] > .1]
    for n in np.unique(GR):
        k = np.nonzero(GR == n)[0]; t = BVHTree.FromPolygons(V.tolist(), F[k].tolist())
        for i in k:
            h = t.ray_cast(Vector(c[i] - N[i] * 3e-4), Vector(-N[i]), .009); lin[i] = h[0] is not None and N[k[h[2]]] @ N[i] < -.3 and OPEN[i] < OPEN[k[h[2]]] - .08 and OPEN[i] < .55
        for _ in range(8): lin[k] = [np.mean([lin[i], *lin[nb[i]]]) > (.5 if not lin[i] else .4) for i in k]      # a lining goes as a sheet, never as single faces
        if n[:5] in ('Frill', 'Brace'):                         # rings round the arm: everything that looks at the arm is lining
            q = g['pos'][[NM.index(f'B_{"R" if n[-1] == "R" and n[:5] == "Frill" else "L"}_{x}') for x in ('UpperArm', 'Forearm', 'Hand')]]; best = np.full(len(k), 9.); ax = np.zeros((len(k), 3))
            for A, B in ((q[0], q[1]), (q[1], q[2])): u = np.clip((c[k] - A) @ (B - A) / ((B - A) @ (B - A)), 0, 1); z = A + u[:, None] * (B - A); m = np.linalg.norm(c[k] - z, axis=1); ax[m < best] = z[m < best]; best = np.minimum(best, m)
            lin[k] = ((c[k] - ax) * N[k]).sum(1) < 0
        if n == 'Bodice': lin[k] |= (c[k, 2] < 1.12) & (((c[k, :2] - V[np.unique(F[k])][:, :2].mean(0)) * N[k][:, :2]).sum(1) < -.02)
        if n[:5] in ('Shaft', 'Vane_', 'Nock_', 'Strin', 'EyeL', 'EyeR'): lin[k] = False
        o = k[(OPEN[k] > .06) & ~lin[k]]
        if len(o): kd = KDTree(len(o)); [kd.insert(c[x], int(x)) for x in o]; kd.balance(); far[k] = [kd.find(c[i])[2] > (.018 if n in ('Face', 'Hair') else 9. if n in ('Shirt', 'Chest') else .035) for i in k]
    for n in np.unique(GR): print('  drop', n, 'of', int((GR == n).sum()), 'lining', int(lin[GR == n].sum()), 'covered', int((far & ~lin)[GR == n].sum()))
    return lin, far
LIN, FAR = shells(); EDGE = (GR == 'Bodice') & (np.linalg.norm(V[F].reshape(-1, 1, 3) - np.concatenate([ROWS('Trim.' + s)[0] for s in 'LR'])[None], axis=2).min(1).reshape(-1, 3).min(1) < 1e-4); print('leather faces at the armholes', int(EDGE.sum()), 'would have gone', int((EDGE & (LIN | FAR)).sum())); LIN &= ~EDGE; FAR &= ~EDGE
def keep_weight(n, me):
    """how freely a vertex may go: 1 free, near 0 held"""
    v = np.array([x.co for x in me.vertices]); w = np.ones(len(v)); G = lambda c, r: np.exp(-(((v - c) / r) ** 2).sum(1))
    if n == 'Face':
        E = V[g['part'] == [str(x) for x in g['parts']].index('Eye.L')].mean(0); w *= 1 - .9 * np.maximum.reduce([G((s * E[0], E[1] - .01, E[2]), (.022, .03, .014)) for s in (1, -1)]); w *= 1 - .85 * G((0, E[1] - .025, E[2] - .066), (.030, .03, .014)); w *= 1 - .7 * G((0, E[1] - .035, E[2] - .035), (.016, .03, .022)); w *= np.where(v[:, 1] < -.06, 1, 1.); w *= 1 - .93 * G((0, E[1] - .022, E[2] + .004), (.024, .03, .017)); w[(v[:, 1] < -.05) & (w > .5)] = .5      # eyes, mouth, nose, and the bridge, which else folds into a crease between the eyes
    if n == 'Hair': w[:] = .7; w[v[:, 2] < 1.53] = .5; w[(v[:, 1] < -.08) & (v[:, 2] < 1.66)] = .4
    if n == 'Bodice': w = np.where(np.linalg.norm(v[:, None] - HOLD[None], axis=2).min(1) < 1e-4, 0., 1.)
    if n[:3] == 'Arm': k = [i for i, x in enumerate(GROUPS) if 'Hand' in x or 'Finger' in x]; w = np.array([1 - .75 * min(1, sum(q.weight for q in x.groups if q.group in k)) for x in me.vertices]); w *= 1 - .9 * G(g['pos'][NM.index(f'B_{n[3]}_Forearm')], (.05, .05, .05))      # the elbow: else the raised arm loses it inside the frill
    return w
def reduce(bm):
    weld(bm); calls.append(1); level = (len(calls) - 1) // 2 + 1; kd = {}; src = bpy.data.meshes.new('src'); bm.faces.index_update(); bm.to_mesh(src); lost = 0
    for f in bm.faces:
        q, i, d = T0.find(f.calc_center_median()); assert d < 2e-4, d
        n = GR[i]
        if level > 1 and n in TUBES: continue
        if level > 1 and (FAR[i] and n[:3] != 'Arm' or LIN[i] and n not in ('ArmL', 'ArmR', 'Face') or FAM[i] == 'Sole'): lost += 1; continue
        if n[:5] in ('Shaft', 'Vane_', 'Nock_') and level > 1:
            k = n.split('_'); drop = level == 3 and int(k[1]) in (1, 5) or k[0] == 'Vane' and k[2] in ('2', '1' if level == 3 else '2')
            if drop: continue
        kd.setdefault(n, []).append(f.index)
    bm.clear(); got = {}
    if level > 1 and 'Bodice' in kd: kd.update(TubeL=[], TubeR=[])
    for n, faces in sorted(kd.items()):
        budget = 9999 if n[:4] == 'Tube' else (len(faces) if n[:4] in ('Eye', 'Stri', 'Shaf', 'Vane', 'Nock', 'Wisp') else len(faces) * .5) if level == 1 else BUDGET[level].get(n, dict(Shaft=6, Nock=6 if level == 2 else 0, Vane=4).get(n.split('_')[0], 0))
        if not budget: continue
        q = bmesh.new(); q.from_mesh(src); q.faces.ensure_lookup_table(); keep = set(faces)
        if n[:4] == 'Tube': tube(q, n[4], level); q.faces.ensure_lookup_table(); keep = set(range(len(q.faces))); q.faces.index_update()
        bmesh.ops.delete(q, geom=[f for f in q.faces if f.index not in keep], context='FACES'); bmesh.ops.delete(q, geom=[v for v in q.verts if not v.link_faces], context='VERTS'); q.normal_update(); q.faces.ensure_lookup_table(); fam = 'Sleeve' if n[:4] == 'Tube' else FAM[T0.find(q.faces[0].calc_center_median())[1]]
        if level > 1 and RANK.get(fam, 9) < 4:                 # what lies under another layer steps back before the coarse triangles cut through it
            t = OVER[RANK[fam]] if fam != 'Face' else CHOKER; t = CAPS if n[:4] == 'Tube' else t; q.verts.index_update(); off = np.array([t.ray_cast(v.co + v.normal * 2e-4, v.normal, .035)[0] is not None for v in q.verts], float); nb = [[e.other_vert(v).index for e in v.link_edges] for v in q.verts]
            for _ in range(2): off = np.array([min(off[i], np.mean(off[x])) if x else off[i] for i, x in enumerate(nb)])
            if fam == 'Bodice' or n[:4] == 'Tube': off *= np.linalg.norm(np.array([v.co for v in q.verts])[:, None] - ALLCOL[None], axis=2).min(1) > 1e-4      # leather and tube stay together
            if fam != 'Hair':
                for v in q.verts: v.co -= v.normal * off[v.index] * (.005 if level == 2 else .009) * (1.7 if n in ('Face', 'Chest') and v.co.z > 1.42 else 1)
        if level > 1 and n == 'Bodice': hem_ring(q)
        if level > 1 and n == 'ArmL':                          # the coarse bracer is a thin box: the arm in it gets thinner
            for v in q.verts:
                if BRACER.ray_cast(v.co - v.normal * .002, v.normal, .035)[0] is not None: v.co -= v.normal * (.005 if level == 2 else .010)
        if level > 1 and n == 'Face':                          # the lips are sewn, or the collapse opens them
            pk = [f for f in q.faces if (lambda c: abs(c.x) < .032 and c.y < -.12 and abs(c.z - MOUTH) < .009)(f.calc_center_median()) and f.normal.y > -.12]; bmesh.ops.delete(q, geom=pk, context='FACES'); bmesh.ops.delete(q, geom=[v for v in q.verts if not v.link_faces], context='VERTS'); print('mouth pocket', len(pk)); m = [v for v in q.verts if abs(v.co.x) < .030 and v.co.y < -.08 and abs(v.co.z - MOUTH) < .004]; bmesh.ops.remove_doubles(q, verts=m, dist=.0042); bmesh.ops.dissolve_degenerate(q, edges=q.edges[:], dist=1e-6); print('mouth', round(MOUTH, 4), len(m), '->', sum(v.is_valid for v in m))
        if level > 1 and fam == 'Boot':                        # the boot takes over the place of its sole
            lo = min(v.co.z for v in q.verts)
            for v in q.verts: v.co.z = (v.co.z - lo) * .06 / (.06 - lo) if v.co.z < .06 else v.co.z
        if level > 1 and fam == 'Strap':
            for v in q.verts: v.co += v.normal * (.0015 if level == 2 else .003)
        me = src.copy(); q.to_mesh(me); q.free(); o = bpy.data.objects.new('tmp', me); bpy.context.scene.collection.objects.link(o); [o.vertex_groups.new(name=x) for x in GROUPS]; m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, budget / len(me.polygons)); m.use_collapse_triangulate = True
        if level > 1 and n in ('Face', 'Hair', 'ArmL', 'ArmR', 'Bodice'): w = o.vertex_groups.new(name='give'); [w.add([i], float(x), 'REPLACE') for i, x in enumerate(keep_weight(n, me))]; m.vertex_group = 'give'; m.vertex_group_factor = 4
        dg = bpy.context.evaluated_depsgraph_get(); r = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg); k = n.split('_')[0]; got[k] = got.get(k, 0) + len(r.polygons); bpy.data.objects.remove(o)
        if level > 1 and n == 'Bodice': snap(r)
        if level > 1:
            uv = r.uv_layers.active or r.uv_layers.new(name='UVMap'); k_ = np.nonzero(GR == n)[0]; t = KDTree(len(k_)); [t.insert(V[F[x]].mean(0), int(x)) for x in k_]; t.balance(); own = r.attributes.get('fam')
            for x in r.polygons:
                u = ((own.data[x.index].value - 1 if n[:4] == 'Tube' else CODE.index(FAM[t.find(x.center)[1]])) + .5) / 32
                for l in x.loop_indices: uv.data[l].uv = (u, .5)
        bm.from_mesh(r)
    dl = bm.verts.layers.deform.active; k = len(GROUPS)
    for v in bm.verts:
        if k in v[dl]: del v[dl][k]
    print('LOD', level, sum(got.values()), 'hidden faces dropped', lost, got)
def hook(bm):
    if not GROUPS: GROUPS.extend(x.name for x in bpy.data.objects['Archer'].vertex_groups)
    reduce(bm)
b.weld_skin_seams = hook
print('LOD triangles:', b.generate(Path(a[0]), Path(a[1]), 'Archer', ratios=(.9999, .9998, .9997), max_influences=4, material_ratios={}, protected_points=np.unique(V[F[FAM == 'String']].reshape(-1, 3), axis=0).tolist()))
