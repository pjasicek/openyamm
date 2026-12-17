"""Eye splice (GLB level; after the Blooddrinker's splice_bd.py): the base mm9_eye's nodes, skin, sockets and clips stay
byte for byte; adds the tentacle joints (Tent<k>_<b> under Box01, rest TRS and inverse binds from the Blender export).
LOD0 is one primitive; the base's lower LODs and shadow meshes are dropped (LODs are rebuilt). Tentacle keys come
after, from tentacle_keys.py.
Two files, because tier A has no eyestalks (TIERS.md) and the LOD and shadow tools take opaque geometry only:
  mode=a   rob_eye_a.glb: the stalk faces (mostly on the stalk joints) removed, A's paint, variant eye_a;
  mode=bc  rob_eye.glb: everything, C's paint, variants eye_b (C's paint, region mask and orange ramps from
           <b json>: {"mask": png, "ramps": [...]}) and eye_c.
Usage: splice_eye.py <base glb> <skinned glb> <out glb> mode=a a=<maps prefix>
       splice_eye.py <base glb> <skinned glb> <out glb> mode=bc c=<maps prefix> b=<b json>
Maps: <prefix>_basecolor.png (graded, gutter-filled), _metal_rough.png, _normal.png."""
import sys
import json
import numpy as np
from PIL import Image, ImageFilter
sys.path.insert(0, __file__.rsplit('/', 1)[0])
sys.path.insert(0, __file__.rsplit('/', 3)[0] + '/claude_shared')
from glb import Glb, png

base_path, body_path, out_path = sys.argv[1:4]
opt = dict(a.split('=', 1) for a in sys.argv[4:])
MODE = opt.get('mode', 'bc')
MIRROR = float(opt.get('mirror', 0.35))   # tier A caps: hole_cap.paint's mirror reach at the rim; inside, a copy
STALKS = {f'Box{i:02d}' for i in range(3, 15)} | {'Box19', 'Box47', 'Box56', 'Box57'}
G = Glb(base_path)
E = Glb(body_path)
gd, ed = G.doc, E.doc
gnames = [n.get('name') for n in gd['nodes']]
enames = [n.get('name') for n in ed['nodes']]
gskin, eskin = gd['skins'][0], ed['skins'][0]
gj = [gnames[i] for i in gskin['joints']]
ej = [enames[i] for i in eskin['joints']]
g_ibm = G.accessor(gskin['inverseBindMatrices'])
e_ibm = E.accessor(eskin['inverseBindMatrices'])
worst = max(float(np.abs(g_ibm[gj.index(n)] - e_ibm[k]).max()) for k, n in enumerate(ej) if n in gj)
assert worst < 2e-4, f'bind matrices differ by {worst}'
new_joints = [n for n in ej if n not in gj]
assert all(n.startswith('Tent') for n in new_joints) and len(new_joints) == 40, new_joints
assert STALKS <= set(gj), STALKS - set(gj)


def add_accessor(array, ctype, atype):
    gd['bufferViews'].append({'buffer': 0, 'byteLength': 0})
    gd['accessors'].append({'bufferView': len(gd['bufferViews']) - 1, 'componentType': ctype, 'type': atype,
                            'count': 0})
    i = len(gd['accessors']) - 1
    G.set_accessor(i, array)
    return i


ibm_rows = []
for name in ej:
    if name not in new_joints:
        continue
    ei = enames.index(name)
    node = {k: v for k, v in ed['nodes'][ei].items() if k in ('name', 'translation', 'rotation', 'scale')}
    parent = next(enames[i] for i, n in enumerate(ed['nodes']) if ei in n.get('children', []))
    gd['nodes'].append(node)
    gi = len(gd['nodes']) - 1
    gd['nodes'][gnames.index(parent)].setdefault('children', []).append(gi)
    gnames.append(name)
    gskin['joints'].append(gi)
    gj.append(name)
    ibm_rows.append(e_ibm[ej.index(name)])
G.set_accessor(gskin['inverseBindMatrices'], np.concatenate([g_ibm, np.array(ibm_rows)], 0))
remap = np.array([gj.index(n) for n in ej])

gnode = next(n for n in gd['nodes'] if 'mesh' in n and 'skin' in n)
mesh = gd['meshes'][gnode['mesh']]
template = mesh['primitives'][0]
en = next(n for n in ed['nodes'] if 'mesh' in n and 'skin' in n)
ep = ed['meshes'][en['mesh']]['primitives'][0]
attrs = {sem: E.accessor(ep['attributes'][sem]) for sem in ('POSITION', 'NORMAL', 'TEXCOORD_0', 'WEIGHTS_0',
                                                               'JOINTS_0')}
attrs['JOINTS_0'] = remap[attrs['JOINTS_0']]
tri = E.accessor(ep['indices']).reshape(-1, 3)
# the tentacles come flat-shaded (one vertex per face corner): weld copies with the same position and UV and average
# their normals, so the tubes shade round and the LOD collapse can reduce them
key = np.concatenate([np.round(attrs['POSITION'] / 1e-5), np.round(attrs['TEXCOORD_0'] / 1e-5)], 1)
_, first, inv = np.unique(key, axis=0, return_index=True, return_inverse=True)
inv = inv.ravel()
acc_n = np.zeros((len(first), 3))
np.add.at(acc_n, inv, attrs['NORMAL'])
n_before = len(attrs['POSITION'])
attrs = {k: v[first] for k, v in attrs.items()}
attrs['NORMAL'] = (acc_n / np.maximum(np.linalg.norm(acc_n, axis=1, keepdims=True), 1e-9)).astype(np.float32)
tri = inv[tri]
print('WELD', n_before, '->', len(first))


def tentacle_roots(attrs, tri, sink=float(opt.get('root_sink', 0.03)), most=float(opt.get('root_most', 0.2)),
                   mouth=float(opt.get('root_mouth', 0.115))):
    """Audit 2026-12-12 (eye REVIEW row 2, lane F4): the tentacles' open root rings sat on one plane under a sloped
    underside, so their flat-cut tops stood out of the head as prisms. Each root-ring vertex moves up the tentacle's
    axis until it is `sink` inside the head (ray against the head's underside); the tubes then enter the skin along a
    curve. Their normals are also averaged across UV seams (the weld keeps seam copies apart), so the tubes shade
    round instead of as flat-sided boards."""
    P = attrs['POSITION'].astype(float)
    pid = np.unique(np.round(P / 1e-5).astype(np.int64), axis=0, return_inverse=True)[1].ravel()
    tent_j = np.array([i for i, n in enumerate(gj) if n.startswith('Tent')])
    box01 = gj.index('Box01')
    wt = (attrs['WEIGHTS_0'] * np.isin(attrs['JOINTS_0'], tent_j)).sum(1)
    wb = (attrs['WEIGHTS_0'] * (attrs['JOINTS_0'] == box01)).sum(1)
    # components over welded positions
    n = pid.max() + 1
    parent = np.arange(n)

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b, c in pid[tri]:
        for u, v in ((a, b), (b, c)):
            ru, rv = find(u), find(v)
            if ru != rv:
                parent[ru] = rv
    comp = np.array([find(x) for x in range(n)])[pid]
    tent_c = [c for c in np.unique(comp) if wt[comp == c].mean() > 0.5]
    is_tent = np.isin(comp, tent_c)
    head_t = tri[~is_tent[tri].any(1)]
    A, B, Cc = P[head_t[:, 0]], P[head_t[:, 1]], P[head_t[:, 2]]
    e1, e2 = B - A, Cc - A
    fn = np.cross(e1, e2)
    rep = []
    for c in tent_c:
        vs = np.flatnonzero(comp == c)
        r0 = vs[(wb[vs] > 0.99)]
        r1 = vs[(wb[vs] > 0.01) & (wb[vs] < 0.5)]
        up = P[r0].mean(0) - P[r1].mean(0)
        up /= np.linalg.norm(up)
        top = P[r0].mean(0)
        # A sleeve pointing straight up the side of the brain can just graze its outer fold. Tuck both
        # flanks slightly inwards, shortening the exposed, stretched part of the tube.
        if abs(top[0]) > 0.15:
            along = (top - P[vs]) @ up
            P[vs, 0] -= np.sign(top[0]) * .026 * np.clip(1 - along / .24, 0, 1)
        if top[2] > 0.08 and abs(top[0]) < 0.15:
            # the two front tentacles hang under the mouth: their roots move back (fading out down the tube) so
            # they stay clear of the jaw and the teeth (REVIEW row 2)
            along = (top - P[vs]) @ up
            P[vs, 2] -= mouth * np.clip(1 - along / 0.3, 0, 1)
            # Jaw opening in AttackMelee and Hit lifts the underside by up to 17 mm over these roots.
            P[r0, 1] += .025
        moved = []
        for v in r0:
            o = P[v]
            h = np.cross(up, e2)
            det = (e1 * h).sum(1)
            ok = np.abs(det) > 1e-12
            f = np.where(ok, 1 / np.where(ok, det, 1), 0)
            s = o - A
            uu = f * (s * h).sum(1)
            q = np.cross(s, e1)
            vv = f * (q @ up)
            tt = f * (e2 * q).sum(1)
            hit = np.flatnonzero(ok & (uu >= 0) & (vv >= 0) & (uu + vv <= 1))
            sg = np.sign(fn[hit] @ up)
            below, above = hit[tt[hit] <= 0], hit[tt[hit] > 0]
            # inside the head already when the nearest surface below is one the axis enters (normal down the axis)
            if len(below) and (fn[below[np.argmax(tt[below])]] @ up) < 0:
                continue
            ent = above[(fn[above] @ up) < 0]
            if not len(ent):
                continue
            t_in = tt[ent].min()
            ex = above[((fn[above] @ up) > 0) & (tt[above] > t_in)]
            t_out = tt[ex].min() if len(ex) else t_in + 2 * sink
            # sink into the shell, never past half its thickness (the jaw is thin over the mouth's hollow)
            target = min(t_in + sink, 0.5 * (t_in + t_out), most)
            P[v] = o + up * target
            moved.append(target)
        # Rims already a millimetre or two inside at rest still need room for the flex of the head.
        P[r0, 1] += .009
        rep.append((np.round(P[r1].mean(0), 2).tolist(), len(r0), len(moved), [round(float(m), 3) for m in moved]))
    # round shading: the tentacles' normals averaged over every copy at a position
    tv = np.flatnonzero(is_tent)
    acc = np.zeros((n, 3))
    np.add.at(acc, pid[tv], attrs['NORMAL'][tv].astype(float))
    nn = acc[pid[tv]]
    attrs['NORMAL'][tv] = (nn / np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)).astype(np.float32)
    attrs['POSITION'] = P.astype(np.float32)
    print('ROOTS tentacles', len(tent_c), '(ring verts, moved, max move m)', rep)


def stalk_ends(attrs, tri):
    """Seat the five open stalk rings inside their eyeballs. Match each tip to its own eyeball joint
    so the socket stays shut when the eyeball turns. The root on Box07 also ends outside the brain."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components

    pos = attrs['POSITION']
    _, pid = np.unique(np.round(pos / 1e-5), axis=0, return_inverse=True)
    pid = pid.ravel()
    edges = pid[np.vstack([tri[:, [0, 1]], tri[:, [1, 2]], tri[:, [2, 0]]])]
    unique, counts = np.unique(np.sort(edges, axis=1), axis=0, return_counts=True)
    rims = unique[counts == 1]

    def groups(e):
        graph = coo_matrix((np.ones(len(e)), e.T), shape=(pid.max() + 1,) * 2)
        return connected_components(graph, directed=False)[1][pid]

    shell, ring = groups(edges), groups(rims)
    tip_joints = {gj.index(f'Box{j:02}') for j in (6, 10, 14, 47, 57)}
    centres = {}
    weights, joints = attrs['WEIGHTS_0'], attrs['JOINTS_0']
    for k in np.unique(shell):
        take = shell == k
        bones = np.unique(joints[take][weights[take] > 0])
        if len(bones) == 1 and bones[0] in tip_joints:
            centres[bones[0]] = pos[take].mean(axis=0)
    assert centres.keys() == tip_joints
    seated = set()
    for k in np.unique(ring[np.isin(pid, rims)]):
        take = ring == k
        bones = set(joints[take][weights[take] > 0])
        middle = pos[take].mean(axis=0)
        if bones == {gj.index('Box07')}:
            pos[take] += .12 * (np.array([0, 1.195, -.033]) - middle)
            joint = gj.index('Box01')
        elif bones & tip_joints:
            joint, = bones & tip_joints
            pos[take] += .49 * (centres[joint] - middle)
            seated.add(joint)
        else:
            continue
        weights[take] = [1, 0, 0, 0]
        joints[take] = [joint, 0, 0, 0]
    assert seated == tip_joints


def restore_rim(image):
    """Clone a neighbouring fold over the strip previously hidden by the right tentacle (REVIEW 3).
    The A and C paints use the same locked 2K atlas. Follow the diagonal of the strip, feather the
    boundary into the hood, and keep a little of the original shading under the skin grain."""
    pixels = np.array(image)
    assert pixels.shape == (2048, 2048, 3)
    y, x = np.mgrid[200:365, 778:940]
    u = x - 865 - .38 * (y - 278)
    v = y - 281
    blend = np.minimum.reduce([(64 - abs(u)) / 18, (v + 57) / 15, (84 - v) / 16, (939 - x) / 10])
    blend = blend.clip(0, 1)[:, :, None]
    sx = np.rint(724 + .82 * u - .26 * v).astype(int)
    sy = np.rint(342 + .20 * u + .8 * v).astype(int)
    shading = np.asarray(image.filter(ImageFilter.GaussianBlur(10)))[y, x]
    patch = .80 * pixels[sy, sx] + .20 * shading
    pixels[y, x] = np.rint((1 - blend) * pixels[y, x] + blend * patch)
    return Image.fromarray(pixels)


tentacle_roots(attrs, tri)
if MODE == 'bc':
    stalk_ends(attrs, tri)
stalk_j = np.array([gj.index(n) for n in sorted(STALKS)])
vstalk = (attrs['WEIGHTS_0'] * np.isin(attrs['JOINTS_0'], stalk_j)).sum(1)
fstalk = vstalk[tri].mean(1) > 0.5
prims = []
# one primitive: tier A's file drops the stalk faces (A has none), the B/C file keeps them
sel = ~fstalk if MODE == 'a' else np.ones(len(tri), bool)
if MODE == 'a':
    # The stalk faces leave open sockets on the head. Find each rim on the retained side of the cut.
    pid = np.unique(np.round(attrs['POSITION'] / 1e-5).astype(np.int64), axis=0, return_inverse=True)[1].ravel()

    def edges(ts):
        return np.concatenate([ts[:, [0, 1]], ts[:, [1, 2]], ts[:, [2, 0]]])
    ke = edges(tri[sel])
    und = np.sort(pid[ke], 1)
    keys, cnt = np.unique(und, axis=0, return_counts=True)
    count = dict(zip(map(tuple, keys), cnt))
    gone = set(map(tuple, np.sort(pid[edges(tri[~sel])], 1)))
    nxt = {}
    for i in range(len(ke)):
        k = tuple(und[i])
        if count[k] == 1 and k in gone:
            nxt[pid[ke[i, 0]]] = (ke[i, 0], ke[i, 1])
    loops, seen = [], set()
    for start in list(nxt):
        if start in seen:
            continue
        loop, cur = [], start
        while cur in nxt and cur not in seen:
            seen.add(cur)
            loop.append(nxt[cur])
            cur = pid[nxt[cur][1]]
        if len(loop) >= 3 and cur == start:
            loops.append(loop)
    # Each opening is closed by claude_shared/hole_cap.py (audit 2026-12-12, eye REVIEW row 1, lane F4: the earlier
    # flat fan with one UV read as a plain star-edged panel): interior rings on a sphere fitted to the dome round the
    # opening, the cap's own UV chart in free atlas space, painted by mirroring the brain paint round it.
    import hole_cap  # noqa: E402
    from gutter_fill import coverage  # noqa: E402
    maps_a = {k: np.array(Image.open(f"{opt['a']}_{k}.png").convert('RGB')) for k in ('basecolor', 'metal_rough',
                                                                                       'normal')}
    Hb, Wb = maps_a['basecolor'].shape[:2]
    new = {k: [] for k in attrs}
    caps = []
    n0 = len(attrs['POSITION'])
    kept_t = tri[sel]
    cov = coverage(attrs['TEXCOORD_0'][kept_t], Hb, Wb)
    cap_reports = []
    for loop in loops:
        rim = np.array([a for a, _ in loop])
        centre = attrs['POSITION'][rim].mean(0)
        r_open = np.linalg.norm(attrs['POSITION'][rim] - centre, axis=1).max()
        nrm = attrs['NORMAL'][rim].mean(0)
        nrm = nrm / max(np.linalg.norm(nrm), 1e-9)
        # the dome round the opening: kept vertices within 4 edge rings of the rim (welded by position)
        front, seen_p = set(int(pid[v]) for v in rim), set(int(pid[v]) for v in rim)
        for _ in range(4):
            hit = np.isin(pid[kept_t], list(front)).any(1)
            nb = set(pid[kept_t[hit]].ravel().tolist()) - seen_p
            seen_p |= nb
            front = nb
        ring = np.flatnonzero(np.isin(pid, list(seen_p)))
        C, R, rms = hole_cap.fit_sphere(attrs['POSITION'][ring].astype(float))
        cap = hole_cap.build_cap(attrs['POSITION'], attrs['NORMAL'], rim, C, R, rings=3)
        dens = hole_cap.surface_density(attrs['POSITION'], attrs['TEXCOORD_0'], kept_t, cap, C)
        chart = hole_cap.place_chart(cov, cap, dens, margin=8)
        rep = hole_cap.paint(maps_a, chart, cap, attrs['POSITION'], attrs['TEXCOORD_0'], kept_t, C, R,
                             base='basecolor', normal='normal', margin=8, mirror=MIRROR, interior='copy')
        k0 = n0 + len(new['POSITION'])
        for i in range(len(cap['pos'])):
            src = cap['src'][i]
            new['POSITION'].append(cap['pos'][i])
            new['NORMAL'].append(cap['nrm'][i])
            new['TEXCOORD_0'].append(chart['uv'][i])
            new['JOINTS_0'].append(attrs['JOINTS_0'][src])
            new['WEIGHTS_0'].append(attrs['WEIGHTS_0'][src])
        caps += (cap['tris'] + k0).tolist()
        cov |= coverage(chart['uv'][cap['tris']], Hb, Wb)
        cap_reports.append({'rim': len(rim), 'opening r': round(float(r_open), 4), 'sphere R': round(R, 4), 'fit rms': round(rms, 4),
                            'density / surface': round(chart['scale'], 3), 'chart px': chart['centre'], **rep})
    for k in attrs:
        if new[k]:
            attrs[k] = np.concatenate([attrs[k], np.array(new[k], attrs[k].dtype)])
    if caps:
        tri = np.concatenate([tri, np.array(caps, tri.dtype)])
        sel = np.concatenate([sel, np.ones(len(caps), bool)])
    print('CAPS', len(loops), 'openings', len(caps), 'faces', 'rims', [len(lp) for lp in loops])
    for r in cap_reports:
        print('CAP', json.dumps(r))
for name in ('Body',):
    t = tri[sel]
    used = np.unique(t)
    look = np.full(len(attrs['POSITION']), -1)
    look[used] = np.arange(len(used))
    p = {'attributes': {}}
    for sem, data in attrs.items():
        acc = dict(gd['accessors'][template['attributes'][sem]])
        acc.pop('sparse', None)
        gd['accessors'].append(acc)
        p['attributes'][sem] = len(gd['accessors']) - 1
        G.set_accessor(p['attributes'][sem], data[used])
    idx = look[t].reshape(-1).astype(np.uint32)
    acc = dict(gd['accessors'][template['indices']])
    acc['componentType'] = 5123 if idx.max() < 65535 else 5125
    gd['accessors'].append(acc)
    p['indices'] = len(gd['accessors']) - 1
    G.set_accessor(p['indices'], idx)
    prims.append(p)
    print('PRIM', name, 'tris', len(t), 'verts', len(used))

# materials: file A: 0 A; file B/C: 0 B, 1 C
gd['materials'], gd['textures'], gd['images'] = [], [], []
tex = {}
for tier in (('a',) if MODE == 'a' else ('c',)):
    t0 = len(gd['textures'])
    for kind in ('basecolor', 'metal_rough', 'normal'):
        gd['images'].append({'name': f'Rob_Eye_{tier.upper()}_{kind}', 'mimeType': 'image/png'})
        painted = maps_a.get(kind) if MODE == 'a' else None   # tier A: the caps' charts painted in
        image = Image.fromarray(painted) if painted is not None else Image.open(f"{opt[tier]}_{kind}.png").convert('RGB')
        G.set_image(len(gd['images']) - 1, png(restore_rim(image) if kind == 'basecolor' else image))
        gd['textures'].append({'source': len(gd['images']) - 1, 'sampler': 0})
    tex[tier] = t0


def material(name, t0, extras=None):
    m = {'name': name, 'pbrMetallicRoughness': {'baseColorTexture': {'index': t0},
                                                'metallicRoughnessTexture': {'index': t0 + 1}, 'metallicFactor': 0},
         'normalTexture': {'index': t0 + 2}, 'extras': {'openyamm_specular': 0}}
    m['extras'].update(extras or {})
    return m


if MODE == 'a':
    gd['materials'] = [material('Rob_Eye_A', tex['a'])]
    VARIANTS = ['eye_a']
else:
    bj = json.load(open(opt['b']))
    gd['images'].append({'name': 'Rob_Eye_region_mask', 'mimeType': 'image/png'})
    G.set_image(len(gd['images']) - 1, open(bj['mask'], 'rb').read())
    gd['textures'].append({'source': len(gd['images']) - 1, 'sampler': 0})
    bx = {'openyamm_region_mask': {'index': len(gd['textures']) - 1}, 'openyamm_region_ramps': bj['ramps']}
    gd['materials'] = [material('Rob_Eye_B', tex['c'], bx), material('Rob_Eye_C', tex['c'])]
    VARIANTS = ['eye_b', 'eye_c']
prims[0]['material'] = 0
prims[0]['extensions'] = {'KHR_materials_variants': {'mappings': [
    {'material': i, 'variants': [i]} for i in range(len(VARIANTS))]}}
mesh['primitives'] = prims
mesh.pop('extras', None)
gd['meshes'] = [mesh]
gnode['mesh'] = 0
for n in gd['nodes']:
    if 'mesh' in n and n is not gnode:
        del n['mesh']
gd['extensions'] = {'KHR_materials_variants': {'variants': [{'name': v} for v in VARIANTS]}}
gd['extensionsUsed'] = ['KHR_materials_variants']
if 'samplers' not in gd or not gd['samplers']:
    gd['samplers'] = [{'magFilter': 9729, 'minFilter': 9987}]

used = set()
for m in gd['meshes']:
    for p in m['primitives']:
        used |= set(p['attributes'].values()) | {p['indices']}
for s in gd['skins']:
    used.add(s['inverseBindMatrices'])
for a in gd.get('animations', []):
    for s in a['samplers']:
        used |= {s['input'], s['output']}
order = sorted(used)
amap = {old: new_ for new_, old in enumerate(order)}
gd['accessors'] = [gd['accessors'][i] for i in order]
for m in gd['meshes']:
    for p in m['primitives']:
        p['attributes'] = {k: amap[v] for k, v in p['attributes'].items()}
        p['indices'] = amap[p['indices']]
for s in gd['skins']:
    s['inverseBindMatrices'] = amap[s['inverseBindMatrices']]
for a in gd.get('animations', []):
    for s in a['samplers']:
        s['input'], s['output'] = amap[s['input']], amap[s['output']]
G.save(out_path)
print('SPLICED', out_path, 'bind worst', worst, 'joints', len(gskin['joints']), 'new', len(new_joints))
