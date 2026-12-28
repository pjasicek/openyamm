"""uv.py <Head|Body|Bill> [quick] (Blender): layout of one texture set with the shared UV tool (PartUV charts, seam pass, sparrow). Reads work/tex/frozen, writes work/tex/uv_<set>.json and
work/tex/geo_<set>.npz: v, f, uv per corner, n corner normals, tag per face, lin (quarter scale, never painted from a picture). Locked once frozen/geo_<set>.npz exists: every run packs differently."""
import bpy, sys, json
from pathlib import Path
import numpy as np
P = Path(__file__).resolve().parents[3]; W = P / 'work/tex'; sys.path.insert(0, str(P.parent / 'claude_shared')); import uv_atlas
a = sys.argv[sys.argv.index('--') + 1:]; which = a[0]; assert 'quick' in a or 'again' in a or not (W / f'frozen/geo_{which}.npz').exists(), 'locked'
g = np.load(W / ('frozen/bill.npz' if which == 'Bill' else 'frozen/rig.npz')); V, F, w0 = g['v'], g['f'], g['w']; tag = np.array([str(x) for x in g['mats']])[g['mat']]; names = [str(x) for x in g['names']]; J = {n: g['pos'][i] for i, n in enumerate(names)}
fc = V[F].mean(1); cr = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); fn = cr / np.maximum(np.linalg.norm(cr, axis=1), 1e-14)[:, None]
head = np.isin(tag, ('Eye', 'Lock', 'Root', 'Ring')) | ((tag == 'Skin') & (np.abs(fc[:, 0]) < .115) & (fc[:, 2] > 1.462 + .30 * (fc[:, 1] + .06)))
lin = tag == 'Lining'
for s in ('LR' if which != 'Bill' else ''):                                                              # inside of the bracers, bottoms of the soles, inside of the boot tops
    k = tag == 'Cuff' + s; e, h = J[f'B_{s}_Forearm'], J[f'B_{s}_Hand']; ax = (h - e) / np.linalg.norm(h - e); r = fc - e; r = r - (r @ ax)[:, None] * ax; lin |= k & ((r * fn).sum(1) < -.2 * np.linalg.norm(r, axis=1))
    k = tag == 'Boot' + s; c = V[np.unique(F[k])]; top = c[:, 2].max(); mid = c[c[:, 2] > top - .10][:, :2].mean(0); q = fc[:, :2] - mid; lin |= k & (fc[:, 2] > top - .14) & ((q * fn[:, :2]).sum(1) < -.3 * np.linalg.norm(q, axis=1))
never = np.zeros(len(F), bool) if which == 'Bill' else np.load(W / 'seen.npy') == 0      # behind other parts in every pose looked at (seen.py)
low = np.isin(tag, ('SoleL', 'SoleR')) & (fn[:, 2] < -.7)
def solid(m, ring=True):
    """only closed hidden areas: no face that touches a seen one, no crumbs under 12 faces"""
    s = np.zeros(len(V), bool); s[F[~m]] = True; m = m & ~(ring & s[F].any(1)); lab = np.arange(len(V)); G = F[m]
    for _ in range(200): x = lab[G].min(1); y = lab.copy(); [np.minimum.at(y, G[:, c], x) for c in range(3)]; lab = y
    l = lab[F[:, 0]]; n = np.bincount(l[m], minlength=len(V)); return m & (n[l] >= 12)
rare = np.zeros(len(F), bool)
if which != 'Bill': sv = np.load(W / 'seen.npy'); rare = (solid(never, False) | solid(sv < .035)) & ~lin & (which == 'Body'); never = solid(never); rare &= ~never; print('hidden faces', int(never.sum()), 'seldom seen', int(rare.sum()))
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def make(name, k):
    u, i = np.unique((F + ((lin | never)[:, None] * len(V)) + rare[:, None] * 2 * len(V))[k], return_inverse=True); i = i.reshape(-1, 3); u = u % len(V); me = bpy.data.meshes.new(name); me.from_pydata(V[u].tolist(), [], i.tolist()); me.polygons.foreach_set('use_smooth', [True] * len(i)); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); me.attributes.new('fid', 'INT', 'FACE').data.foreach_set('value', np.flatnonzero(k).astype('i4')); x = w0[u]
    if which == 'Bill': o.vertex_groups.new(name='Root').add(list(range(len(u))), 1., 'REPLACE')
    else:
        for j in np.flatnonzero(x.max(0) > .004):
            vg = o.vertex_groups.new(name=names[j]); [vg.add([int(q)], float(x[q, j]), 'REPLACE') for q in np.flatnonzero(x[:, j] > .004)]
    def group(n, m):
        m = m[k]
        if m.any(): vg = o.vertex_groups.new(name=n); vg.add([int(q) for q in np.unique(i[m])], 1., 'REPLACE')
    if name == 'Head': group('FACE', (tag == 'Skin') & (fc[:, 1] < -.055) & (fc[:, 2] > 1.47)); group('EARS', (tag == 'Skin') & (np.abs(fc[:, 0]) > .073) & (fc[:, 2] > 1.53)); group('NECK', (tag == 'Skin') & (fc[:, 2] < 1.50) & (fc[:, 1] > -.09)); group('HAIR', tag == 'Lock'); group('LINE', never)
    elif name == 'Body':
        hand = np.zeros(len(F), bool)
        for s in 'LR': hand |= (tag == 'Skin') & (np.linalg.norm(fc - J[f'B_{s}_Hand'], axis=1) < .17) & (np.abs(fc[:, 0]) > .3)
        group('LINE', lin | never); group('UNDER', low | rare); group('WOOL', (np.char.startswith(tag, 'Fleece') | (tag == 'Hem')) & ~(lin | never | rare)); group('FINE', hand | np.isin(tag, ('Buckle', 'CuffL', 'CuffR')) & ~lin)
    return o
mine = np.ones(len(F), bool) if which == 'Bill' else head if which == 'Head' else ~head; o = make(which, mine); others = [] if which == 'Bill' else [make('Other', ~mine)]; bpy.context.view_layer.objects.active = o; o.select_set(True)
size = dict(Body=2048, Head=1024, Bill=1024)[which]; kw = dict(Head=dict(head_groups=('FACE',), head_factor=1.45, group_factors=dict(EARS=1.2, NECK=.8, HAIR=.75, LINE=.3)), Body=dict(head_groups=(), group_factors=dict(LINE=.12, UNDER=.45, WOOL=.78, FINE=1.03)), Bill={})[which]
rep = uv_atlas.unwrap(o, size=size, margin_px=2, cut_closed=True, vis_objects=others, **kw, **(dict(sparrow_runs=1, sparrow_seconds=20) if 'quick' in a else {}))
print('UV', which, json.dumps({k: v for k, v in rep.items() if k in ('charts_used', 'packer_used', 'fallbacks', 'coverage', 'islands', 'fill', 'use', 'charts', 'seams')}, default=str)[:900]); (W / f'uv_{which}.json').write_text(json.dumps(rep, default=str))
me = o.data; L = len(me.loops); uv = np.empty(L * 2); me.uv_layers.active.data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); lp = np.array([list(p.loop_indices) for p in me.polygons]); fid = np.array([x.value for x in me.attributes['fid'].data]); v = np.array([x.co[:] for x in me.vertices]); f = np.array([p.vertices[:] for p in me.polygons]); ri = F[fid]; d = np.linalg.norm(V[ri][:, :, None] - v[f][:, None], axis=3); od = d.argmin(1); assert np.take_along_axis(d, od[:, None], 1).max() < 3e-5; f = np.take_along_axis(ri, od, 1)
# corner normals: skin, cloth and wool smooth; metal, belt, soles and studs keep edges over 50 degrees
hard = np.isin(tag, ('Buckle', 'Belt', 'SoleL', 'SoleR', 'StudL', 'StudR', 'CuffL', 'CuffR', 'Ring', 'Blade', 'Iron')); at = [[] for _ in range(len(V))]
for i in range(len(F)): [at[x].append(i) for x in F[i]]
n = np.empty((len(f), 3, 3))
for r, i in enumerate(fid):
    for c in range(3): q = np.array(at[f[r, c]]); q = q[(fn[q] @ fn[i] > (.64 if hard[i] else -.4)) & (tag[q] == tag[i])]; s = cr[q].sum(0) if len(q) else cr[i]; l = np.linalg.norm(s); n[r, c] = s / l if l > 1e-14 else fn[i]
np.savez(W / f'geo_{which}.npz', v=V, f=f, uv=uv[lp], n=n, tag=tag[fid], lin=lin[fid], fid=fid); ar = np.linalg.norm(cr[fid], axis=1) / 2; q = uv[lp] * size; ua = np.abs((q[:, 1, 0] - q[:, 0, 0]) * (q[:, 2, 1] - q[:, 0, 1]) - (q[:, 2, 0] - q[:, 0, 0]) * (q[:, 1, 1] - q[:, 0, 1])) / 2; de = np.sqrt(ua / np.maximum(ar, 1e-12)); k = ~lin[fid]
print('GEO', which, len(f), 'triangles, lining', int(lin[fid].sum()), 'px per metre: p10, median, p90', *[round(float(np.interp(p, np.cumsum(np.sort(ar[k])[np.argsort(np.argsort(de[k]))] * 0 + ar[k][np.argsort(de[k])]) / ar[k].sum(), np.sort(de[k])))) for p in (.1, .5, .9)], 'use', round(float(ua.sum() / size ** 2), 3))
