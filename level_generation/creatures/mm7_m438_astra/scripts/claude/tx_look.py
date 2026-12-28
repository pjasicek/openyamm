"""tx_look.py <out.jpg> [tier] [clip frame] [set]: textured near model, read back from work/cand/painted, normal map, roughness and tier ramp; sun and sky roughly as in the viewer. Sets: full, close, legs, club."""
from strip import *
from pathlib import Path
from tx import raster, P as _P
import io
from scipy import ndimage
from scipy.spatial.transform import Rotation
GL = W / 'cand/painted'; AA = 2
def images(g): return [np.asarray(Image.open(io.BytesIO(g.b[(v := g.j['bufferViews'][i['bufferView']]).get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])).convert('RGB')).astype('f4') / 255 for i in g.j['images']]
dec = lambda c: np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4); enc = lambda c: np.where(c <= .0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - .055)
class Model:
    def __init__(s, clip, fr, tier='b', folder=GL, flip=False, lod=0):
        a, b = G('', Path(folder) / 'mm7_m438.glb'), G('', Path(folder) / 'mm7_m438_forearm_astra.glb'); t, M, Sw = mats(a, clip); M, Sw = M[fr], Sw[fr]; s.parts = []; k = 'abc'.index(tier)
        for g in (a, b):
            im = images(g); T = lambda x: im[g.j['textures'][x['index']]['source']]
            for p in g.j['meshes'][lod]['primitives']:
                at = p['attributes']; v = g.acc(at['POSITION']) @ C.T * 1000; n = g.acc(at['NORMAL']) @ C.T; m = g.j['materials'][p['material'] + (k if g is a else 0)]; f = g.acc(p['indices']).reshape(-1, 3).astype(int); uv = g.acc(at['TEXCOORD_0'])
                if g is a: wd = np.zeros((len(v), len(NAMES))); np.add.at(wd, (np.arange(len(v))[:, None], g.acc(at['JOINTS_0']).astype(int)), g.acc(at['WEIGHTS_0']).astype(float)); A = np.einsum('ij,jkl->ikl', wd, M)
                else: A = np.repeat(Sw[None], len(v), 0)
                v = np.einsum('ikl,il->ik', A[:, :3, :3], v) + A[:, :3, 3]; n = unit(np.einsum('ikl,il->ik', A[:, :3, :3], n)); base = dec(T(m['pbrMetallicRoughness']['baseColorTexture']))
                if g is a:
                    mk = T(m['extras']['openyamm_region_mask'])[..., 0]; mk = np.asarray(Image.fromarray((mk * 255).astype('u1')).resize(base.shape[1::-1], Image.BILINEAR)) / 255.; r = m['extras']['openyamm_region_ramps'][0]; l = base @ np.array([.2126, .7152, .0722]); x = np.linspace(*r['range'], 16); rc = np.array(r['colors']); q = np.stack([np.interp(l, x, rc[:, c]) for c in range(3)], -1); base = base * (1 - mk[..., None]) + q * mk[..., None]
                s.parts.append((v, n, f, uv, base, ((T(m['normalTexture']) if 'normalTexture' in m else np.tile([.5, .5, 1.], (4, 4, 1))) * 2 - 1) * ([1, -1, 1] if flip else [1, 1, 1]), T(m['pbrMetallicRoughness']['metallicRoughnessTexture'])))
    def shot(s, az, el, c, span, size=700, light=1.):
        N = size * AA; B = Rotation.from_euler('ZX', [az, el], degrees=True).as_matrix()[:, [0, 2, 1]]; im = np.full((N, N, 3), dec(np.array([.30, .34, .40]))); zb = np.zeros((N, N)); key, sky = unit(B @ np.array([-.45, .60, -.66])), np.array([0, 0, 1.])
        for v, n, f, uv, base, nm, orm in s.parts:
            q = (v - c) @ B; p = np.c_[(.5 + q[:, 0] / span) * N, (.5 - q[:, 1] / span) * N, q[:, 2] + 5000]; ids, bc, z = raster(p, f, N); y, x = np.nonzero((ids >= 0) & (z > zb)); zb[y, x] = z[y, x]; t = f[ids[y, x]]; b = bc[y, x].astype(float); u = np.einsum('ij,ijk->ik', b, uv[t]); nn = unit(np.einsum('ij,ijk->ik', b, n[t])); d = v[t][:, 1:] - v[t][:, :1]; e = uv[t][:, 1:] - uv[t][:, :1]; det = e[:, 0, 0] * e[:, 1, 1] - e[:, 0, 1] * e[:, 1, 0]; det = np.where(np.abs(det) < 1e-12, 1e-12, det); T = (d[:, 0] * e[:, 1, 1:2] - d[:, 1] * e[:, 0, 1:2]) / det[:, None]; Bt = -(d[:, 1] * e[:, 0, :1] - d[:, 0] * e[:, 1, :1]) / det[:, None]; T = unit(T - nn * (T * nn).sum(1)[:, None]); B2 = np.cross(nn, T); B2 *= np.sign((B2 * Bt).sum(1))[:, None]
            sm = lambda a: np.stack([ndimage.map_coordinates(a[..., c_], [u[:, 1] * a.shape[0] - .5, u[:, 0] * a.shape[1] - .5], order=1, mode='nearest') for c_ in range(a.shape[2])], -1)
            tn = sm(nm); nn = unit(T * tn[:, :1] + B2 * tn[:, 1:2] + nn * tn[:, 2:]); co = sm(base); o = sm(orm); l = np.maximum(nn @ key, 0); vw = -B[:, 2]; h = unit(key + vw); r2 = np.maximum(o[:, 1], .12) ** 2; sp = o[:, 0] * .10 * np.maximum(nn @ h, 0) ** (2 / r2 ** 2) * (1 / (r2 ** 2) + 2) / 8 * l; amb = .30 + .22 * (nn @ sky * .5 + .5); im[y, x] = light * (co * (l * 1.05 + amb)[:, None] + sp[:, None])
        return Image.fromarray((np.clip(enc(im.reshape(size, AA, size, AA, 3).mean((1, 3))), 0, 1) * 255).astype('u1'))
def views(kind):
    j = lambda n, d=(0, 0, 0): BIND['p'][NAMES.index(n)] * 1000 + d
    return dict(full=[(0, 0, None, (0, 0, 880), 1860), (-60, 0, None, (0, 0, 880), 1860), (180, 0, None, (0, 0, 880), 1860), (60, 0, None, (0, 0, 880), 1860)],
        close=[(-20, 0, 'Head', (0, 0, 70), 330), (35, 0, 'Head', (0, 0, 70), 330), (0, 0, None, (0, 0, 1280), 640), (-65, 0, None, (0, 0, 1180), 640), (180, 0, None, (0, 0, 1280), 700), (90, 0, 'L_Hand', (0, 0, 0), 520), (0, 0, 'Pelvis', (0, 0, 0), 520), (180, 0, 'Pelvis', (0, 0, -60), 520)],
        legs=[(0, 0, 'R_Calf', (0, 0, -150), 620), (-70, 0, 'R_Calf', (0, 0, -150), 620), (180, 0, 'R_Calf', (0, 0, -150), 620), (0, 0, 'L_Calf', (0, 0, -150), 640), (80, 0, 'L_Calf', (0, 0, -150), 640), (180, 0, 'L_Calf', (0, 0, -150), 640), (-30, -25, 'R_Foot', (0, -60, 0), 360), (20, -25, 'L_Foot', (0, -60, 0), 360)],
        club=[(0, 0, 'L_Hand', (0, -150, 0), 420), (-60, 0, 'L_Hand', (0, -160, 0), 640), (90, 0, 'L_Hand', (0, -60, 0), 640), (180, 0, 'L_Hand', (0, 0, 0), 420), (-20, 0, 'R_Forearm', (0, 0, -150), 420), (-90, 0, 'R_Forearm', (0, 0, -150), 420), (90, 0, 'L_Hand', (0, 0, 0), 260), (-60, 0, 'L_Hand', (0, 0, 0), 260)])[kind]
if __name__ == '__main__':
    a = sys.argv[1:] + [None] * 5; out, tier, clip, fr, kind = a[0], a[1] or 'b', a[2] or 'Standing', int(a[3] or 0), a[4] or 'full'; g = G('', GL / 'mm7_m438.glb'); _, M, _ = mats(g, clip); at = lambda n, d: (M[fr][NAMES.index(n)] @ np.r_[BIND['p'][NAMES.index(n)] * 1000, 1])[:3] + d; Md = Model(clip, fr, tier); V = views(kind); c = 4; z = 700 if len(V) > 4 else 800; im = Image.new('RGB', (c * z, -(-len(V) // c) * z)); [im.paste(Md.shot(az, el, np.array(d, float) if n is None else at(n, np.array(d, float)), sp, z), (i % c * z, i // c * z)) for i, (az, el, n, d, sp) in enumerate(V)]; im.save(out, quality=92)
