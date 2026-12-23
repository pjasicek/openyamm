"""gait_check.py: old against new GLB of the same model after gait_calm.py. Every key and every half key of the changed gaits, LOD0.
    blender -b --gpu-backend opengl --factory-startup -P gait_check.py -- <old.glb> <new.glb> [--clip NAME ...] [--attach held.glb:Joint ...] [--strip sheet.png] [--only-strip]

FILE    everything but the animation channels of the changed clips is the same, byte for byte
FEET    how far any point of the shoes moved between old and new; lowest point of each shoe; slip = how far a shoe on the floor strays from running back evenly with the ground
SMOOTH  second difference of the joint positions at the keys, the loop closed: a jerk that the repair added would show here
CUT     triangles of two different body parts that cut each other (neighbours on the skin left out): poses with a cut, pairs in the worst pose, deepest cut
GAP     smallest distance of the held thing to each body part (0 = it cuts)
A cut that was there before is not this tool's fault: compare the two columns.
--strip  per clip four rows of 8 phases: old and new from the front, old and new from his left side; the yellow line is the way of the head joint over the whole cycle, the red one the middle of the hips"""
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import argparse, numpy as np
from collections import defaultdict
from mathutils.bvhtree import BVHTree
from gait_gate import load
def quat(q): x, y, z, w = (q / np.linalg.norm(q, axis=-1, keepdims=True)).T; return np.stack([1-2*(y*y+z*z), 2*(x*y-z*w), 2*(x*z+y*w), 2*(x*y+z*w), 1-2*(x*x+z*z), 2*(y*z-x*w), 2*(x*z-y*w), 2*(y*z+x*w), 1-2*(x*x+y*y)], -1).reshape(-1, 3, 3)
def poses(d, acc, clip):
    """World matrices (poses, nodes, 4, 4) at keys and half keys."""
    N = d['nodes']; par = {c: i for i, n in enumerate(N) for c in n.get('children', [])}; ch = {(c['target']['node'], c['target']['path']): clip['samplers'][c['sampler']] for c in clip['channels']}; t = acc(clip['samplers'][0]['input'])[:, 0]; tt = np.sort(np.r_[t, (t[1:] + t[:-1]) / 2]); j = np.clip(np.searchsorted(t, tt, 'right') - 1, 0, len(t) - 2); u = ((tt - t[j]) / (t[j + 1] - t[j]))[:, None]; M = np.tile(np.eye(4), (len(tt), len(N), 1, 1))
    def val(i, k, rest):
        if (i, k) not in ch: return np.repeat(np.array(N[i].get(k, rest), float)[None], len(tt), 0)
        y = acc(ch[i, k]['output']); a, b = y[j], y[j + 1]
        if k == 'rotation': b = np.where((a * b).sum(1)[:, None] < 0, -b, b)
        return a * (1 - u) + b * u
    todo = [i for i in range(len(N)) if i not in par]
    while todo:
        i = todo.pop(0); todo += N[i].get('children', []); m = np.tile(np.eye(4), (len(tt), 1, 1))
        if 'matrix' in N[i]: m[:] = np.array(N[i]['matrix'], float).reshape(4, 4).T
        else: m[:, :3, :3] = quat(val(i, 'rotation', [0, 0, 0, 1])) * val(i, 'scale', [1, 1, 1])[:, None, :]; m[:, :3, 3] = val(i, 'translation', [0, 0, 0])
        M[:, i] = M[:, par[i]] @ m if i in par else m
    return tt, M
def mesh(d, acc, m):
    P, F, J, W, o = [], [], [], [], 0
    for p in d['meshes'][m]['primitives']:
        a = p['attributes']; v = acc(a['POSITION']); w = acc(a['WEIGHTS_0']) if 'WEIGHTS_0' in a else None; P.append(v); F.append(acc(p['indices']).reshape(-1, 3).astype(int) + o); o += len(v)
        if w is not None: k = d['accessors'][a['WEIGHTS_0']]['componentType']; w = w / w.sum(1, keepdims=True); J.append(acc(a['JOINTS_0']).astype(int)); W.append(w)
    return np.concatenate(P), np.concatenate(F), *(map(np.concatenate, (J, W)) if J else (None, None))
def held(path):
    d, acc = load(path); par = {c: i for i, n in enumerate(d['nodes']) for c in n.get('children', [])}; P, F, o = [], [], 0
    def g(i):
        n = d['nodes'][i]; m = np.eye(4)
        if 'matrix' in n: m = np.array(n['matrix'], float).reshape(4, 4).T
        else: m[:3, :3] = quat(np.array(n.get('rotation', [0, 0, 0, 1]), float)[None])[0] * np.array(n.get('scale', [1, 1, 1]), float); m[:3, 3] = n.get('translation', [0, 0, 0])
        return g(par[i]) @ m if i in par else m
    for i, n in enumerate(d['nodes']):
        if 'mesh' in n and not any(k in (n.get('name', '') + d['meshes'][n['mesh']]['name']).upper() for k in ('LOD1', 'LOD2', 'LOD3', 'SHADOW')): v, f, _, _ = mesh(d, acc, n['mesh']); m = g(i); P.append(v @ m[:3, :3].T + m[:3, 3]); F.append(f + o); o += len(v)
    return np.concatenate(P), np.concatenate(F)
def same(old, new, clips):
    """Names of what differs apart from the changed clips."""
    (d0, a0), (d1, a1) = old, new; bad = [k for k in d0 if k not in ('accessors', 'bufferViews', 'buffers', 'animations') and d0[k] != d1.get(k)]; n = len(d0['accessors']); mine = {s['output'] for a in d0['animations'] if a['name'] in clips for s in a['samplers']}; per = defaultdict(list)
    for i in range(n):
        if i not in mine and not np.array_equal(a0(i), a1(i)): bad.append(f'accessor {i}')
    b0, b1 = (Path(x).read_bytes() for x in (a.old, a.new)); o = lambda b: 28 + int.from_bytes(b[12:16], 'little')
    for im in d0.get('images', []):
        v = d0['bufferViews'][im['bufferView']]; s = v.get('byteOffset', 0)
        if b0[o(b0) + s:o(b0) + s + v['byteLength']] != b1[o(b1) + s:o(b1) + s + v['byteLength']]: bad.append('image')
    for x, y in zip(d0['animations'], d1['animations']):
        ch = 0
        for c, e in zip(x['channels'], y['channels']):
            k = a0(x['samplers'][c['sampler']]['output']), a1(y['samplers'][e['sampler']]['output'])
            if c != e or not np.array_equal(*k): ch += 1; per[x['name']].append(d0['nodes'][c['target']['node']]['name'])
        if ch and x['name'] not in clips: bad.append('clip ' + x['name'])
    return bad, per
ap = argparse.ArgumentParser(); ap.add_argument('old'); ap.add_argument('new'); ap.add_argument('--clip', action='append'); ap.add_argument('--attach', action='append', default=[]); ap.add_argument('--strip'); ap.add_argument('--only-strip', action='store_true'); a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])
from gait_calm import GAIT, Rig
old, new = load(a.old), load(a.new); d = old[0]; rig = Rig(d); bad, per = same(old, new, {c['name'] for c in d['animations'] if GAIT(c['name'])}); clips = a.clip or [k for k in per if GAIT(k)]
print('FILE   ', 'nothing else changed' if not bad else f'ALSO CHANGED: {bad[:8]}', '|', '; '.join(f'{k}: {len(set(v))} joints' for k, v in per.items()))
node = next(n for n in d['nodes'] if 'mesh' in n and 'skin' in n and not any(k in (n.get('name', '') + d['meshes'][n['mesh']]['name']).upper() for k in ('LOD', 'SHADOW'))); sk = d['skins'][node['skin']]; IB = old[1](sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1); V, F, Jv, Wv = mesh(d, old[1], node['mesh'])
side = lambda i: next((x for x in rig.up(i) if x in rig.arms and rig.par.get(x) not in rig.arms), None); arm0 = side(next(iter(rig.arms))) if rig.arms else None
def part(i):
    if i in rig.leg[0]: return 'leg L'
    if i in rig.leg[1]: return 'leg R'
    if i in rig.arms: return 'arm A' if side(i) == arm0 else 'arm B'
    if i in rig.cloth: return 'cloth'
    if i in rig.heads: return 'head' if i == rig.head else 'hair'
    return 'trunk'
nj = [part(j) for j in sk['joints']]; names = sorted(set(nj)); G = np.zeros((len(V), len(names)))
for k in range(4): np.add.at(G, (np.arange(len(V)), np.array([names.index(x) for x in nj])[Jv[:, k]]), Wv[:, k])
tri = np.array(names)[(G[F[:, 0]] + G[F[:, 1]] + G[F[:, 2]]).argmax(1)]; _, weld = np.unique(V.round(5), axis=0, return_inverse=True); weld = weld.reshape(-1); WF = [set(x) for x in weld[F].tolist()]
foot = [np.isin(np.array(sk['joints'])[Jv[np.arange(len(V)), Wv.argmax(1)]], rig.below(f)) for f in rig.foot]; props = [(held(x.rsplit(':', 1)[0]), next(i for i, n in enumerate(d['nodes']) if n.get('name') == x.rsplit(':', 1)[1])) for x in a.attach]
grip = {side(i) for _, n in props for i in rig.up(n) if i in rig.arms} - {None}; print('parts ', {str(n): int((tri == n).sum()) for n in np.unique(tri)}, 'held', [len(p[0][1]) for p in props])
def skin(M): return np.einsum('vk,vkab,vb->va', Wv, (M[sk['joints']] @ IB)[Jv][:, :, :3], np.c_[V, np.ones(len(V))])
def cut(X, i, Y, j):
    """How deep the smaller of two crossing triangles reaches through the other."""
    r = []
    for P, q in ((X[i], Y[j]), (Y[j], X[i])): n = np.cross(q[1] - q[0], q[2] - q[0]); s = (P - q[0]) @ (n / max(np.linalg.norm(n), 1e-12)); r.append(max(min(s.max(), -s.min()), 0))
    return min(r)
def look(M):
    X = skin(M); tr = BVHTree.FromPolygons(X.tolist(), F.tolist(), all_triangles=True); C = defaultdict(list); gap = {}
    for i, j in tr.overlap(tr):
        if i < j and tri[i] != tri[j] and WF[i].isdisjoint(WF[j]): C[' x '.join(sorted((tri[i], tri[j])))].append((cut(X[F], i, X[F], j), i, j))
    for (v, f), n in props:
        Y = v @ M[n][:3, :3].T + M[n][:3, 3]; w = BVHTree.FromPolygons(Y.tolist(), f.tolist(), all_triangles=True)
        for i, j in tr.overlap(w):
            if tri[i] not in ('arm A' if arm0 in grip else 'arm B',): C[f'{tri[i]} x held'].append((cut(X[F], i, Y[f], j), i, j))
        for q in np.unique(tri):
            pts = X[np.unique(F[tri == q])]; pts = pts[::max(1, len(pts) // 700)]; gap[q] = min(w.find_nearest(z)[3] for z in pts.tolist())
    return X, C, gap
for c in clips:
    if a.only_strip: break
    k = next(i for i, x in enumerate(d['animations']) if x['name'] == c); t, M0 = poses(d, old[1], d['animations'][k]); _, M1 = poses(new[0], new[1], new[0]['animations'][k]); O = [look(m) for m in M0]; N = [look(m) for m in M1]; X0, X1 = (np.array([x[0] for x in z]) for z in (O, N)); print(f'== {c}: {len(t)} poses')
    jn = [i for i in sk['joints']]; J2 = [np.linalg.norm(np.diff(np.concatenate([M[::2], M[2:3]])[:, jn][:, :, :3, 3], 2, axis=0), axis=2) * 1000 for M in (M0, M1)]; w = [z.max(0) for z in J2]; q = int((w[1] - w[0]).argmax()); print(f'SMOOTH  hardest change of pace of any joint from key to key {w[0].max():.1f} -> {w[1].max():.1f} mm; grew most in {d["nodes"][jn[q]].get("name")} {w[0][q]:.1f} -> {w[1][q]:.1f} mm; loop open by {np.abs(M1[0] - M1[-1]).max() * 1000:.3f} mm')
    for s, m in zip('LR', foot):
        lo0, lo1 = X0[:, m, 1].min(1), X1[:, m, 1].min(1); fl = lo0.min(); z = X0[:-1, m].mean(1)[:, 2]; v = (np.roll(z, -1) - np.roll(z, 1)) / 2; on = (lo0[:-1] < fl + .015) & (v < .5 * np.median(v[(lo0[:-1] < fl + .015) & (v < 0)])); sl = []
        for X in (X0, X1):
            z = X[:-1, m].mean(1)[:, [0, 2]]; n = len(z); st = next((i for i in range(n) if on[i] and not on[i - 1]), 0); r = [(st + i) % n for i in range(n) if on[(st + i) % n]]; run = []
            for i in r:                                                       # longest unbroken contact
                if run and (i - run[-1][-1]) % n == 1: run[-1].append(i)
                else: run.append([i])
            q = z[max(run, key=len)]; x = np.arange(len(q)); sl.append(max(np.abs(np.polyval(np.polyfit(x, q[:, e], 1), x) - q[:, e]).max() for e in (0, 1)) * 1000 if len(q) > 3 else 0)
        low = X0[:, m, 1] < fl + .02; mv = np.linalg.norm(X1[:, m] - X0[:, m], axis=2) * 1000; print(f'FEET {s}  shoe moved at most {mv.max():.2f} mm, its points on the floor {mv[low].max():.2f} mm | lowest point {lo0.min() * 1000:.1f} -> {lo1.min() * 1000:.1f} mm, change at most {np.abs(lo1 - lo0).max() * 1000:.2f} mm | slip {sl[0]:.1f} -> {sl[1]:.1f} mm over {on.sum()} poses')
    for q in sorted({k for z in (O, N) for x in z for k in x[1]}):
        r = []
        for z in (O, N): h = [x[1].get(q, []) for x in z]; b = max(range(len(h)), key=lambda i: max([y[0] for y in h[i]], default=0)); w = max(h[b], default=(0, 0, 0)); r.append(f'{sum(map(bool, h)):3d} poses, {max(map(len, h)):3d} pairs, deepest {w[0] * 1000:5.1f} mm at {t[b]:.3f} s')
        print(f'CUT     {q:16} {r[0]}  ->  {r[1]}')
    if props:
        for q in sorted(O[0][2]): print(f'GAP     held to {q:6} {min(x[2][q] for x in O) * 1000:6.1f} -> {min(x[2][q] for x in N) * 1000:6.1f} mm')
        for (v, f), n in props:
            y0, y1 = (np.einsum('nij,vj->nvi', M[:, n, :3, :3], v) + M[:, n, None, :3, 3] for M in (M0, M1)); print(f'HELD    lowest point {y0[..., 1].min() * 1000:.0f} -> {y1[..., 1].min() * 1000:.0f} mm; moved at most {np.linalg.norm(y1 - y0, axis=2).max() * 1000:.0f} mm; top sways {np.ptp(y0[:, y0[0, :, 1].argmax(), 0]) * 1000:.0f} -> {np.ptp(y1[:, y0[0, :, 1].argmax(), 0]) * 1000:.0f} mm sideways')
if a.strip:
    import bpy, json, subprocess
    from mathutils import Matrix, Vector
    bpy.ops.wm.read_factory_settings(use_empty=True); out = Path(a.strip).resolve(); out.parent.mkdir(parents=True, exist_ok=True); Wt, Ht, tall = 270, 380, 2.05 * poses(d, old[1], d['animations'][0])[1][0, rig.head, 1, 3] / 1.6; to = lambda x: np.stack([x[..., 0], -x[..., 2], x[..., 1]], -1)
    bpy.ops.import_scene.gltf(filepath=a.old); mats = {m.name: m for m in bpy.data.materials}
    for m in mats.values(): m.use_fake_user = True
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    def thing(name, n, f, uv, mi, ms):
        me = bpy.data.meshes.new(name); me.from_pydata([(0, 0, 0)] * n, [], f.tolist()); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
        for m in ms: me.materials.append(m)
        if uv is not None: me.uv_layers.new().data.foreach_set('uv', (uv[f.reshape(-1)] * [1, -1] + [0, 1]).ravel())
        me.polygons.foreach_set('material_index', mi); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); return o
    pr = d['meshes'][node['mesh']]['primitives']; man = thing('man', len(V), F, np.concatenate([old[1](p['attributes']['TEXCOORD_0']) for p in pr]), np.concatenate([np.full(d['accessors'][p['indices']]['count'] // 3, i) for i, p in enumerate(pr)]), [mats[d['materials'][p['material']]['name']] for p in pr]); steel = bpy.data.materials.new('held'); steel.diffuse_color = (.45, .43, .4, 1); hs = [thing('held', len(v), f, None, np.zeros(len(f), int), [steel]) for (v, f), _ in props]
    sc = bpy.context.scene; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'TEXTURE'; sh.show_cavity = True; sc.view_settings.view_transform = 'Standard'; sh.background_type = 'VIEWPORT'; sh.background_color = (.32, .35, .4); sc.render.resolution_x, sc.render.resolution_y = Wt, Ht; cam = bpy.data.objects.new('C', bpy.data.cameras.new('C')); sc.collection.objects.link(cam); sc.camera = cam; cam.data.type = 'ORTHO'; cam.data.ortho_scale = tall; cam.data.sensor_fit = 'VERTICAL'
    bpy.ops.mesh.primitive_plane_add(size=8); fl = bpy.context.active_object; fm = bpy.data.materials.new('floor'); fm.diffuse_color = (.2, .24, .3, 1); fl.data.materials.append(fm); rows = []
    for c in clips:
        k = next(i for i, x in enumerate(d['animations']) if x['name'] == c); MM = [poses(d, old[1], d['animations'][k]), poses(new[0], new[1], new[0]['animations'][k])]; mid = np.array([MM[0][1][:, rig.base, e, 3].mean() for e in (0, 2)])
        for view in ('front', 'side'):
            for lab, (t, M) in zip(('old', 'new'), MM):
                D = Vector((0, -1, 0) if view == 'front' else (1, 0, 0)); cam.location = Vector((mid[0], -mid[1], tall * .47)) + D * 9; cam.rotation_euler = (-D).to_track_quat('-Z', 'Y').to_euler(); tiles = []; h = M[:, rig.head, :3, 3]; u = (h[:, 0] - mid[0]) if view == 'front' else mid[1] - h[:, 2]; path_ = np.stack([Wt / 2 + u / tall * Ht, Ht / 2 - (h[:, 1] - tall * .47) / tall * Ht], 1).tolist()
                for q in range(8):
                    i = round(q * (len(t) - 1) / 8); man.data.vertices.foreach_set('co', to(skin(M[i])).ravel()); man.data.update()
                    for o, ((v, f), n) in zip(hs, props): o.data.vertices.foreach_set('co', to(v @ M[i, n, :3, :3].T + M[i, n, :3, 3]).ravel()); o.data.update()
                    sc.render.filepath = str(out) + f'.{len(rows)}_{q}.png'; bpy.ops.render.render(write_still=True); tiles.append((sc.render.filepath, float(t[i])))
                rows.append(dict(name=f'{c}\n{view}\n{lab}', tiles=tiles, path=path_, plumb=view == 'front'))
    Path(str(out) + '.json').write_text(json.dumps(rows)); subprocess.run(['python3', '-c', """
import json, os, sys
from PIL import Image, ImageDraw
out = sys.argv[1]; rows = json.load(open(out + '.json')); w, h = Image.open(rows[0]['tiles'][0][0]).size; S = Image.new('RGB', (90 + 8 * w, len(rows) * h), (25, 27, 31)); D = ImageDraw.Draw(S)
for y, r in enumerate(rows):
    D.text((8, y * h + 10), r['name'], fill=(255, 210, 120) if r['name'].endswith('new') else (230, 230, 230), font_size=22)
    for x, (f, t) in enumerate(r['tiles']):
        T = Image.open(f).convert('RGB'); E = ImageDraw.Draw(T)
        if r['plumb']: E.line([(w / 2, 0), (w / 2, h)], fill=(220, 60, 50))
        E.line([tuple(p) for p in r['path']], fill=(255, 235, 60), width=2); E.text((5, 4), f'{t:.2f} s', fill=(255, 255, 255), font_size=14); S.paste(T, (90 + x * w, y * h)); os.remove(f)
    if y % 2 == 0: D.line([(0, y * h), (S.width, y * h)], fill=(255, 255, 255), width=2)
S.save(out); os.remove(out + '.json'); print('STRIP  ', out, S.size)
""", str(out)], check=True)
