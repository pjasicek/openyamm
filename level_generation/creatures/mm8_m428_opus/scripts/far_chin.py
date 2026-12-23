"""far_chin.py <export.glb>: LOD3's neck kept the dark of the chin's underside as a hard patch that reads as a beard. Neck texels darker than the neck go to its tone, and the neck's normals no longer face down.
LOD2 and LOD3: arm bands and ruffles took dark rims and steep normals from LOD0 (dark nicks): both are evened out. Run it before far_sink.py. In place."""
import io, json, struct, sys; from pathlib import Path; import numpy as np; from PIL import Image
F = Path(sys.argv[1]); b = F.read_bytes(); n = struct.unpack_from('<I', b, 12)[0]; d = json.loads(b[20:20 + n]); B = bytearray(b[28 + n:]); Ty = {5123: '<u2', 5125: '<u4', 5126: '<f4'}; K = dict(SCALAR=1, VEC2=2, VEC3=3)
def view(i): a = d['accessors'][i]; w = d['bufferViews'][a['bufferView']]; t = np.dtype(Ty[a['componentType']]); k = K[a['type']]; return np.ndarray((a['count'], k), t, B, w.get('byteOffset', 0) + a.get('byteOffset', 0), (w.get('byteStride', t.itemsize * k), t.itemsize))
q = next(p for m in d['meshes'] if m['name'] == 'M428_LOD3' for p in m['primitives'] if 'Head' in d['materials'][p['material']]['name']); A = q['attributes']; X, N, U = (np.array(view(A[k]), float) for k in ('POSITION', 'NORMAL', 'TEXCOORD_0')); f = np.array(view(q['indices'])).reshape(-1, 3).astype(int)
M = d['materials'][q['material']]; I = d['images'][d['textures'][M['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]; w = d['bufferViews'][I['bufferView']]; o = w.get('byteOffset', 0); im = np.asarray(Image.open(io.BytesIO(bytes(B[o:o + w['byteLength']]))).convert('RGB'), 'f4').copy(); S = im.shape[0]
c = X[f].mean(1); low = X[f][:, :, 1].min(1); neck = np.flatnonzero((low > 1.44) & (low < 1.53) & (X[f][:, :, 1].max(1) < 1.625) & (np.abs(c[:, 0]) < .06) & (c[:, 1] > 1.49)); print('neck triangles', len(neck))
def texels(T, S):
  m = np.zeros((S, S), bool); yy, xx = np.mgrid[0:S, 0:S] + .5
  for t in T:
    t = t * S; e = np.array([[t[1, 0] - t[0, 0], t[2, 0] - t[0, 0]], [t[1, 1] - t[0, 1], t[2, 1] - t[0, 1]]]); D = np.linalg.det(e)
    if abs(D) < 1e-6: continue
    u, v = np.einsum('ij,jhw->ihw', np.linalg.inv(e), np.stack([xx - t[0, 0], yy - t[0, 1]])); h = .75 * np.sqrt((e ** 2).sum()) / abs(D); m |= (u > -h) & (v > -h) & (u + v < 1 + h)
  return m
m = texels(U[f[neck]], S)
L = im @ np.array([.2126, .7152, .0722], 'f4'); tone = np.median(im[m & (L > np.percentile(L[m], 50))], 0); lt = tone @ np.array([.2126, .7152, .0722]); k = np.clip((.95 - L / lt) / .12, 0, 1)[..., None] * m[..., None]; new = im * (1 - k) + tone * np.clip(L / lt, .93, 1)[..., None] * k; print('neck tone', tone.round(), 'texels lifted', int((k[..., 0] > .1).sum()), 'of', int(m.sum()), 'darkest before', L[m].min().round())
def store(I, a):
    s = io.BytesIO(); Image.fromarray((a + .5).clip(0, 255).astype('u1')).save(s, 'PNG'); z = s.getvalue(); B.extend(b'\0' * (-len(B) % 4)); d['bufferViews'].append(dict(buffer=0, byteOffset=len(B), byteLength=len(z))); I['bufferView'] = len(d['bufferViews']) - 1; B.extend(z); B.extend(b'\0' * (-len(B) % 4)); d['buffers'][0]['byteLength'] = len(B)
J = d['images'][d['textures'][M['normalTexture']['index']]['source']]; w = d['bufferViews'][J['bufferView']]; o = w.get('byteOffset', 0); nm = np.asarray(Image.open(io.BytesIO(bytes(B[o:o + w['byteLength']]))).convert('RGB'), 'f4').copy(); mm = np.asarray(Image.fromarray(m).resize(nm.shape[1::-1], Image.NEAREST)); nm[mm] = nm[mm] * .15 + np.float32([128, 128, 255]) * .85; store(I, new); store(J, nm)      # the bake's normals still faced down there
def load(I): w = d['bufferViews'][I['bufferView']]; o = w.get('byteOffset', 0); return np.asarray(Image.open(io.BytesIO(bytes(B[o:o + w['byteLength']]))).convert('RGB'), 'f4').copy()
from scipy.spatial import cKDTree; g = np.load(Path(__file__).resolve().parents[1] / 'work/rig.npz'); vp = np.array([str(x) for x in g['parts']])[g['part']]; RV = g['v'] @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float).T
for l in (2, 3):
    q2 = next(p for m_ in d['meshes'] if m_['name'] == f'M428_LOD{l}' for p in m_['primitives'] if 'Head' not in d['materials'][p['material']]['name']); X2, U2 = (np.array(view(q2['attributes'][k_]), float) for k_ in ('POSITION', 'TEXCOORD_0')); f2 = np.array(view(q2['indices'])).reshape(-1, 3).astype(int); M2 = d['materials'][q2['material']]; I2, J2 = (d['images'][d['textures'][t['index']]['source']] for t in (M2['pbrMetallicRoughness']['baseColorTexture'], M2['normalTexture'])); c2, n2 = load(I2), load(J2)
    for part, low_, keep_ in (('Armband', .85, .25), ('Flounce', .62, .5)):
        for e_ in '.L', '.R':
            t_ = (cKDTree(RV[vp == part + e_]).query(X2)[0] < 1e-4)[f2].all(1); m2 = texels(U2[f2[t_]], len(c2)); L2 = c2 @ np.array([.2126, .7152, .0722], 'f4'); md = np.median(L2[m2]); tn = np.median(c2[m2], 0); w_ = (np.clip((low_ + .1 - L2 / md) / .1, 0, 1) * m2)[..., None]; c2 = c2 * (1 - w_) + tn * np.clip(L2 / md, low_, 1)[..., None] * w_
            mm = np.asarray(Image.fromarray(m2).resize(n2.shape[1::-1], Image.NEAREST)); n2[mm] = n2[mm] * keep_ + np.float32([128, 128, 255]) * (1 - keep_); print(f'LOD{l}', part + e_, int(t_.sum()), 'triangles, texels lifted', int((w_ > .1).sum()), 'of', int(m2.sum()))
    store(I2, c2); store(J2, n2)
vi = np.unique(f[neck]); vi = vi[(N[vi, 1] < .05) & (X[vi, 1] < 1.60)]; nn = N[vi].copy(); nn[:, 1] = .05; r = X[vi] - [0, 0, .03]; r[:, 1] = 0; r /= np.linalg.norm(r, axis=1)[:, None]; nn = nn + .6 * r; nn /= np.linalg.norm(nn, axis=1)[:, None]; view(A['NORMAL'])[vi] = nn.astype('f4'); print('normals raised', len(vi))
j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); F.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(B)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(B), 0x004E4942) + bytes(B))
