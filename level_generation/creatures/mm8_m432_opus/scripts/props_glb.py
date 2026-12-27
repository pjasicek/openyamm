"""props_glb.py: paint and export of the sword: work/maps/m432_sword_*.png, export/mm8_m432_sword_opus.glb with three smaller LODs (qem.py), the tier variants m432_a/b/c, single-sided.
Blade along +y, guard along x, origin in the grip, as in the installed attachments. The paint is made from the bakes and from noise in space: no seams, nothing to project."""
import json, os, struct, subprocess, sys; from pathlib import Path; import numpy as np
from PIL import Image
from scipy import ndimage
import raster
P = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(P.parent / 'claude_shared')); from gutter_fill import coverage, pad
TR = ['m432_a', 'm432_b', 'm432_c']; G = ndimage.gaussian_filter; ss = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
def vol(p, sc, seed):
    """smooth noise in space, about -1..1; sc: cells per metre in x y z"""
    r = np.random.default_rng(seed).normal(size=(64, 64, 64)); r = G(r, 1, mode='wrap'); r /= r.std() * 2; return ndimage.map_coordinates(r, (p * np.array(sc)).T % 64, order=1, mode='grid-wrap')
def marks(p):
    """grinding marks: thin sharp scratches along the blade, a few across, each side its own; drawn at .4 mm"""
    r = np.random.default_rng(31); h = .0004; H, W = int(1.24 / h), int(.060 / h); o = np.zeros((2, H, W), 'f4')
    for s in range(2):
        for n, len_, slope, amp in ((3400, (.012, .09), .02, .15), (420, (.004, .012), .7, .17)):
            y, x, l, k, a = r.uniform(0, 1.24, n), r.uniform(0, .060, n), r.uniform(*len_, n), r.normal(0, slope, n), r.choice([-1, 1], n) * r.uniform(.4, 1, n) * amp
            for i in range(n): t = np.arange(0, l[i], h * .7); yy, xx = ((y[i] + t) / h).astype(int), ((x[i] + k[i] * t) / h).astype(int); m = (yy < H) & (xx >= 0) & (xx < W - 1); o[s, yy[m], xx[m]] = a[i]; o[s, yy[m], xx[m] + 1] = a[i]
    return o[(p[:, 2] > 0).astype(int), np.clip(p[:, 1] / h, 0, H - 1).astype(int), np.clip((p[:, 0] + .030) / h, 0, W - 1).astype(int)]
def paint(which, S):
    st = which.lower(); N = 2048; R = raster.load(which, N); own = R['face'] >= 0; z = np.load(P / f'work/{which}_mat.npz'); names = [str(x) for x in z['names']]; mat = z['mat']; ao = np.asarray(Image.open(P / f'work/{which}_ao.png').convert('L').resize((N, N), Image.LANCZOS), 'f4') / 255; nb = np.asarray(Image.open(P / f'work/{which}_normal.png').convert('RGB').resize((N, N), Image.LANCZOS), 'f4') / 127.5 - 1
    col = np.zeros((N, N, 3), 'f4'); orm = np.zeros((N, N, 3), 'f4'); X = R['pos'].astype(float)
    for i, n in enumerate(names):
        m = own & (mat == i)
        if not m.any(): continue
        p = X[m]; k = 1.
        if n == 'blade':                                   # dark blue-violet steel, the ground edges lighter, a dark hollow down the middle with light rims, scratches along the blade
            hw = np.interp(p[:, 1], [.064, .46, .86, .96, 1.045, 1.10, 1.20], [.0265, .0245, .0215, .0205, .0270, .0235, .001]); w = np.abs(p[:, 0]) / hw; base = np.array([.175, .178, .25]); fu = (1 - ss(.24, .32, w)) * (1 - ss(.94, 1.0, p[:, 1])); rim = np.exp(-((w - .36) / .06) ** 2) * (1 - ss(.94, 1.0, p[:, 1]))
            k = 1 + .10 * vol(p, (90, 9, 60), 1) + .06 * vol(p, (30, 4, 20), 2) + marks(p); k = k * (1 + .42 * ss(.74, .84, w)) * (1 - .46 * fu) * (1 + .22 * rim) * (1 - .30 * ss(.120, .070, p[:, 1])); o = (.85, .30, 0)
        elif n == 'guard': r_ = np.hypot(p[:, 0], p[:, 2]); base = np.array([.82, .60, .23]); k = (1 + .16 * vol(p, (110, 110, 110), 4) + .12 * vol(p, (380, 380, 380), 5)) * (.70 + .50 * ss(.012, .045, r_)); o = (.9, .28, 0)
        elif n == 'grip': base = np.array([.135, .125, .135]); a = np.arctan2(p[:, 2], p[:, 0]); k = (.66 + .6 * np.abs(np.sin((p[:, 1] * 330 + a) * .5))) * (1 + .2 * vol(p, (300, 300, 300), 6)); o = (.25, .58, 0)
        else: base = np.array([.07, .065, .062]); o = (.03, .95, 0)
        col[m] = base * np.clip(np.broadcast_to(k, len(p)), .35, 1.7)[:, None] * (1 - .55 * (1 - ao[m]))[:, None]; orm[m] = o; orm[m, 1] = np.clip(o[1] - .10 * (np.broadcast_to(k, len(p)) - 1), .15, 1)
    e = own & (ndimage.gaussian_filter(nb[..., 2], 1.) < .93); col[e] *= 1.12      # worn edges
    near = tuple(ndimage.distance_transform_edt(~own, return_distances=False, return_indices=True)); col = col[near]; orm = orm[near]; nb = nb[near]      # fill first: half covered texels of the small map must not mix with black
    q = np.load(P / f'work/frozen/geo_{which}.npz'); cov = coverage(q['uv'] * [1, -1] + [0, 1], S, S)
    for a, f, z_ in ((col, 'basecolor', S), (nb * .5 + .5, 'normal', 512), (orm, 'orm', 512 if S > 512 else 256)): im = np.stack([np.asarray(Image.fromarray(a[..., c].astype('f4')).resize((S, S), Image.BOX)) for c in range(3)], -1); im = pad((np.clip(im, 0, 1) * 255 + .5).astype('u1'), cov); Image.fromarray(im).resize((z_, z_), Image.LANCZOS).save(P / f'work/maps/m432_{st}_{f}.png')
    print(which, 'median', (np.median(col[own], 0) * 255).round())
def make(which, targets):
    st = which.lower(); q = np.load(P / f'work/frozen/geo_{which}.npz'); v = q['v'][q['f'].ravel()]; n = q['n'].reshape(-1, 3); n = n / np.linalg.norm(n, axis=1)[:, None]; uv = q['uv'].reshape(-1, 2) * [1, -1] + [0, 1]; key, inv = np.unique(np.c_[v.round(6), n.round(3), uv.round(6)], axis=0, return_inverse=True); V, N, U, F = key[:, :3], key[:, 3:6] / np.linalg.norm(key[:, 3:6], axis=1)[:, None], key[:, 6:], inv.reshape(-1, 3)
    def write(path, levels, maps=True, dummy=False):
        bn = bytearray(); bv, ac, ms = [], [], []
        def view(b): bn.extend(b'\0' * (-len(bn) % 4)); bv.append(dict(buffer=0, byteOffset=len(bn), byteLength=len(b))); bn.extend(b); return len(bv) - 1
        def acc(a, t, c='f4', mm=False):
            a = np.ascontiguousarray(a, c); d = dict(bufferView=view(a.tobytes()), componentType={'f4': 5126, 'u2': 5123, 'u1': 5121}[c], count=len(a), type=t)
            if mm: d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
            ac.append(d); return len(ac) - 1
        for l, f in enumerate(levels):
            v_, n_, u_, f = f if isinstance(f, tuple) else (V, N, U, f)
            u, i = np.unique(f, return_inverse=True); at = dict(POSITION=acc(v_[u], 'VEC3', mm=True), NORMAL=acc(n_[u], 'VEC3'), TEXCOORD_0=acc(u_[u], 'VEC2'))
            if dummy: at.update(JOINTS_0=acc(np.zeros((len(u), 4)), 'VEC4', 'u1'), WEIGHTS_0=acc(np.tile([1, 0, 0, 0], (len(u), 1)), 'VEC4'))
            p = dict(attributes=at, indices=acc(i.reshape(-1), 'SCALAR', 'u2'))
            if maps: p.update(material=0, extensions=dict(KHR_materials_variants=dict(mappings=[dict(material=k, variants=[k]) for k in range(3)])))
            ms.append(dict(name=which + (f'_LOD{l}' if l else ''), primitives=[p]))
        if len(levels) > 1: ms[0]['extras'] = dict(openyamm_lods=list(range(1, len(levels))))
        d = dict(asset=dict(version='2.0', generator='OpenYAMM mm8_m432_opus'), scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name=which, mesh=0)], meshes=ms, bufferViews=bv, accessors=ac)
        if dummy: d['animations'] = []
        if maps:
            im = [dict(bufferView=view((P / f'work/maps/m432_{st}_{x}.png').read_bytes()), mimeType='image/png', name=f'm432_{st}_{x}') for x in ('basecolor', 'orm', 'normal')]
            d.update(images=im, samplers=[dict(magFilter=9729, minFilter=9987, wrapS=33071, wrapT=33071)], textures=[dict(source=i, sampler=0) for i in range(3)], materials=[dict(name=f'Warrior{which}_{x}', doubleSided=False, normalTexture=dict(index=2), pbrMetallicRoughness=dict(metallicFactor=0, roughnessFactor=1, baseColorTexture=dict(index=0), metallicRoughnessTexture=dict(index=1)), extras=dict(openyamm_specular=1.0, openyamm_specular_mask=True)) for x in 'ABC'], extensionsUsed=['KHR_materials_variants'], extensions=dict(KHR_materials_variants=dict(variants=[dict(name=x) for x in TR])))
        bn.extend(b'\0' * (-len(bn) % 4)); d['buffers'] = [dict(byteLength=len(bn))]; j = json.dumps(d, separators=(',', ':')).encode(); j += b' ' * (-len(j) % 4); Path(path).write_bytes(struct.pack('<III', 0x46546C67, 2, 28 + len(j) + len(bn)) + struct.pack('<II', len(j), 0x4E4F534A) + j + struct.pack('<II', len(bn), 0x004E4942) + bn)
    if targets == 'hand':      # the light levels laid out by hand (2026-12-25): sword_far.py
        import sword_far; out = Path(os.environ.get('PROP_OUT', P / 'export')) / f'mm8_m432_{st}_opus.glb'; L = [F] + [sword_far.level(l, V, N, U, F) for l in (1, 2, 3)]; write(out, L); print(which, [len(f) if l == 0 else len(f[3]) for l, f in enumerate(L)], out); return
    w = np.ones(len(F)); c = V[F].mean(1); w[(c[:, 1] > .08) & (which == 'Sword')] = 8; w[(c[:, 1] < .08) & (c[:, 1] > .02) & (which == 'Sword')] = 30; w[(c[:, 1] < -.18) & (which == 'Sword')] = 6; z = np.zeros(len(F), bool); lk = c[:, 1] > 1.1 if which == 'Sword' else z      # the tip stays: without it the far blade loses a third of its length
    t_ = Path(os.environ.get('LOD_DIR', P / 'work/lod')) / st; np.savez(f'{t_}.npz', w=w, lock=lk, drop=z, free=z); write(f'{t_}.glb', [F], False, True)
    subprocess.run([sys.executable, '-W', 'ignore', '-B', str(P / 'scripts/qem.py'), f'{t_}.glb', which, f'{t_}_tris.npz', ','.join(map(str, targets)), '--weights', f'{t_}.npz', '--flip', '.1', '--wuv', '.1'], check=True); t = np.load(f'{t_}_tris.npz'); L = [F] + [t[f'tris_{x}'][:, 1:4] for x in targets]; out = Path(os.environ.get('PROP_OUT', P / 'export')) / f'mm8_m432_{st}_opus.glb'; write(out, L)
    side = lambda f, a: (lambda c: np.maximum(c[:, a], 0).sum() / 2)(np.cross(V[f][:, 1] - V[f][:, 0], V[f][:, 2] - V[f][:, 0]))
    for l, f in enumerate(L): print(which, f'LOD{l}', len(f), 'flat side %.3f, edge side %.3f' % (side(f, 2) / side(F, 2), side(f, 0) / side(F, 0)), 'normals against faces', int(((N[f].sum(1) * np.cross(V[f][:, 1] - V[f][:, 0], V[f][:, 2] - V[f][:, 0])).sum(1) <= 0).sum()), 'y', V[np.unique(f)][:, 1].min().round(3), V[np.unique(f)][:, 1].max().round(3))
    print(out, out.stat().st_size)
PT = json.loads(os.environ.get('PROP_SET', '{}'))      # PROP_SET={"Sword":[130,64,36],...} PROP_OUT=<folder>: other budgets from the maps as they are, for the reduction
if not PT: paint('Sword', 1024)
for k_, t_ in {**dict(Sword='hand'), **PT}.items(): make(k_, t_)
