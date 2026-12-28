"""white_eyes.py <in.glb> <out.glb>: blank white eyes, as in the native sprite (user, 2026-12-26): no iris, ring or pupil.
Repaints only the texels of the two eyeball parts in the head base colour of LOD0/1, LOD2 and LOD3; all else stays."""
import io, json, struct, sys
import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

WHITE = np.array([240, 243, 248]) / 255
LID, CORNER, PAD = .16, .22, 5      # shade under the upper lid and at the corners, gutter in texels of a 1K sheet
CENTRE = np.array([.0268, 1.5027])  # eye centre, x (mirrored) and height, bind pose

data = open(sys.argv[1], 'rb').read()
size = struct.unpack('<I', data[12:16])[0]
doc, rest = json.loads(data[20:20 + size]), data[28 + size:]
KIND = {5126: 'f4', 5123: 'u2', 5125: 'u4', 5121: 'u1'}
WIDTH = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def accessor(i):
    a = doc['accessors'][i]
    v, d, n = doc['bufferViews'][a['bufferView']], np.dtype(KIND[a['componentType']]), WIDTH[a['type']]
    r = np.ndarray((a['count'], n), d, rest, v.get('byteOffset', 0) + a.get('byteOffset', 0),
                   (v.get('byteStride', d.itemsize * n), d.itemsize))
    return r / np.iinfo(d).max if a.get('normalized') else r.astype(float if d.kind == 'f' else int)


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def raster(uv, tris, pos, n):
    """position of every texel centre inside the triangles"""
    where = np.full((n, n, 3), np.nan)
    for t in tris:
        q = uv[t] * n - .5
        lo, hi = np.floor(q.min(0)).astype(int), np.ceil(q.max(0)).astype(int) + 1
        xs, ys = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1]))
        m = np.array([q[1] - q[0], q[2] - q[0]]).T
        if abs(np.linalg.det(m)) < 1e-9:
            continue
        w = np.linalg.solve(m, np.stack([xs.ravel() - q[0, 0], ys.ravel() - q[0, 1]]))
        w = np.vstack([1 - w.sum(0), w]).T
        k = (w > -.02).all(1)
        where[ys.ravel()[k] % n, xs.ravel()[k] % n] = w[k] @ pos[t]
    return where


jobs, eye_points, face_points = {}, None, None
for mesh in doc['meshes']:
    if mesh['name'].endswith('Shadow'):
        continue
    for p in mesh['primitives']:
        material = doc['materials'][p['material']]
        if not material['name'].startswith('M432Head'):
            continue
        pos, uv = accessor(p['attributes']['POSITION']), accessor(p['attributes']['TEXCOORD_0'])
        tris = accessor(p['indices']).reshape(-1, 3)
        texture = material['pbrMetallicRoughness']['baseColorTexture']['index']
        jobs.setdefault(doc['textures'][texture]['source'], []).append((mesh['name'], uv, tris, pos))
        if eye_points is None:
            # LOD0 comes first: the eyeballs are the two texture islands of 95 triangles at the eye centres
            weld = np.unique(np.c_[pos.round(5), uv.round(5)], axis=0, return_inverse=True)[1].ravel()
            f = weld[tris]
            e = np.vstack([f[:, :2], f[:, 1:]])
            part = connected_components(coo_matrix((np.ones(len(e)), e.T), shape=(weld.max() + 1,) * 2))[1][f[:, 0]]
            eye = np.zeros(len(tris), bool)
            for c in np.unique(part):
                x = pos[np.unique(tris[part == c])]
                mid, wide = (x.min(0) + x.max(0)) / 2, np.ptp(x, axis=0)
                eye |= (part == c) & bool(np.hypot(abs(mid[0]) - CENTRE[0], mid[1] - CENTRE[1]) < .002
                                          and wide[0] < .025 and wide[1] < .006)
            assert eye.sum() == 190, eye.sum()
            lod0 = (uv, tris, eye, pos)
            grid = np.array([(i, j, 8 - i - j) for i in range(9) for j in range(9 - i)]) / 8
            near_eyes = np.abs(pos[tris].mean(1)[:, 1] - CENTRE[1]) < .05
            eye_points = (grid @ pos[tris[eye]]).reshape(-1, 3)
            face_points = (grid @ pos[tris[~eye & near_eyes]]).reshape(-1, 3)
eye_tree, face_tree = cKDTree(eye_points), cKDTree(face_points)

views = {doc['images'][i]['bufferView']: i for i in jobs}
fresh = {}
for i, users in jobs.items():
    v = doc['bufferViews'][doc['images'][i]['bufferView']]
    image = Image.open(io.BytesIO(rest[v.get('byteOffset', 0):][:v['byteLength']]))
    paint = np.asarray(image).copy()
    n = paint.shape[0]
    assert paint.shape[:2] == (n, n)
    where, other = np.full((n, n, 3), np.nan), np.zeros((n, n), bool)
    if users[0][0] == 'Warrior':
        uv, tris, eye, pos = lod0
        where = raster(uv, tris[eye], pos, n)
        other = ~np.isnan(raster(uv, tris[~eye], pos, n)[..., 0])
    else:       # the far sheets cut the eyes up: texels whose nearest point of LOD0 lies on an eyeball
        for name, uv, tris, pos in users:
            r = raster(uv, tris, pos, n)
            used = ~np.isnan(r[..., 0])
            de, df = eye_tree.query(r[used])[0], face_tree.query(r[used])[0]
            hit = np.zeros((n, n), bool)
            hit[used] = (de < df) & (de < .006)
            where[hit] = r[hit]
            other |= used & ~hit
    inside = ~np.isnan(where[..., 0])
    assert inside.any(), users[0][0]
    clash = inside & other
    far, near = ndimage.distance_transform_edt(~inside, return_indices=True)
    # the gutter stops half-way to the next surface, whose own gutter stays
    change = inside | ((far <= max(1, PAD * n / 1024)) & (far < ndimage.distance_transform_edt(~other)))
    at = where[near[0], near[1]][change]
    x, z = np.abs(at[:, 0]) - CENTRE[0], at[:, 1] - CENTRE[1]
    shade = (1 - LID * smooth(.0004, .0024, z)) * (1 - CORNER * smooth(.0070, .0112, np.abs(x)))
    paint[change, :3] = (WHITE * shade[:, None] * 255).round()
    out = io.BytesIO()
    Image.fromarray(paint).save(out, 'PNG', optimize=True)
    fresh[doc['images'][i]['bufferView']] = out.getvalue()
    print(doc['images'][i]['name'], n, 'eye texels', int(inside.sum()), 'changed', int(change.sum()), 'shared with others',
          int(clash.sum()), [u[0] for u in users])

blob = bytearray()
for k, v in enumerate(doc['bufferViews']):
    part = fresh.get(k) or rest[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
    blob += b'\0' * (-len(blob) % 16)
    v['byteOffset'], v['byteLength'] = len(blob), len(part)
    blob += part
blob += b'\0' * (-len(blob) % 4)
doc['buffers'][0]['byteLength'] = len(blob)
text = json.dumps(doc, separators=(',', ':'), ensure_ascii=False).encode()
text += b' ' * (-len(text) % 4)
with open(sys.argv[2], 'wb') as f:
    f.write(struct.pack('<4sIIII', b'glTF', 2, 28 + len(text) + len(blob), len(text), 0x4E4F534A) + text)
    f.write(struct.pack('<II', len(blob), 0x004E4942) + blob)
