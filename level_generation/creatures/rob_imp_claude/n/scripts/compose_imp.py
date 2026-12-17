#!/usr/bin/env python3
"""Imp texture sets from the 4K Meshy paints on our uv_atlas layouts (after the Horned Demon's compose_hd.py;
TEXTURE_QUALITY_PASS.md). Run with the gltf venv python; paths are relative to n/.

--stage raw: body colour 4K -> 2K Lanczos once, head colour 4K -> 1K; ORM 1K = (AO, roughness >= 0.5, 0); every map
  padded into its gutters (gutter_fill.py runs again last). Then grade_basecolor.py (AO, fine detail damped).
--stage final, on the graded colour:
  - classes by colour: membrane (the bright orange wing skin), horn/claw (brown and olive-grey, low saturation),
    tooth (pale), eye (saturated yellow, head set), skin (the rest);
  - Maestro (rise_of_baa/native/xm1076) is the colour authority for hue and median value: skin dark crimson, the
    membrane orange-red, horns and claws brown. Texture polish (rob_POLISH, 2026-12-11, user: "this seems plain"):
    the richness is kept instead of smoothed out. Per class, the log luminance is gain x Meshy's ungraded paint
    (pebbled skin, veins, wrinkles, membrane veins) + a form band (blur 3 - blur 16) + the short and wide AO bakes +
    a cavity term (the divergence of Meshy's normal), re-centred on Maestro's median; the hue runs from a shadow
    through a mid to a highlight colour with that exposure (polish/rich.json holds every weight and colour; env
    RICH_JSON for trials). The normal map is Meshy's at full strength x meshy_gain plus a detail normal from the
    paint's high-passed luminance (r9 low-passed Meshy's and smoothed the scales out of the colour);
  - one tier (Imp A, one Maestro set): region mask R skin, G membrane, B horn/claw, ramps fitted on body and head
    texels together; the neck seam blended (head texels near the head/body boundary take the body paint);
  - material class maps (skin 1, membrane 3, claw/horn 4, tooth 5, eye 6).
Args: --stage raw|final"""
import json, os, sys, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
HERE = Path(__file__).resolve().parents[1]
CS = HERE.parents[1] / 'claude_shared'
T = HERE / 'textures'; D = np.load(HERE / 'work/uv_v4_uv.npz')
MESHY = HERE.parent / 'meshy'
STAGE = sys.argv[sys.argv.index('--stage') + 1]
head = D['head']; cz = D['cz']; zone = D['zone']
bf = np.nonzero(~head)[0]; hf = np.nonzero(head)[0]
SETS = (('imp', 'imp_retex_body_v1', bf, 'UV', 2048, 'imp_ao.png'), ('imp_head', 'imp_retex_head_v1', hf, 'HU', 1024, 'imp_head_ao.png'))
LUMA = np.array([0.2126, 0.7152, 0.0722])


def raster(uv, faces, size):
    im = Image.new('I', (size, size)); d = ImageDraw.Draw(im)
    for f in faces:
        d.polygon([(float(u * size), float((1 - w) * size)) for u, w in uv[f]], fill=int(f) + 1)
    return np.asarray(im).astype(np.int64)


def pad(img, cov):
    _, (iy, ix) = ndimage.distance_transform_edt(~cov, return_indices=True)
    return img[iy, ix]


def lin(s):
    return np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)


def srgb(l):
    l = np.clip(l, 0, 1)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)


def hsv_of(rgb):
    h = np.asarray(Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).convert('HSV')).astype(float)
    return h[..., 0] * 360 / 255, h[..., 1] / 255, h[..., 2] / 255


if STAGE == 'raw':
    for key, job, faces, uvk, csize, ao in SETS:
        fid = raster(D[uvk], faces, csize); cov = fid > 0
        fid1 = raster(D[uvk], faces, 1024); cov1 = fid1 > 0
        col = np.asarray(Image.open(MESHY / job / 'texture_urls_0_base_color.png').convert('RGB').resize((csize, csize), Image.LANCZOS))
        nrm = np.asarray(Image.open(MESHY / job / 'texture_urls_0_normal.png').convert('RGB').resize((1024, 1024), Image.LANCZOS))
        rgh = np.asarray(Image.open(MESHY / job / 'texture_urls_0_roughness.png').convert('L').resize((1024, 1024), Image.LANCZOS))
        Image.fromarray(pad(col, cov)).save(T / f'{key}_raw.png')
        Image.fromarray(pad(nrm, cov1)).save(T / f'{key}_normal_meshy_1k.png')
        aoi = np.asarray(Image.open(T / ao).convert('L').resize((1024, 1024), Image.LANCZOS))
        Image.merge('RGB', [Image.fromarray(pad(aoi, cov1)), Image.fromarray(pad(np.maximum(rgh, 128), cov1)),
                            Image.new('L', (1024, 1024), 0)]).save(T / f'{key}_metal_rough_1k.png')
        np.save(HERE / f'work/{key}_fid.npy', fid)
        aoc = T / f'{key}_ao_c.png'
        Image.open(T / ao).convert('L').resize((csize, csize), Image.LANCZOS).save(aoc)
        r = subprocess.run([sys.executable, str(CS / 'grade_basecolor.py'), '--ao', str(aoc), '--fine', '0.6', '--local', '0.3',
                            '--ao-strength', '0.5', '--contrast', '1.06', '--saturation', '1.0', str(T / f'{key}_raw.png')],
                           capture_output=True, text=True)
        print('RAW', key, 'atlas', round(float(cov.mean()) * 100, 1), (r.stdout + r.stderr).strip().splitlines()[-1][:120])
    sys.exit()
# ---------------- final
SKIN_RGB, MEMB_RGB, HORN_RGB = np.array([72, 20, 12]) / 255, np.array([124, 38, 14]) / 255, np.array([62, 44, 30]) / 255
SKIN_LUM, MEMB_LUM, HORN_LUM = 0.016, 0.034, 0.028
LEG_DARK = 0.7   # Maestro's legs are darker than his chest and arms
HEAD_Y = json.load(open(HERE / 'work/fit_v4.json'))['joints']['Bip01 Head']['world_blender'][1]
FACE_Y = D['co'][D['tri']][:, :, 1].mean(1)   # Blender: the imp faces -Y
FPART = D['fpart']
FACE_AX = np.abs(D['co'][D['tri']][:, :, 0].mean(1))   # distance from the midline
from scipy.spatial import cKDTree as _KD
_FC = D['co'][D['tri']].mean(1)
NEAR_WING = _KD(_FC[zone == 4]).query(_FC)[0] < 0.08    # faces at the wing roots (zone 0 next to wing-bone faces)
sets = {}
for key, job, faces, uvk, csize, ao in SETS:
    fid = np.load(HERE / f'work/{key}_fid.npy'); cov = fid > 0; f0 = np.where(cov, fid - 1, 0)
    rgb = np.asarray(Image.open(T / f'{key}_raw_graded.png').convert('RGB')).astype(float) / 255
    h, s, v = hsv_of(rgb)
    hue = np.where(h > 300, h - 360, h)
    sc = csize / 1024
    # membrane: the bright orange wing skin; on the torso and arms (zone 0 faces more than 8 cm from any wing-bone
    # face) the same orange is painted highlights and stays skin (it read as orange speckles and veins)
    memb = cov & (hue > 8) & (hue < 32) & (s > 0.45) & (v > 0.5) & (zone[f0] != 1) & (zone[f0] != 3) & \
        ~((zone[f0] == 0) & ~NEAR_WING[f0]) if key == 'imp' else np.zeros_like(cov)
    # horn and claw by colour only where horns and claws are (head, hands, feet, wing tips): on the torso, legs and
    # tail an olive-grey patch is a Meshy smear and stays skin. Mesh parts decide the loose pieces: part 5 is the
    # teeth, part 6 the dorsal crest spikes (horn, whatever Meshy painted on them; the paint had them pale beige).
    part = np.where(cov, FPART[f0], 0); zn = zone[f0]
    hornzone = (zn == 1) | (zn == 3) | (zn == 4) | (key == 'imp_head')
    horn = cov & hornzone & (((hue > 22) & (hue < 90) & (s < 0.55) & (s > 0.12) & (v > 0.15)) | ((s < 0.25) & (v < 0.55) & (v > 0.12)))
    front = FACE_Y[f0] < HEAD_Y - 0.02
    tooth = cov & (part == 5) & (s < 0.45) & (v > 0.4)
    horn |= cov & hornzone & (s < 0.3) & (v > 0.55) & ~tooth
    eye = cov & (hue > 40) & (hue < 75) & (s > 0.5) & (v > 0.45) & front if key == 'imp_head' else np.zeros_like(cov)
    memb = ndimage.binary_closing(ndimage.binary_opening(memb, iterations=2), iterations=3) & cov
    # dark holes in the wing skin (polish 2026-12-11): Meshy painted a few near-black blots into the membrane, which
    # read as tears (r9 had them as dark skin-ramp patches). Compact dark regions enclosed by membrane, not horn or
    # claw colour, become membrane; their paint is filled from the membrane round them below (thin veins stay).
    holes = np.zeros_like(memb)
    if memb.any():
        lum_g = lin(rgb) @ LUMA
        mmed = float(np.median(lum_g[memb]))
        hl, hn = ndimage.label(ndimage.binary_fill_holes(memb) & ~memb & cov & ~horn)
        for k, sl in enumerate(ndimage.find_objects(hl), 1):
            blob = hl[sl] == k
            area = int(blob.sum())
            if area < 2500 * sc * sc and area > 0.3 * blob.size and np.median(lum_g[sl][blob]) < 0.4 * mmed:
                holes[sl] |= blob
        # blots at a chart edge are not enclosed: listed by hand in rich.json (membrane_blots: u, v, radius, image
        # fractions, found with polish/scripts/debug_uv.sh); inside each disc the non-membrane pieces that hold
        # near-black paint become membrane, and so does a compact dark patch inside the membrane (thin veins are
        # opened away). The one under the wing tip (0.08, 0.28) is a fold the AO bake also sees as occluded.
        yy, xx = np.mgrid[0:csize, 0:csize] / csize
        for u, v, r in json.load(open(os.environ.get('RICH_JSON', HERE / 'polish/rich.json'))).get('membrane_blots', []):
            disc = ((xx - u) ** 2 + (yy - v) ** 2 < r * r) & cov & ~horn
            bl, bn = ndimage.label(disc & ~memb)
            darkest = np.unique(bl[disc & ~memb & (lum_g < 0.35 * mmed)])
            holes |= np.isin(bl, darkest[darkest > 0])
            inner = ndimage.binary_opening(disc & memb & (lum_g < 0.45 * mmed), iterations=max(1, int(3 * sc)))
            holes |= ndimage.binary_dilation(inner, iterations=max(1, int(2 * sc))) & disc
        memb |= holes
    horn = (ndimage.binary_opening(horn, iterations=1) | (cov & (part == 6))) & ~memb & ~tooth & ~eye
    mw = ndimage.gaussian_filter(memb.astype(float), 1.0 * sc)
    hw = ndimage.gaussian_filter(horn.astype(float), 0.6 * sc)
    prot = ndimage.gaussian_filter((tooth | eye).astype(float), 0.5 * sc)
    hw = np.clip(hw - prot, 0, 1); mw = np.clip(mw - hw - prot, 0, 1)
    sk = np.clip(1 - mw - hw - prot, 0, 1)
    L = lin(rgb); lum = L @ LUMA
    leg = ndimage.gaussian_filter(((zone[f0] == 1) & cov).astype(float), 6 * sc)
    sets[key] = dict(rgb=rgb, L=L, lum=lum, mw=mw, hw=hw, sk=sk, prot=prot, cov=cov, size=csize, f0=f0, leg=leg,
                     holes=holes, eye=eye, tooth=tooth, s=s)
# per-class medians over body + head -> scale toward Maestro's targets
def med(wk):
    return float(np.median(np.concatenate([s_['lum'][(s_[wk] > 0.9) & s_['cov']] for s_ in sets.values()])))
meds = {'sk': med('sk'), 'mw': med('mw'), 'hw': med('hw')}
print('MEDIANS paint', {k: round(v, 4) for k, v in meds.items()})
# ---- colour (texture polish 2026-12-11, rob_POLISH; r9 kept in work/before_polish/compose_imp_r9.py). r9 smoothed
# the pebbles and veins out of the skin and compressed the rest (gamma 0.45), which read as flat dark-red plastic.
# Now each class keeps the 4K paint's full detail (raw, ungraded), adds form contrast, the short and the wide AO bakes
# and a cavity term from Meshy's normal map, all in stops around the class median; the median itself goes to Maestro's
# value (xm1076), and the hue runs from his crimson shadows to his orange-red highlights (hue_by_lum.py: 4 deg at
# p10, 8 at p70, 13-21 at p90+), with a little of the paint's own hue left in.
RICH = json.load(open(os.environ.get('RICH_JSON', HERE / 'polish/rich.json')))
P = RICH['classes']


def chroma_of(c):
    c = lin(np.array(c, float) / 255)
    return c / (c @ LUMA)


def shade_terms(key, csize):
    sc = csize / 1024

    def ao_img(path, sig):
        a = np.asarray(Image.open(path).convert('L').resize((csize, csize), Image.LANCZOS)).astype(float) / 255
        empty = a <= 0.003
        if empty.any():
            _, (iy, ix) = ndimage.distance_transform_edt(empty, return_indices=True); a = a[iy, ix]
        return np.clip(ndimage.gaussian_filter(a, sig * sc), 0.05, 1)
    ao_s = ao_img(T / ('imp_ao.png' if key == 'imp' else 'imp_head_ao.png'), 1.0)
    ao_w = ao_img(HERE / RICH['ao_wide'][key], 2.0)
    # cavity: divergence of Meshy's normal xy (+x along u, +y up the image), convex > 0, concave < 0, per scale
    # normalised by its 95th percentile inside the islands
    sys.path.insert(0, str(HERE.parents[3] / 'tools'))
    import normal_map_convention as NMC
    nm = np.asarray(Image.open(MESHY / dict(SETS_BY_KEY)[key] / 'texture_urls_0_normal.png').convert('RGB')
                    .resize((csize, csize), Image.LANCZOS))
    n = nm.astype(float) / 127.5 - 1
    if NMC.measure(nm) < 0: n[..., 1] *= -1
    cov = np.load(HERE / f'work/{key}_fid.npy') > 0
    cav = np.zeros((csize, csize))
    for sig, wt in ((1.5, 0.5), (4.0, 0.5)):
        nx = ndimage.gaussian_filter(n[..., 0], sig * sc); ny = ndimage.gaussian_filter(n[..., 1], sig * sc)
        d = np.gradient(nx, axis=1) - np.gradient(ny, axis=0)
        cav += wt * np.clip(d / np.percentile(np.abs(d[cov]), 95), -1.5, 1.5)
    return ao_s, ao_w, cav


SETS_BY_KEY = [(k, j) for k, j, *_ in SETS]
for key, s_ in sets.items():
    raw = np.asarray(Image.open(T / f'{key}_raw.png').convert('RGB')).astype(float) / 255
    s_['Lraw'] = lin(raw)
    sc = s_['size'] / 1024
    s_['ao_s'], s_['ao_w'], s_['cav'] = shade_terms(key, s_['size'])
    if s_['holes'].any():           # the membrane's dark blots: paint and shade terms filled from the membrane round
        hd = ndimage.binary_dilation(s_['holes'], iterations=max(1, int(2 * sc)))
        src = (s_['mw'] > 0.9) & ~hd
        wsum = np.maximum(ndimage.gaussian_filter(src.astype(float), 6 * sc), 1e-4)

        def fill_(a):
            return np.where(hd, ndimage.gaussian_filter(a * src, 6 * sc) / wsum, a)
        # texture for the smooth fill: the paint's detail (ratio to its own 6-texel blur) copied from the nearest
        # offset at which the whole blot lands on clean membrane
        lum0 = s_['Lraw'] @ LUMA
        det = np.ones_like(lum0)
        ratio = np.clip(lum0 / np.maximum(ndimage.gaussian_filter(lum0, 6 * sc), 1e-5), 0.2, 4)
        hl_, hn_ = ndimage.label(hd)
        H_ = hd.shape[0]
        for k, sl in enumerate(ndimage.find_objects(hl_), 1):
            ys, xs = np.nonzero(hl_[sl] == k); ys = ys + sl[0].start; xs = xs + sl[1].start
            best, bcov = None, 0.0
            for rad in range(int(8 * sc), int(200 * sc), max(1, int(4 * sc))):
                for ang in np.linspace(0, 2 * np.pi, 32, endpoint=False):
                    dy, dx = int(round(rad * np.sin(ang))), int(round(rad * np.cos(ang)))
                    ty, tx = np.clip(ys + dy, 0, H_ - 1), np.clip(xs + dx, 0, H_ - 1)
                    c_ = src[ty, tx].mean()
                    if c_ > bcov + 0.02:
                        best, bcov = (dy, dx), c_
                if bcov > 0.95:
                    break
            if best:
                ty, tx = np.clip(ys + best[0], 0, H_ - 1), np.clip(xs + best[1], 0, H_ - 1)
                det[ys, xs] = np.where(src[ty, tx], ratio[ty, tx], 1)
                print('HOLE', key, k, len(ys), 'texels, detail from offset', best, 'cover %.2f' % bcov)
        s_['Lraw'] = np.stack([fill_(s_['Lraw'][..., c]) * np.where(hd, det, 1) for c in range(3)], -1)
        s_['ao_s'], s_['ao_w'], s_['cav'] = fill_(s_['ao_s']), fill_(s_['ao_w']), fill_(s_['cav'])
        print('HOLES', key, int(s_['holes'].sum()), 'texels filled')
    s_['lumraw'] = s_['Lraw'] @ LUMA
    lr = np.log2(np.maximum(s_['lumraw'], 1e-5))
    form = ndimage.gaussian_filter(lr, 3 * sc) - ndimage.gaussian_filter(lr, 16 * sc)
    for wk in ('sk', 'mw', 'hw'):
        p = P[wk]
        s_['x_' + wk] = (p['gain'] * lr + p['form'] * form + p['ao'] * np.log2(s_['ao_s']) + p['ao_wide'] * np.log2(s_['ao_w'])
                         + p['cav'] * s_['cav'])
x_med = {wk: float(np.median(np.concatenate([s_['x_' + wk][(s_[wk] > 0.9) & s_['cov']] for s_ in sets.values()])))
         for wk in ('sk', 'mw', 'hw')}
for key, s_ in sets.items():
    out = s_['L'].copy()
    paint_chroma = s_['Lraw'] / np.maximum(s_['lumraw'][..., None], 1e-5)
    for wk, tgt in (('sk', SKIN_LUM), ('mw', MEMB_LUM), ('hw', HORN_LUM)):
        p = P[wk]
        x = np.clip(s_['x_' + wk] - x_med[wk], -5, 3)
        newlum = tgt * 2.0 ** (x + p.get('exposure', 0.0))     # exposure: stops off Maestro's median (rendered shading)
        if wk == 'sk':
            newlum = newlum * (1 - (1 - LEG_DARK) * s_['leg'])
        t = np.clip(0.5 + x / (2 * p['span']), 0, 1)[..., None]
        sh, md, hi = chroma_of(p['shadow']), chroma_of(p['mid']), chroma_of(p['high'])
        ramp = np.where(t < 0.5, sh + (md - sh) * (2 * t), md + (hi - md) * (2 * t - 1))
        chroma = paint_chroma * p['paint'] + ramp * (1 - p['paint'])
        col = chroma * newlum[..., None]
        w = s_[wk][..., None]
        out = out * (1 - w) + col * w
    s_['final'] = srgb(out)
print('RICH x medians', {k: round(v, 3) for k, v in x_med.items()})
# ---- neck seam: head texels within FEATHER m of the head/body boundary take the body paint at the same point
FEATHER = 0.05
from scipy.spatial import cKDTree
tri = D['tri']; co = D['co']
edges = {}
for f, t in enumerate(tri):
    for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
        edges.setdefault((min(a, b), max(a, b)), []).append(f)
seam = np.array([(co[a] + co[b]) / 2 for (a, b), fs in edges.items() if len(fs) == 2 and head[fs[0]] != head[fs[1]]])
kd = cKDTree(seam)
hs = sets['imp_head']; bs = sets['imp']; S = hs['size']; SB = bs['size']
blend = np.zeros((S, S)); bcol = np.zeros((S, S, 3))
for f in hf:
    q = D['HU'][f] * S; q[:, 1] = S - q[:, 1]
    x0, y0 = np.floor(q.min(0)).astype(int); x1, y1 = np.ceil(q.max(0)).astype(int)
    xs, ys = np.meshgrid(np.arange(max(x0, 0), min(x1 + 1, S)), np.arange(max(y0, 0), min(y1 + 1, S)))
    pc = np.stack([xs.ravel() + 0.5, ys.ravel() + 0.5], 1)
    Tm = np.array([q[1] - q[0], q[2] - q[0]]).T
    if abs(np.linalg.det(Tm)) < 1e-9: continue
    l12 = np.linalg.solve(Tm, (pc - q[0]).T).T; bary = np.c_[1 - l12.sum(1), l12]
    ok = (bary > -0.02).all(1)
    if not ok.any(): continue
    bary = bary[ok]; px, py = xs.ravel()[ok], ys.ravel()[ok]
    d, _ = kd.query(bary @ co[tri[f]])
    w = 1 - np.clip(d / FEATHER, 0, 1); w = w * w * (3 - 2 * w)
    buv = bary @ D['UV'][f]
    bx = np.clip((buv[:, 0] * SB).astype(int), 0, SB - 1); by = np.clip(((1 - buv[:, 1]) * SB).astype(int), 0, SB - 1)
    upd = w > blend[py, px]
    blend[py[upd], px[upd]] = w[upd]; bcol[py[upd], px[upd]] = bs['final'][by[upd], bx[upd]]
hs['final'] = hs['final'] * (1 - blend[..., None]) + bcol * blend[..., None]
print('SEAM', len(seam), 'edges; head texels blended', int((blend > 0.01).sum()))
# ---- normals (texture polish): Meshy's at full detail, glTF convention, its weak relief lifted (p90 tilt 0.045, the
# creature cook's lift for world models is x3), plus the paint's own fine relief (pebbles, veins, wrinkles) as a
# detail normal from the high-passed log luminance (dark = low), blended whiteout-style; eyes and teeth get no detail
sys.path.insert(0, str(HERE.parents[3] / 'tools'))
import normal_map_convention as NMC
NP = RICH['normal']
for key, s_ in sets.items():
    src = np.asarray(Image.open(T / f'{key}_normal_meshy_1k.png').convert('RGB'))
    corr = float(NMC.measure(src))
    n = src.astype(float) / 127.5 - 1
    if corr < 0: n[..., 1] *= -1
    cov1 = np.asarray(Image.fromarray(s_['cov'].astype(np.uint8) * 255).resize((1024, 1024), Image.NEAREST)) > 0
    lum1 = np.asarray(Image.fromarray(s_['lumraw'].astype(np.float32)).resize((1024, 1024), Image.BOX)).astype(float)
    hgt = np.log2(np.maximum(lum1, 1e-5))
    hgt = hgt - ndimage.gaussian_filter(hgt, NP['detail_sigma'])
    keep = 1 - np.asarray(Image.fromarray(s_['prot'].astype(np.float32)).resize((1024, 1024), Image.BOX)).astype(float)
    hgt = ndimage.gaussian_filter(hgt, 0.6) * np.clip(keep, 0, 1)
    du = np.gradient(hgt, axis=1); dv = -np.gradient(hgt, axis=0)      # v runs up the image
    xy = n[..., :2] * NP['meshy_gain'] + np.stack([-du, -dv], -1) * NP['detail_gain']
    z = np.maximum(n[..., 2], 0.2)
    nn = np.concatenate([xy, z[..., None]], -1)
    nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
    enc = np.clip((nn + 1) * 127.5, 0, 255).round().astype(np.uint8)
    Image.fromarray(pad(enc, cov1)).save(T / f'{key}_normal_1k.png')
    tilt = np.hypot(nn[..., 0], nn[..., 1])[ndimage.binary_erosion(cov1, iterations=2)]
    print('NORMAL', key, 'Meshy convention %.2f (%s), meshy x%.1f + paint detail x%.1f; tilt p50 %.3f p90 %.3f; out %.2f' % (
        corr, 'flipped' if corr < 0 else 'kept', NP['meshy_gain'], NP['detail_gain'], np.median(tilt),
        np.percentile(tilt, 90), NMC.measure(enc)))
# ---- material classes (CLAUDE_CREATURE_TEXTURES.md): skin 1, membrane 3, claw/horn 4, tooth 5, eye 6
for key, s_ in sets.items():
    cov = s_['cov']
    lab = np.where(cov, 1, 0).astype(np.uint8)
    lab[cov & (s_['mw'] > 0.5)] = 3; lab[cov & (s_['hw'] > 0.5)] = 4; lab[s_['tooth']] = 5; lab[s_['eye']] = 6
    Image.fromarray(lab).resize((1024, 1024), Image.NEAREST).save(T / f'{key}_material_classes.png')
    print('CLASSES', key, {int(k): round(float((lab[cov] == k).mean()) * 100, 1) for k in np.unique(lab[cov])})
# ---- region mask + ramps (one tier)
sys.path.insert(0, str(CS))
import region_variants as RV
cat = lambda arrs: np.concatenate([a.reshape(-1, *a.shape[2:]) for a in arrs])[:, None]
base = cat([s_['final'] for s_ in sets.values()])
looks = {'imp_a': base}
ramps = {'imp_a': []}
names = ('skin', 'membrane', 'horn')
for wk in ('sk', 'mw', 'hw'):
    fit, err = RV.fit_ramps(base, looks, cat([s_[wk] * s_['cov'] for s_ in sets.values()]))
    ramps['imp_a'].append(fit['imp_a'])
    print('FIT', wk, json.dumps(err)[:160])
mats = []
for key, bname, prefix in (('imp', 'Imp_A', 'Imp'), ('imp_head', 'ImpHead_A', 'ImpHead')):
    s_ = sets[key]
    ms = [np.asarray(Image.fromarray((np.clip(pad(s_[wk] * s_['cov'], s_['cov']), 0, 1) * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)) / 255.0
          for wk in ('sk', 'mw', 'hw')]
    RV.write_mask(ms, T / f'{key}_region_mask.png', size=1024)
    Image.fromarray((pad(np.clip(s_['final'], 0, 1), s_['cov']) * 255).round().astype(np.uint8)).save(T / f'{key}_basecolor.png')
    mats.append(dict(base=bname, prefix=prefix, mask=f'{key}_region_mask.png', regions=list(names), ramps=ramps))
    print('FINAL', key, 'mask cover %', [round(float((m > 0.5).mean()) * 100, 1) for m in ms])
json.dump(dict(variants=['imp_a'], materials=mats, note='one tier: Imp A = the graded paint toward Maestro xm1076'),
          open(T / 'imp_ramps.json', 'w'), indent=1)
print('DONE')
