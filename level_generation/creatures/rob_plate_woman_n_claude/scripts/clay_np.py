"""Clay views of a GLB (static rest mesh, node transforms applied) or an npz (co, tri[, lab]) without any GPU:
orthographic z-buffer raster, Lambert + rim, optional per-label colours. glTF frame (y up) or Blender frame (z up).
Usage: clay_np.py <in.glb|npz> <out.png> [--yaws 0,45,90,180,270] [--size 700] [--up y|z] [--front -z|+z|-y|+y]
       [--label-attr lab] [--title text]"""
import sys, argparse, struct, json
import numpy as np
from PIL import Image, ImageDraw

ap = argparse.ArgumentParser()
ap.add_argument('inp'); ap.add_argument('out')
ap.add_argument('--yaws', default='0,45,90,180,270')
ap.add_argument('--size', type=int, default=700)
ap.add_argument('--up', default='')
ap.add_argument('--title', default='')
ap.add_argument('--pitch', type=float, default=0.0)
ap.add_argument('--annotate', action='store_true', help='write each label number at its visible centroid')
ap.add_argument('--crop', default='', help='x0,y0,x1,y1 in world units of the view plane (after yaw)')
args = ap.parse_args()

PALETTE = np.array([[200, 200, 200], [230, 160, 120], [120, 170, 230], [230, 220, 120], [150, 220, 150], [220, 130, 200],
                    [120, 220, 220], [240, 120, 120], [170, 140, 240], [250, 190, 90], [140, 140, 140], [90, 200, 160],
                    [220, 220, 255], [255, 160, 200], [160, 120, 80], [100, 120, 200]], float)


def load_glb(path):
    from pygltflib import GLTF2
    g = GLTF2().load(path)
    blob = g.binary_blob()

    def acc(i):
        a = g.accessors[i]; bv = g.bufferViews[a.bufferView]
        comp = {5126: np.float32, 5125: np.uint32, 5123: np.uint16, 5121: np.uint8}[a.componentType]
        n = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}[a.type]
        off = (bv.byteOffset or 0) + (a.byteOffset or 0)
        stride = bv.byteStride or 0
        itemsize = np.dtype(comp).itemsize * n
        if stride and stride != itemsize:
            raw = np.frombuffer(blob, np.uint8, count=stride * a.count, offset=off).reshape(a.count, stride)[:, :itemsize]
            return np.frombuffer(raw.tobytes(), comp).reshape(a.count, n)
        return np.frombuffer(blob, comp, count=a.count * n, offset=off).reshape(a.count, n)

    def local(nd):
        if nd.matrix: return np.array(nd.matrix, float).reshape(4, 4).T
        M = np.eye(4)
        if nd.scale: M = np.diag([*nd.scale, 1]) @ M
        if nd.rotation:
            x, y, z, w = nd.rotation
            R = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                          [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                          [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
            R4 = np.eye(4); R4[:3, :3] = R; M = R4 @ M
        if nd.translation:
            T = np.eye(4); T[:3, 3] = nd.translation; M = T @ M
        return M
    cos, tris, labs = [], [], []; base = 0; k = 0
    scene = g.scenes[g.scene or 0]

    def walk(i, P):
        nonlocal base, k
        nd = g.nodes[i]; M = P @ local(nd)
        if nd.mesh is not None and nd.skin is None or (nd.mesh is not None):
            for pr in g.meshes[nd.mesh].primitives:
                co = acc(pr.attributes.POSITION).astype(float)
                co = co @ M[:3, :3].T + M[:3, 3] if nd.skin is None else co
                t = acc(pr.indices).reshape(-1, 3).astype(int) if pr.indices is not None else np.arange(len(co)).reshape(-1, 3)
                cos.append(co); tris.append(t + base); labs.append(np.full(len(t), k)); base += len(co); k += 1
        for c in nd.children or []: walk(c, M)
    for r in scene.nodes: walk(r, np.eye(4))
    return np.vstack(cos), np.vstack(tris), np.concatenate(labs)


if args.inp.endswith('.npz'):
    D = np.load(args.inp); co = D['co'].astype(float); tri = D['tri'].astype(int)
    lab = D['lab'][tri[:, 0]] if 'lab' in D else (D['comp'][tri[:, 0]] if 'comp' in D else np.zeros(len(tri), int))
    up = args.up or 'z'
else:
    co, tri, lab = load_glb(args.inp); up = args.up or 'y'
if up == 'z':                                  # Blender frame -> y up, front -z  (Blender front is -y)
    co = np.stack([co[:, 0], co[:, 2], co[:, 1]], 1)
S = args.size
views = []
for yaw in [float(v) for v in args.yaws.split(',')]:
    a = np.radians(yaw); c, s = np.cos(a), np.sin(a)
    R = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    p = np.radians(args.pitch); cp, sp = np.cos(p), np.sin(p)
    Rp = np.array([[1, 0, 0], [0, cp, -sp], [0, sp, cp]])
    V = co @ R.T @ Rp.T                       # camera looks along +z from -z (front -z faces camera)
    lo, hi = V.min(0), V.max(0)
    if args.crop:
        x0, y0, x1, y1 = [float(v) for v in args.crop.split(',')]; lo = np.array([x0, y0, 0]); hi = np.array([x1, y1, 0])
    span = max(hi[0] - lo[0], hi[1] - lo[1]) * 1.04
    ctr = (lo + hi) / 2
    px = (V[:, 0] - ctr[0]) / span * S + S / 2
    py = S / 2 - (V[:, 1] - ctr[1]) / span * S
    z = V[:, 2]
    zb = np.full((S, S), np.inf); img = np.full((S, S, 3), 60.0)
    t0, t1, t2 = V[tri[:, 0]], V[tri[:, 1]], V[tri[:, 2]]
    nrm = np.cross(t1 - t0, t2 - t0); nl = np.linalg.norm(nrm, axis=1) + 1e-12; nrm /= nl[:, None]
    L = np.array([-0.4, 0.6, -0.7]); L /= np.linalg.norm(L)
    shade = 0.25 + 0.75 * np.abs(nrm @ L)
    back = nrm[:, 2] > 0
    col = PALETTE[lab % len(PALETTE)] if lab.max() > 0 else np.tile([200, 200, 200], (len(tri), 1)).astype(float)
    X = np.stack([px[tri], py[tri]], 2)
    for i in np.argsort(-z[tri].mean(1)):
        (ax, ay), (bx, by), (cx, cy) = X[i]
        x0, x1 = int(max(min(ax, bx, cx), 0)), int(min(max(ax, bx, cx) + 1, S))
        y0, y1 = int(max(min(ay, by, cy), 0)), int(min(max(ay, by, cy) + 1, S))
        if x0 >= x1 or y0 >= y1: continue
        gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
        d = (by - cy) * (ax - cx) + (cx - bx) * (ay - cy)
        if abs(d) < 1e-12: continue
        w0 = ((by - cy) * (gx - cx) + (cx - bx) * (gy - cy)) / d
        w1 = ((cy - ay) * (gx - cx) + (ax - cx) * (gy - cy)) / d
        w2 = 1 - w0 - w1
        m = (w0 >= -1e-6) & (w1 >= -1e-6) & (w2 >= -1e-6)
        if not m.any(): continue
        zz = w0 * z[tri[i, 0]] + w1 * z[tri[i, 1]] + w2 * z[tri[i, 2]]
        sub = zb[y0:y1, x0:x1]; m &= zz < sub
        sub[m] = zz[m]
        c_ = col[i] * shade[i] * (0.75 if back[i] else 1.0)
        img[y0:y1, x0:x1][m] = c_
    im_ = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8))
    if args.annotate:
        dr = ImageDraw.Draw(im_)
        tc = np.stack([px[tri].mean(1), py[tri].mean(1)], 1)
        front_ = ~back
        for l in np.unique(lab):
            m_ = (lab == l) & front_
            if m_.sum() < 3: continue
            cx_, cy_ = tc[m_].mean(0)
            dr.text((cx_ - 4, cy_ - 5), str(int(l)), fill=(0, 0, 0)); dr.text((cx_ - 5, cy_ - 6), str(int(l)), fill=(255, 255, 255))
    views.append(im_)
W = Image.new('RGB', (S * len(views), S + (24 if args.title else 0)), (40, 40, 40))
for i, v in enumerate(views): W.paste(v, (i * S, 24 if args.title else 0))
if args.title: ImageDraw.Draw(W).text((6, 4), args.title, fill=(255, 255, 255))
W.save(args.out)
print('CLAY', args.out, 'tris', len(tri), 'bounds', co.min(0).round(3).tolist(), co.max(0).round(3).tolist())
