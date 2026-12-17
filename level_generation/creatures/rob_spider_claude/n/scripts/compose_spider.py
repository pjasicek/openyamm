#!/usr/bin/env python3
"""Spider texture set from the 4K Meshy paint on our uv_atlas layout (after rob_imp_claude/n/scripts/compose_imp.py;
TEXTURE_QUALITY_PASS.md). Run with the gltf venv python.

--stage raw: colour 4K -> 2K Lanczos once; normal 1K; ORM 1K = (AO, roughness, 0), every map padded into its gutters;
  then grade_basecolor.py (AO, fine detail kept: --fine 1.0 since the 2026-12-11 polish, r5 damped it at 0.6). Also a
  per-texel rest position / normal / part raster (npz).
--stage final, on the graded colour:
  - classes by colour inside each mesh part: cream (warm, light, low saturation), purple (abdomen pattern), black
    chitin (the rest); fangs keep their paint;
  - Maestro's xm1202 frames are the colour authority (maestro_spider.py): cream toward his golden tan, purple toward
    his near-black violet, black toward his blue-black. Each class's broad form takes the value gamma; the detail above
    it is kept whole (polish, 2026-12-11: r5 blurred it away, fine detail 0.64 of the paint's, now about 1.4); only the
    tops of the masters' baked gloss streaks on the black legs are compressed, and drawn as lower roughness in the ORM
    instead (the engine draws the gloss); the tarsi's cream specks are filled from the chitin round them;
  - normal: Meshy's at full detail (r5 low-passed it);
  - tiers (TIERS.md): A (xm1202, the masters' look) = the base, no ramps; B (xm1203: plain glossy black legs, dark
    grey-black cephalothorax, matte charcoal abdomen, a small dull red mark under the rear of the abdomen) = ramps;
    C (xm1204: black legs and cephalothorax, shaggy grey-black hair on the abdomen) = ramps on its own base colour,
    which is A's with the abdomen replaced by procedural combed hair (the pattern ramps cannot draw);
    region mask R legs, G cephalothorax + palps + fangs, B abdomen, A the B-tier underside mark;
  - material classes: legs and cephalothorax chitin (claw 4), abdomen 1, fangs tooth 5.
Args: --stage raw|final"""
import json, sys, subprocess
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = Path(__file__).resolve().parents[1]
CS = HERE.parents[1] / 'claude_shared'
T = HERE / 'textures'; W = HERE / 'work'
D = np.load(W / 'uv_v1_uv.npz')
JOB = HERE.parent / 'meshy' / 'spider_retex_v1'
STAGE = sys.argv[sys.argv.index('--stage') + 1]
LUMA = np.array([0.2126, 0.7152, 0.0722])
S = 2048
STREAK_GLOSS = 40          # roughness (8-bit) taken off where a gloss streak's top was compressed (polish)


def lin(s):
    return np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)


def srgb(l):
    l = np.clip(l, 0, 1)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)


def pad(img, cov):
    _, (iy, ix) = ndimage.distance_transform_edt(~cov, return_indices=True)
    return img[iy, ix]


def hsv_of(rgb):
    h = np.asarray(Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).convert('HSV')).astype(float)
    return h[..., 0] * 360 / 255, h[..., 1] / 255, h[..., 2] / 255


def texel_raster(size):
    """Per texel: face id + 1 (0 = empty), rest position and normal (barycentric)."""
    fid = np.zeros((size, size), np.int64); pos = np.zeros((size, size, 3)); nrm = np.zeros((size, size, 3))
    UV, tri, co, nv = D['UV'], D['tri'], D['co'], D['nv']
    for f in range(len(tri)):
        q = UV[f] * size; q = np.c_[q[:, 0], size - q[:, 1]]
        x0, y0 = np.floor(q.min(0)).astype(int); x1, y1 = np.ceil(q.max(0)).astype(int)
        xs, ys = np.meshgrid(np.arange(max(x0, 0), min(x1 + 1, size)), np.arange(max(y0, 0), min(y1 + 1, size)))
        pc = np.stack([xs.ravel() + 0.5, ys.ravel() + 0.5], 1)
        Tm = np.array([q[1] - q[0], q[2] - q[0]]).T
        if abs(np.linalg.det(Tm)) < 1e-12:
            continue
        l12 = np.linalg.solve(Tm, (pc - q[0]).T).T; bary = np.c_[1 - l12.sum(1), l12]
        ok = (bary > -1e-6).all(1)
        if not ok.any():
            continue
        b = bary[ok]; px, py = xs.ravel()[ok], ys.ravel()[ok]
        fid[py, px] = f + 1; pos[py, px] = b @ co[tri[f]]; nrm[py, px] = b @ nv[tri[f]]
    return fid, pos, nrm


if STAGE == 'raw':
    fid, pos, nrm = texel_raster(S)
    cov = fid > 0
    np.savez_compressed(W / 'texels_2k.npz', fid=fid, pos=pos.astype(np.float32), nrm=nrm.astype(np.float32))
    cov1 = np.asarray(Image.fromarray(cov.astype(np.uint8) * 255).resize((1024, 1024), Image.NEAREST)) > 0
    col = np.asarray(Image.open(JOB / 'texture_urls_0_base_color.png').convert('RGB').resize((S, S), Image.LANCZOS))
    nmap = np.asarray(Image.open(JOB / 'texture_urls_0_normal.png').convert('RGB').resize((1024, 1024), Image.LANCZOS))
    rgh = np.asarray(Image.open(JOB / 'texture_urls_0_roughness.png').convert('L').resize((1024, 1024), Image.LANCZOS))
    Image.fromarray(pad(col, cov)).save(T / 'spider_raw.png')
    Image.fromarray(pad(nmap, cov1)).save(T / 'spider_normal_meshy_1k.png')
    aoi = np.asarray(Image.open(T / 'spider_ao.png').convert('L').resize((1024, 1024), Image.LANCZOS))
    Image.merge('RGB', [Image.fromarray(pad(aoi, cov1)), Image.fromarray(pad(np.maximum(rgh, 100), cov1)),
                        Image.new('L', (1024, 1024), 0)]).save(T / 'spider_metal_rough_1k.png')
    r = subprocess.run([sys.executable, str(CS / 'grade_basecolor.py'), '--ao', str(T / 'spider_ao.png'), '--fine', '1.0',
                        '--local', '0.3', '--ao-strength', '0.5', '--contrast', '1.06', '--saturation', '1.0',
                        str(T / 'spider_raw.png')], capture_output=True, text=True)
    print('RAW atlas', round(float(cov.mean()) * 100, 1), (r.stdout + r.stderr).strip().splitlines()[-1][:160])
    sys.exit()

# ---------------- final
X = np.load(W / 'texels_2k.npz'); fid = X['fid']; pos = X['pos'].astype(float); nrm = X['nrm'].astype(float)
cov = fid > 0; f0 = np.where(cov, fid - 1, 0)
part = np.where(cov, D['part'][f0], -1); seg = np.where(cov, D['seg'][f0], 0)
rgb = np.asarray(Image.open(T / 'spider_raw_graded.png').convert('RGB')).astype(float) / 255
h, s, v = hsv_of(rgb)
L = lin(rgb); lum = L @ LUMA
sc = S / 1024
cream = cov & (v > 0.42) & (s < 0.6) & (h > 20) & (h < 80) & (part != 3)
purple = cov & (part == 2) & (((h > 250) | (h < 10)) & (s > 0.18)) & ~cream
cream = ndimage.binary_opening(cream, iterations=1)
speck = ndimage.binary_dilation(cream & (part == 0) & (seg == 3), iterations=4)   # Meshy's cream specks on the tarsi
cream &= ~((part == 0) & (seg == 3))     # (the masters' tarsi are black)
# the near-black gaps between the abdomen's plates are dark purple in the paint (r5's soft class shares bled purple
# into them; kept whole they read black): gaps inside the purple-and-cream pattern join the purple class
purple |= cov & (part == 2) & ~cream & ndimage.binary_closing(purple | cream, iterations=int(4 * sc))
black = cov & ~cream & ~purple & (part != 3)
# Maestro targets (xm1202 medians x ~1.4 for the sprites' baked shading); hue from his medians
# Texture polish (rob_POLISH, 2026-12-11, coordinator: "fine at least 1.0, normal not low-passed, gloss streaks tamed
# by roughness instead of blur"): the class's broad form (log luminance low-passed at sig) keeps r5's value gamma;
# the detail above it (pebbles, ridges, scratches) is kept whole, except that the bright tops of the masters' baked
# gloss streaks (detail above KNEE stops) are compressed (slope KNEE_SLOPE) and drawn as lower roughness instead.
# r5 blurred each class (soft share at sig) and applied the gamma to everything: fine detail 0.64 of the paint's.
# (rgb target, median target, sig texels at 1K, form gamma, knee stops, knee slope)
TGT = {'cream': (np.array([181, 155, 102]) / 255, 0.40, 3.0, 0.7, 9.0, 1.0),
       'purple': (np.array([60, 26, 72]) / 255, 0.016, 2.0, 0.8, 9.0, 1.0),
       'black': (np.array([20, 21, 25]) / 255, 0.011, 4.0, 0.55, 0.6, 0.4)}
masks = {'cream': cream, 'purple': purple, 'black': black}
out = L.copy()
report = {}
streak = np.zeros_like(lum)
for k, (rgbt, tgt, sig, gam, knee, slope) in TGT.items():
    m = masks[k]
    med = float(np.median(lum[m]))
    x = np.log2(np.clip(lum / max(med, 1e-5), 0.02, 8))
    if k == 'black':        # the tarsi's cream specks: filled from the black chitin round them
        keep_ = m & ~speck
        x = np.where(speck, ndimage.gaussian_filter(x * keep_, 3 * sc) /
                     np.maximum(ndimage.gaussian_filter(keep_.astype(float), 3 * sc), 1e-4), x)
    xl = ndimage.gaussian_filter(x, sig * sc)
    xh = x - xl
    over = np.maximum(xh - knee, 0)
    xh = xh - over * (1 - slope)
    if k == 'purple':       # the near-black gaps between the plates: lifted toward the purple (half above 1 stop)
        xh = xh + np.maximum(-xh - 1.0, 0) * 0.5
    streak = np.where(m, np.clip(over / 0.8, 0, 1), streak)
    newlum = tgt * 2.0 ** np.clip(gam * xl + xh, -5, 2.5)
    hue = lin(rgbt) / (lin(rgbt) @ LUMA)
    chroma = L / np.maximum(lum[..., None], 1e-5)
    chroma = chroma * 0.3 + hue * 0.7
    col = chroma * newlum[..., None]
    # blend weight normalised by the chart coverage, so chart borders keep full weight (no light seams)
    w = (ndimage.gaussian_filter(m.astype(float), 0.7 * sc) / np.maximum(ndimage.gaussian_filter(cov.astype(float), 0.7 * sc), 1e-3))[..., None] * cov[..., None]
    out = out * (1 - w) + col * w
    report[k] = {'share_%': round(float(m[cov].mean()) * 100, 1), 'paint_median_lum': round(med, 4), 'target': tgt,
                 'streak_%': round(float((streak[m] > 0.05).mean()) * 100, 1)}
final = srgb(out)
print('CLASSES', json.dumps(report))
# ORM 1K (AO, roughness, 0) as the raw stage writes it, with the compressed gloss streaks glossier (material_classes_to_orm
# keeps the old roughness's fine variation inside each class)
cov1s = np.asarray(Image.fromarray(cov.astype(np.uint8) * 255).resize((1024, 1024), Image.NEAREST)) > 0
rgh = np.asarray(Image.open(JOB / 'texture_urls_0_roughness.png').convert('L').resize((1024, 1024), Image.LANCZOS)).astype(float)
st1 = np.asarray(Image.fromarray((streak * 255).astype(np.uint8)).resize((1024, 1024), Image.BOX)).astype(float) / 255
rgh = np.clip(np.maximum(rgh, 100) - STREAK_GLOSS * st1, 0, 255).round().astype(np.uint8)
aoi = np.asarray(Image.open(T / 'spider_ao.png').convert('L').resize((1024, 1024), Image.LANCZOS))
Image.merge('RGB', [Image.fromarray(pad(aoi, cov1s)), Image.fromarray(pad(rgh, cov1s)),
                    Image.new('L', (1024, 1024), 0)]).save(T / 'spider_metal_rough_1k.png')

# ---- region mask: R legs, G cephalothorax + palps + fangs, B abdomen, A underside mark (B tier)
abd = part == 2
ap = pos[abd]
ac = ap.mean(0)
span_y = (ap[:, 1].min(), ap[:, 1].max()); zr = (ap[:, 2].min(), ap[:, 2].max())
# the mark: the rear half of the underside, up the lower flanks (seen from the side and from below, Maestro
# xm1203 view 1); small-mesh units (the big variant scales it with the abdomen)
MARK_C = np.array([0.0, ac[1] + 0.45 * (span_y[1] - ac[1]), zr[0] + 0.12 * (zr[1] - zr[0])])
d = np.linalg.norm((pos - MARK_C) * np.array([0.85, 0.6, 1.1]), axis=-1)
mark = abd & (d < 0.05) & (nrm[..., 2] < 0.15)
markw = np.clip(1 - (d - 0.042) / 0.014, 0, 1) * abd * np.clip((0.05 - nrm[..., 2]) / 0.2, 0, 1)
regions = [(part == 0).astype(float), ((part == 1) | (part == 3)).astype(float), abd, markw]   # the mark mixes over the abdomen ramp (shader mixes channels in order)
# parts are whole pieces (their own charts): hard region edges, padded into the gutters; only the mark is soft
regions = [pad(r * cov, cov) for r in regions]
print('MARK texels', int(mark.sum()), 'centre', MARK_C.round(3).tolist())

# ---- C base: A with the abdomen replaced by combed hair (luminance pattern; C's ramp colours it)
rng = np.random.default_rng(1204)
HU, HV = 2048, 1024        # hair noise: u around the abdomen (periodic), v along it (front -> rear)
noise = rng.standard_normal((HV, HU))
fy = np.fft.fftfreq(HV)[:, None]; fx = np.fft.fftfreq(HU)[None, :]
strands = np.real(np.fft.ifft2(np.fft.fft2(noise) * np.exp(-2 * np.pi ** 2 * ((fx * 2.0) ** 2 + (fy * 16.0) ** 2))))
clumps = np.real(np.fft.ifft2(np.fft.fft2(rng.standard_normal((HV, HU))) * np.exp(-2 * np.pi ** 2 * ((fx * 10) ** 2 + (fy * 30) ** 2))))
strands = (strands - strands.mean()) / strands.std(); clumps = (clumps - clumps.mean()) / clumps.std()
hair = np.clip(0.5 + 0.32 * strands + 0.16 * clumps, 0, 1) ** 1.6
axis_c = np.array([0.0, ac[1], (zr[0] + zr[1]) / 2])
theta = np.arctan2(pos[..., 0] - axis_c[0], pos[..., 2] - axis_c[2])         # around the Y axis
uu = ((theta + np.pi) / (2 * np.pi) * HU).astype(int) % HU
vv = np.clip((pos[..., 1] - span_y[0]) / (span_y[1] - span_y[0]) * (HV - 1), 0, HV - 1).astype(int)
hair_t = hair[vv, uu]
# the mapping pinches at the spinnerets (the axis end): fade the strands to their mean within 3 cm of the axis
rad = np.hypot(pos[..., 0] - axis_c[0], pos[..., 2] - axis_c[2])
hair_t = hair.mean() + (hair_t - hair.mean()) * np.clip((rad - 0.01) / 0.04, 0, 1)
# shading: lighter tips toward the top and rear, darker underneath (Maestro's xm1204 sheen)
top = np.clip((pos[..., 2] - zr[0]) / (zr[1] - zr[0]), 0, 1)
# silver sheen: a broad band where the hair faces up and back (Maestro xm1204's light combed crest)
sheen = np.clip(nrm[..., 2] * 0.8 + nrm[..., 1] * 0.3, 0, 1) ** 2
hair_lum = (0.01 + 0.10 * hair_t) * (0.5 + 0.5 * top) * (1.0 + 1.2 * sheen)
ao = np.asarray(Image.open(T / 'spider_ao.png').convert('L')).astype(float) / 255
hair_lum *= 0.6 + 0.4 * ao
wa = abd.astype(float)
grey = np.repeat(hair_lum[..., None], 3, -1)
final_c = srgb(lin(final) * (1 - wa[..., None]) + grey * wa[..., None])

# ---- ramps (linear luminance ranges from each region's texels; colours linear RGB, 16 stops)
sys.path.insert(0, str(CS))
import region_variants as RV


def flat_ramp(lumv, weight, lo_rgb, hi_rgb, gamma=1.0, core=0.9):
    sel = (weight > core) & cov            # covered texels only: padded gutters hold the other paint
    lo, hi = np.percentile(lumv[sel], 1), np.percentile(lumv[sel], 99)
    hi = max(hi, lo + 1e-3)
    t = np.linspace(0, 1, 16)[:, None] ** gamma
    cols = lin(np.array(lo_rgb) / 255) * (1 - t) + lin(np.array(hi_rgb) / 255) * t
    return {'range': [round(float(np.clip(lo, 0, 1)), 6), round(float(np.clip(hi, 0, 1)), 6)],
            'colors': np.clip(cols, 0, 1).round(6).tolist()}


lumA = lin(final) @ LUMA; lumC = lin(final_c) @ LUMA
rB = [flat_ramp(lumA, regions[0], (22, 23, 28), (46, 48, 56), 1.6),        # legs plain glossy black (no cream)
      flat_ramp(lumA, regions[1], (16, 17, 20), (58, 60, 66), 1.0),        # cephalothorax dark grey-black, eyes stay dark
      flat_ramp(lumA, regions[2], (33, 34, 39), (40, 41, 46), 1.0),        # abdomen smooth charcoal: A's pattern flattened
      flat_ramp(lumA, regions[3], (132, 16, 24), (148, 24, 30), 1.0, core=0.5)]   # dull red mark (Maestro 54,2,10 in shade)
rC = [flat_ramp(lumA, regions[0], (16, 17, 22), (40, 42, 52), 1.6),        # legs black (Maestro's blue-black)
      flat_ramp(lumA, regions[1], (12, 13, 16), (48, 50, 56), 1.0),
      flat_ramp(lumC, regions[2], (10, 10, 13), (162, 160, 172), 2.9),     # near-black hair, silver tips (Maestro xm1204 side: lum p50 37, p90 102)
      None]
rC[3] = rC[2]                                                              # C has no mark: the abdomen ramp again
RV.write_mask([np.asarray(Image.fromarray((np.clip(r, 0, 1) * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)) / 255.0
               for r in regions], T / 'spider_region_mask.png', size=1024)
Image.fromarray((pad(np.clip(final, 0, 1), cov) * 255).round().astype(np.uint8)).save(T / 'spider_basecolor.png')
Image.fromarray((pad(np.clip(final_c, 0, 1), cov) * 255).round().astype(np.uint8)).save(T / 'spider_c_basecolor.png')
# two models: rob_spider (A, the masters' small abdomen) and rob_spider_widow (B, C: the big abdomen)
for fname, ramps in (('spider_ramps_a.json', {'spider_a': rB}),
                     ('spider_ramps_bc.json', {'spider_b': rB, 'spider_c': rC})):
    json.dump(dict(variants=list(ramps),
                   materials=[dict(base='SpiderBase', prefix='Spider', mask='spider_region_mask.png',
                                   regions=['legs', 'cephalothorax', 'abdomen', 'mark'], ramps=ramps)],
                   note='spider_a ramps are a placeholder: tier_finish.py strips the region extras from Spider_A '
                        '(A = the base unchanged) and points Spider_C at spider_c_basecolor.png'),
              open(T / fname, 'w'), indent=1)
# ---- normals: Meshy's in the glTF convention at full detail (r5 low-passed them at sigma 1.5; polish 2026-12-11)
sys.path.insert(0, str(HERE.parents[3] / 'tools'))
import normal_map_convention as NMC
src = np.asarray(Image.open(T / 'spider_normal_meshy_1k.png').convert('RGB'))
corr = float(NMC.measure(src))
nn = src.astype(float) / 127.5 - 1
if corr < 0:
    nn[..., 1] *= -1
cov1 = np.asarray(Image.fromarray(cov.astype(np.uint8) * 255).resize((1024, 1024), Image.NEAREST)) > 0
nl = nn / np.linalg.norm(nn, axis=-1, keepdims=True)
Image.fromarray(pad(np.clip((nl + 1) * 127.5, 0, 255).round().astype(np.uint8), cov1)).save(T / 'spider_normal_1k.png')
print('NORMAL Meshy convention %.2f (%s)' % (corr, 'flipped' if corr < 0 else 'kept'))
# ---- material classes: chitin (claw 4) legs + cephalothorax, abdomen 1, fangs tooth 5
lab = np.where(cov, 4, 0).astype(np.uint8)
lab[abd] = 1; lab[cov & (part == 3)] = 5
Image.fromarray(lab).resize((1024, 1024), Image.NEAREST).save(T / 'spider_material_classes.png')
print('FINAL classes %', {int(k): round(float((lab[cov] == k).mean()) * 100, 1) for k in np.unique(lab[cov])},
      'mask cover %', [round(float((r[cov] > 0.5).mean()) * 100, 1) for r in regions])
