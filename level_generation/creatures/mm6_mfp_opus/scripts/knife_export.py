"""The knife's own file with a texture: its outline was read off references_hd/knife_side.png, so that picture lies on both flat sides as it is. Grade towards the bitmaps: bright steel, orange-brown grip, pale pommel.
-> work/maps/mfp_knife_*.png, export/mm6_mfp_knife_opus.glb (scale of the figure, own axes; node mm6_mfp_knife)"""
import json, struct
import numpy as np
from PIL import Image
from scipy import ndimage
import knife as KN
from geo import P
S, SX = 512, 256; X0, Y0, W, WX = 184., 20., 720., 150.      # window of the master in its half-size pixels: corner, height, width; the texture is 256 x 512
K = 1.648 / float(np.load(P / 'work/frozen/rig.npz')['v'][:, 2].max()); L = np.array([.2126, .7152, .0722]); ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
im = np.asarray(Image.open(P / 'references_hd/knife_side.png').convert('RGB'), 'f4') / 255; hh, ww = im.shape[:2]; f = ww / 512                # picture pixels per outline unit
v = {}; fig = np.zeros((hh, ww), bool); from PIL import ImageDraw
poly = np.vstack([KN.SP, KN.ED[::-1]]); poly = np.c_[poly[:, 0], 466 - (466 - poly[:, 1]) / 1.10]; c = KN.CEN; hw = KN.HWD; hand = np.vstack([np.c_[np.interp(np.arange(462, 714, 4), c[:, 1], c[:, 0]) - .92 * np.interp(np.arange(462, 714, 4), c[:, 1], hw), np.arange(462, 714, 4)], np.c_[np.interp(np.arange(710, 461, -4), c[:, 1], c[:, 0]) + .92 * np.interp(np.arange(710, 461, -4), c[:, 1], hw), np.arange(710, 461, -4)]])
q = Image.new('L', (ww, hh)); d = ImageDraw.Draw(q); [d.polygon([tuple(x * f) for x in p], fill=255) for p in (poly, hand)]; fig = ndimage.binary_erosion(np.asarray(q) > 0, iterations=int(4 * f)); i = ndimage.distance_transform_edt(~fig, return_distances=False, return_indices=True); a = im[tuple(i)]      # the ground never shows at an edge
y = np.arange(hh)[:, None] / f * np.ones((1, ww)); l = a @ L; steel = y < 468; brass = (y >= 468) & (y < 504); grip = (y >= 504) & (y < 684); pom = y >= 684; g = l[..., None] * np.ones(3); o = a.copy()
def tone(m, col, con): md = np.median(l[m & fig]); t = np.clip(1 + con * (l / md - 1), .12, 2.2)[..., None]; o[m] = np.clip(np.array(col) / 255 * t, 0, 1)[m]
tone(steel, (112, 116, 124), 1.0); tone(brass, (196, 142, 56), .8); tone(grip, (150, 84, 40), 1.1); tone(pom, (164, 146, 112), .8)
src = [(Y0 + (np.arange(S) + .5) / S * W)[:, None] * f * np.ones((1, SX)), (X0 + (np.arange(SX) + .5) / SX * WX)[None] * f * np.ones((S, 1))]
smp = lambda A, sg: np.stack([ndimage.map_coordinates(ndimage.gaussian_filter(A[..., c_], sg), src, order=1, mode='nearest') for c_ in range(A.shape[2])], -1); bc = smp(o, .9)
h = smp((ndimage.gaussian_filter(l, 1) - ndimage.gaussian_filter(l, 8))[..., None], 1.)[..., 0]; n = np.dstack([-ndimage.sobel(h, 1) * 1.6, ndimage.sobel(h, 0) * 1.6, np.ones_like(h)]); n /= np.linalg.norm(n, axis=2)[..., None]; m = smp(np.dstack([np.where(grip, .15, .85), np.where(grip, .7, np.where(steel, .34, .3)), 0 * l]), .8)
O = P / 'work/maps'; O.mkdir(exist_ok=True); [Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype('u1')).resize((s // 2, s), Image.LANCZOS).save(O / f'mfp_knife_{k}.png') for k, A, s in (('basecolor', bc, S), ('normal', n * .5 + .5, S), ('orm', m, 256))]
C = np.eye(3); doc = dict(asset=dict(version='2.0', generator='OpenYAMM mm6_mfp_opus'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name='mm6_mfp_knife', mesh=0)], meshes=[dict(name='mm6_mfp_knife_LOD0', primitives=[])], accessors=[], bufferViews=[], images=[], textures=[], samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)]); blob = bytearray()
def view(b): blob.extend(b'\0' * (-len(blob) % 4)); doc['bufferViews'].append(dict(buffer=0, byteOffset=len(blob), byteLength=len(b))); blob.extend(b); return len(doc['bufferViews']) - 1
def acc(A, typ, comp='f4', mm=False):
    A = np.ascontiguousarray(A, comp); d = dict(bufferView=view(A.tobytes()), componentType={'f4': 5126, 'u2': 5123}[comp], count=len(A), type=typ); mm and d.update(min=A.min(0).tolist(), max=A.max(0).tolist()); doc['accessors'].append(d); return len(doc['accessors']) - 1
def tex(k): doc['images'].append(dict(name=f'mfp_knife_{k}', mimeType='image/png', bufferView=view((O / f'mfp_knife_{k}.png').read_bytes()))); doc['textures'].append(dict(source=len(doc['images']) - 1, sampler=0)); return dict(index=len(doc['textures']) - 1)
VV, NN, UV = [], [], []
for name, (v, fa, _) in KN.parts(False).items():
    F = np.array([(p[0], p[i], p[i + 1]) for p in fa for i in range(1, len(p) - 1)]); T = v[F]; fn = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); un = fn / np.maximum(np.linalg.norm(fn, axis=1), 1e-12)[:, None]; N = np.empty_like(T)
    for t in range(len(F)):
        for k in range(3): r = (F == F[t, k]).any(1); r &= un @ un[t] > (.80 if name == 'Blade' else .35); s = fn[r].sum(0); s = s if np.linalg.norm(s) > 1e-14 else np.array([0, 0, 1e-9]); N[t, k] = s / np.linalg.norm(s)
    p = T.reshape(-1, 3)[:, :2] @ np.stack([KN._ax, KN._ay]) / KN.MM + KN.O
    if name == 'Blade': p[:, 1] = 466 - (466 - p[:, 1]) / 1.10
    VV.append(T.reshape(-1, 3) * K); NN.append(N.reshape(-1, 3)); UV.append(np.c_[(p[:, 0] - X0) / WX, (p[:, 1] - Y0) / W])
V, N, U = map(np.vstack, (VV, NN, UV)); key, inv = np.unique(np.c_[V, N, U].round(6), axis=0, return_inverse=True); V, N, U = key[:, :3], key[:, 3:6] / np.linalg.norm(key[:, 3:6], axis=1)[:, None], key[:, 6:]
doc['materials'] = [dict(name='PeasantF3Knife', pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1, baseColorTexture=tex('basecolor'), metallicRoughnessTexture=tex('orm')), normalTexture=tex('normal'), extras=dict(openyamm_specular_mask=True, openyamm_specular=1.0))]
doc['meshes'][0]['primitives'].append(dict(attributes=dict(POSITION=acc(V, 'VEC3', mm=True), NORMAL=acc(N, 'VEC3'), TEXCOORD_0=acc(U, 'VEC2')), indices=acc(inv.ravel(), 'SCALAR', 'u2'), material=0)); blob.extend(b'\0' * (-len(blob) % 4)); doc['buffers'] = [dict(byteLength=len(blob))]; js = json.dumps(doc, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
out = P / 'export/mm6_mfp_knife_opus.glb'; out.write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(js) + len(blob)) + struct.pack('<II', len(js), 0x4E4F534A) + js + struct.pack('<II', len(blob), 0x004E4942) + blob); print('WROTE', out, len(inv) // 3, 'triangles', out.stat().st_size, 'uv', U.min(0).round(3), U.max(0).round(3))
