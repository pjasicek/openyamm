"""mouth_far.py <in.glb> <out.glb>: the mouth at LOD2, last step after tuck_far.py. The skin triangles around the lips have 2 to 20 texels each and took lip red into the chin (a streak like blood under the mouth corner): their texels
are painted again from LOD0 as seen from the front, and they shade with LOD0's normals smoothed over 2 mm and a flat normal map: with so few texels the map cannot undo the crease normals at the lips (light and dark spikes). The dark plate behind the lips came through the coarse lower lip: 6 mm inwards. Nothing else in the file changes; the nine looks share this map (their colours are ramps)."""
import io, sys
from pathlib import Path
P = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(P / 'scripts'), str(P.parent / 'lod_repair_claude/scripts'), str(P.parents[2] / 'tools')]
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
import transfer_far as far, transfer_textures as t
from build_actor_lods import read_glb, write_glb
from build_lods import source_faces
from splice_lods import floats, compact
BOX, S, SS, BACK = (-.056, .056, 1.372, 1.446), 1400, 4, .006; CX, CY, R = 0., 1.41, .075
doc, b = read_glb(Path(sys.argv[1])); b = bytearray(b)
def head(name):
    m = next(x for x in doc['meshes'] if x['name'] == name); p = next(p for p in m['primitives'] if 'Head' in doc['materials'][p['material']]['name']); return p, floats(doc, b, p['attributes']['POSITION']).astype(float), source_faces(doc, b, p), floats(doc, b, p['attributes']['TEXCOORD_0']).astype(float), doc['materials'][p['material']]
p, X, f, uv, mat = head('M312'); im = t.image(doc, b, t.material_maps(mat)['basecolor'], 'RGB'); q = X[f]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); near = np.flatnonzero((n[:, 2] > 0) & (np.abs(q[..., 0] - CX).min(1) < R) & (np.abs(q[..., 1] - CY).min(1) < R) & (q[..., 2].mean(1) > .05))
pix = np.stack([(q[near][..., 0] - CX + R) / (2 * R), 1 - (q[near][..., 1] - CY + R) / (2 * R)], -1); front = np.zeros((S, S, 3)); nrm = np.zeros((S, S, 3)); XN = floats(doc, b, p['attributes']['NORMAL']).astype(float); z = np.full((S, S), -9.)
for j, fi in enumerate(near):
    try: _, x, y, w = t.rasterize(pix[j:j + 1], S)
    except ValueError: continue
    d = (w * q[fi][:, 2]).sum(1); k = d > z[y, x]; x, y, w = x[k], y[k], w[k]; z[y, x] = d[k]; front[y, x] = t.sample(im, (w[:, :, None] * uv[f[fi]]).sum(1)); nrm[y, x] = (w[:, :, None] * XN[f[fi]]).sum(1)
p, X, f, uv, mat = head('M312_LOD2'); q = X[f]; n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]; c = q.mean(1); part = far.part_of(q); skin = part == far.ids['Skin']
todo = np.flatnonzero(skin & (n[:, 2] > .3) & (c[:, 0] > BOX[0]) & (c[:, 0] < BOX[1]) & (c[:, 1] > BOX[2]) & (c[:, 1] < BOX[3]) & (c[:, 2] > .1))
ti = t.material_maps(mat)['basecolor']; pic = t.image(doc, b, ti, 'RGB').astype(float); N = pic.shape[0]; new = pic.copy(); own = np.full((N, N), -1); _i, x, y, _ = t.rasterize(uv[f], N); own[y, x] = _i
tn = t.material_maps(mat)['normal']; nmap = t.image(doc, b, tn, 'RGB').astype(float); assert nmap.shape == pic.shape; low = c[:, 1] < 1.428; flat = np.zeros((N, N), bool)
off = (np.arange(SS) + .5) / SS; best = np.full((N, N), 9.)
for i in todo:
    a, e1, e2 = uv[f[i, 0]] * N, (uv[f[i, 1]] - uv[f[i, 0]]) * N, (uv[f[i, 2]] - uv[f[i, 0]]) * N; det = e1[0] * e2[1] - e1[1] * e2[0]
    if abs(det) < 1e-9: continue
    tri = uv[f[i]] * N; lo, hi = np.floor(tri.min(0) - 1.6).astype(int), np.ceil(tri.max(0) + 1.6).astype(int)
    for ty in range(max(lo[1], 0), min(hi[1], N - 1) + 1):
        for tx in range(max(lo[0], 0), min(hi[0], N - 1) + 1):
            if own[ty, tx] >= 0 and own[ty, tx] != i: continue                       # another triangle's texel
            g = np.stack(np.meshgrid(tx + off, ty + off), -1).reshape(-1, 2) - a; u, v = (g[:, 0] * e2[1] - g[:, 1] * e2[0]) / det, (e1[0] * g[:, 1] - e1[1] * g[:, 0]) / det
            m = np.array([tx + .5, ty + .5]); s = 9.
            for k in range(3): A, B = tri[k], tri[(k + 1) % 3]; h = np.clip((m - A) @ (B - A) / max((B - A) @ (B - A), 1e-9), 0, 1); s = min(s, np.linalg.norm(m - A - h * (B - A)))
            if own[ty, tx] == i: s = 0
            if s > 1.5 or s >= best[ty, tx]: continue
            pt = q[i, 0] + u[:, None] * (q[i, 1] - q[i, 0]) + v[:, None] * (q[i, 2] - q[i, 0]); px = np.clip((pt[:, 0] - CX + R) / (2 * R) * S, 0, S - 1).astype(int); py = np.clip((1 - (pt[:, 1] - CY + R) / (2 * R)) * S, 0, S - 1).astype(int); ok = z[py, px] > -9
            if ok.any(): new[ty, tx] = front[py[ok], px[ok]].mean(0); best[ty, tx] = s; flat[ty, tx] = low[i]
print('mouth triangles', len(todo), 'texels painted', int((best < 9).sum()), 'of', N * N, 'largest change', round(float(np.abs(new - pic).max())))
nmap[flat] = [128, 128, 255]
for tex_, pic_ in ((ti, new), (tn, nmap)): o = io.BytesIO(); Image.fromarray(np.clip(np.round(pic_), 0, 255).astype('u1')).save(o, 'PNG'); b.extend(b'\0' * (-len(b) % 4)); src = doc['images'][doc['textures'][tex_]['source']]; doc['bufferViews'].append(dict(buffer=0, byteOffset=len(b), byteLength=o.tell())); b.extend(o.getvalue()); src['bufferView'] = len(doc['bufferViews']) - 1
mine = todo[low[todo]]; other = np.setdiff1d(np.arange(len(f)), mine); vi = np.setdiff1d(np.unique(f[mine]), np.unique(f[other])); sg = .002 / (2 * R) * S; soft = np.stack([gaussian_filter(nrm[..., k], sg) for k in range(3)], -1); a = doc['accessors'][p['attributes']['NORMAL']]; v = doc['bufferViews'][a['bufferView']]; assert 'byteStride' not in v; s = v.get('byteOffset', 0) + a.get('byteOffset', 0); vn = np.frombuffer(bytes(b[s:s + a['count'] * 12]), 'f4').reshape(-1, 3).copy()
px = np.clip((X[vi, 0] - CX + R) / (2 * R) * S, 0, S - 1).astype(int); py = np.clip((1 - (X[vi, 1] - CY + R) / (2 * R)) * S, 0, S - 1).astype(int); q_ = soft[py, px]; q_ /= np.linalg.norm(q_, axis=1)[:, None]; print('normals', len(vi), 'of', len(np.unique(f[mine])), 'vertices, turned by at most deg', round(float(np.degrees(np.arccos(np.clip((q_ * vn[vi]).sum(1), -1, 1))).max()))); vn[vi] = q_; b[s:s + a['count'] * 12] = vn.astype('f4').tobytes()
a = doc['accessors'][p['attributes']['POSITION']]; v = doc['bufferViews'][a['bufferView']]; assert 'byteStride' not in v; s = v.get('byteOffset', 0) + a.get('byteOffset', 0); x = np.frombuffer(bytes(b[s:s + a['count'] * 12]), 'f4').reshape(-1, 3).copy(); mv = np.setdiff1d(np.unique(f[part == far.ids['Mouth']]), np.unique(f[part != far.ids['Mouth']])); x[mv, 2] -= BACK; print('plate vertices moved', len(mv), 'triangles', int((part == far.ids['Mouth']).sum()))
b[s:s + a['count'] * 12] = x.tobytes(); a['min'], a['max'] = x.min(0).tolist(), x.max(0).tolist(); r = compact(doc, bytes(b)); doc, b = r if isinstance(r, tuple) else (doc, r); write_glb(Path(sys.argv[2]), doc, bytes(b))
