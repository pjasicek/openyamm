#!/usr/bin/env python3
"""Horned Demon texture sets from the 4K Meshy paints on our uv_atlas layouts (TEXTURE_QUALITY_PASS.md; after
mm6_gua_rebuild_claude/scripts/compose_gua.py). Run in the project folder with the gltf venv python.

--stage raw: body colour 4K -> 2K Lanczos once, head colour 4K -> 1K; normal 1K; ORM 1K = (AO, roughness >= 0.5, 0);
  every map padded into its gutters (gutter_fill.py runs again last on the runtime GLB). Then grade_basecolor.py.
--stage final, on the graded colour:
  - classes by hue: gold (cuirass, bracers, sigil), molten (pauldrons), rest (skin, fur, horns, beard, hooves);
  - Maestro is the colour authority (rise_of_baa/native/xm1022): the rest is darkened and turned toward his smooth
    dark-brown skin above the cuirass hem and his near-black fur below (blend by rest-pose height z 0.14 .. -0.06), the
    reptile-leather pattern of the masters softened; horns, tusks and eyes keep the paint (bright or saturated texels);
  - region mask R gold, G molten, B skin/fur (head set: B only, on its skin), one set of ramps fitted on body and
    head texels together so the neck seam matches; tiers A (the graded paint), B (bronze, crimson-violet fire,
    oxblood skin), C (pale steel, blue fire, ash-grey skin): all three rows share xm1022, B and C are our choice;
  - emission mask (molten texels by brightness) for emission.py, body set only.
Args: --stage raw|final"""
import json, sys, subprocess
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
T = Path('textures'); D = np.load('work/uv_v1_uv.npz')
STAGE = sys.argv[sys.argv.index('--stage') + 1]
import time; T0 = time.time(); tick = lambda m: print('TICK %.0fs %s' % (time.time() - T0, m), flush=True)
head = D['head']; cz = D['cz']; zone = D['zone']
bf = np.nonzero(~head)[0]; hf = np.nonzero(head)[0]
SETS = (('hd', 'retexture_body_v1', bf, 'UV', 2048, 'hd_ao.png'), ('hd_head', 'retexture_head_v1', hf, 'HU', 1024, 'hd_head_ao.png'))


def raster(uv, faces, size):
    """per-texel face index + 1 (0 = empty)"""
    im = Image.new('I', (size, size)); d = ImageDraw.Draw(im)
    for f in faces:
        d.polygon([(float(u * size), float((1 - w) * size)) for u, w in uv[f]], fill=int(f) + 1)
    return np.asarray(im).astype(np.int64)


def pad(img, cov):
    _, (iy, ix) = ndimage.distance_transform_edt(~cov, return_indices=True)
    return img[iy, ix]


def lin(srgb):
    return np.where(srgb <= 0.04045, srgb / 12.92, ((srgb + 0.055) / 1.055) ** 2.4)


def srgb(l):
    l = np.clip(l, 0, 1)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)


LUMA = np.array([0.2126, 0.7152, 0.0722])
if STAGE == 'raw':
    for key, job, faces, uvk, csize, ao in SETS:
        fid = raster(D[uvk], faces, csize); cov = fid > 0
        fid1 = raster(D[uvk], faces, 1024); cov1 = fid1 > 0
        col = np.asarray(Image.open(f'meshy/{job}/texture_urls_0_base_color.png').convert('RGB').resize((csize, csize), Image.LANCZOS))
        nrm = np.asarray(Image.open(f'meshy/{job}/texture_urls_0_normal.png').convert('RGB').resize((1024, 1024), Image.LANCZOS))
        rgh = np.asarray(Image.open(f'meshy/{job}/texture_urls_0_roughness.png').convert('L').resize((1024, 1024), Image.LANCZOS))
        Image.fromarray(pad(col, cov)).save(T / f'{key}_raw.png')
        Image.fromarray(pad(nrm, cov1)).save(T / f'{key}_normal_1k.png')
        aoi = np.asarray(Image.open(T / ao).convert('L').resize((1024, 1024), Image.LANCZOS))
        Image.merge('RGB', [Image.fromarray(pad(aoi, cov1)), Image.fromarray(pad(np.maximum(rgh, 128), cov1)),
                            Image.new('L', (1024, 1024), 0)]).save(T / f'{key}_metal_rough_1k.png')
        np.save(f'work/{key}_fid.npy', fid)
        aoc = T / f'{key}_ao_c.png'
        Image.open(T / ao).convert('L').resize((csize, csize), Image.LANCZOS).save(aoc)
        r = subprocess.run([sys.executable, '../claude_shared/grade_basecolor.py', '--ao', str(aoc), '--fine', '1.0', '--local', '0.3',
                            '--ao-strength', '0.5', '--contrast', '1.06', '--saturation', '1.05', str(T / f'{key}_raw.png')],
                           capture_output=True, text=True)
        print('RAW', key, 'atlas', round(float(cov.mean()) * 100, 1), (r.stdout + r.stderr).strip().splitlines()[-1][:120])
    sys.exit()
# ---------------- final
# Maestro's skin and fur hue (standing_views medians, lit) and our albedo targets (linear luminance)
UP_RGB, LEG_RGB = np.array([52, 36, 27]) / 255, np.array([19, 16, 14]) / 255
UP_LUM, LEG_LUM = 0.017, 0.007
TIER = {'b': dict(gold=(24, 0.70, 0.60), molten=(2, 0.95, 0.80), skin=(8, 0.50, 0.95)),
        'c': dict(gold=(210, 0.12, 0.62), molten=(205, 0.90, 1.0), skin=(20, 0.30, 0.90))}
sets = {}
for key, job, faces, uvk, csize, ao in SETS:
    fid = np.load(f'work/{key}_fid.npy'); cov = fid > 0; f0 = np.where(cov, fid - 1, 0)
    rgb = np.asarray(Image.open(T / f'{key}_raw_graded.png').convert('RGB')).astype(float) / 255
    hsv = np.asarray(Image.fromarray((rgb * 255).astype(np.uint8)).convert('HSV')).astype(float)
    h, s, v = hsv[..., 0] * 360 / 255, hsv[..., 1] / 255, hsv[..., 2] / 255
    plate = cov & (D['fpart'][f0] == 8)            # the pauldron plates (geometry): all molten
    gold = ~plate & (((h > 33) & (h < 70) & (s > 0.42) & (v > 0.22)) | ((h > 24) & (h <= 33) & (s > 0.5) & (v > 0.45)))
    molt = plate | (((h < 24) | (h > 335)) & (s > 0.5) & (v > 0.38))
    if key == 'hd_head':
        gold[:] = False; molt[:] = False          # eyes (yellow) and the bright tusk tips stay paint
    gold = ndimage.binary_opening(gold, iterations=1); molt = ndimage.binary_opening(molt, iterations=1) | plate
    gold = ndimage.binary_dilation(gold, iterations=2) & ~molt; molt = ndimage.binary_dilation(molt, iterations=1)
    gw = ndimage.gaussian_filter(gold.astype(float), 0.5 * csize / 1024); mw = ndimage.gaussian_filter(molt.astype(float), 0.5 * csize / 1024)
    rest = np.clip(1 - gw - mw, 0, 1)
    L = lin(rgb); lum = L @ LUMA
    # protected texels: horns, tusks, eye whites (bright and pale) and saturated eyes
    prot = np.clip((v - 0.42) / 0.15, 0, 1) * np.clip((0.45 - s) / 0.2, 0, 1)
    prot = np.maximum(prot, ((s > 0.55) & (v > 0.5) & ~gold & ~molt).astype(float)) if key == 'hd_head' else prot * 0
    prot = ndimage.gaussian_filter(prot, 0.6 * csize / 1024)
    # skin target per texel: by rest-pose height of its face (hands and the head count as upper body)
    t = np.clip((cz[f0] - (-0.06)) / 0.20, 0, 1); t = t * t * (3 - 2 * t)
    t = np.where(np.isin(zone[f0], [3]) | head[f0], 1.0, t)
    t = np.where(zone[f0] == 2, 0.45, t)
    t = pad(np.where(cov, t, 0), cov)
    t = ndimage.gaussian_filter(t, 2.0 * csize / 1024)
    tick(key); sets[key] = dict(rgb=rgb, L=L, lum=lum, gw=gw, mw=mw, rest=rest, prot=prot, t=t, cov=cov, size=csize)
# zone medians of the rest luminance (body and head together) -> scale toward the targets
tick('sets'); allr = np.concatenate([s_['lum'][(s_['rest'] > 0.9) & s_['cov'] & (s_['prot'] < 0.1)] for s_ in sets.values()])
allt = np.concatenate([s_['t'][(s_['rest'] > 0.9) & s_['cov'] & (s_['prot'] < 0.1)] for s_ in sets.values()])
med_up = float(np.median(allr[allt > 0.9])); med_leg = float(np.median(allr[allt < 0.1]))
print('MEDIANS paint upper %.4f legs %.4f -> targets %.4f %.4f' % (med_up, med_leg, UP_LUM, LEG_LUM))
for key, s_ in sets.items():
    t = s_['t'][..., None]
    hue = (lin(UP_RGB) / (lin(UP_RGB) @ LUMA)) * t + (lin(LEG_RGB) / (lin(LEG_RGB) @ LUMA)) * (1 - t)
    med = med_up * t[..., 0] + med_leg * (1 - t[..., 0]); tgt = UP_LUM * t[..., 0] + LEG_LUM * (1 - t[..., 0])
    rel = s_['lum'] / med
    rel = ndimage.gaussian_filter(rel, 0.5) * 0.35 + rel * 0.65          # soften the fine reptile pattern a little
    newlum = tgt * rel ** 0.85
    chroma = s_['L'] / np.maximum(s_['lum'][..., None], 1e-5)
    chroma = chroma * 0.3 + hue * 0.7
    dark = chroma * newlum[..., None]
    w = (s_['rest'] * (1 - s_['prot']))[..., None]
    outL = s_['L'] * (1 - w) + dark * w
    s_['final'] = srgb(outL)
    s_['skin'] = (s_['rest'] * (1 - s_['prot'])) * s_['cov']


def tier_look(base, gw, mw, sk, spec):
    """tier colour: per region, the base luminance kept, hue and saturation set (HSV), value scaled"""
    out = base.copy()
    for wgt, (hh, ss, vv) in ((gw, spec['gold']), (mw, spec['molten']), (sk, spec['skin'])):
        hsv = np.asarray(Image.fromarray((np.clip(base, 0, 1) * 255).astype(np.uint8)).convert('HSV')).astype(float) / 255
        hsv[..., 0] = hh / 360; hsv[..., 1] = np.minimum(1, hsv[..., 1] * 0 + ss * np.clip(hsv[..., 1] / 0.6, 0.3, 1.2)); hsv[..., 2] = np.clip(hsv[..., 2] * vv, 0, 1)
        rgbt = np.asarray(Image.fromarray((hsv * 255).astype(np.uint8), 'HSV').convert('RGB')).astype(float) / 255
        out = out * (1 - wgt[..., None]) + rgbt * wgt[..., None]
    return out


# ---- neck seam: head-set texels within FEATHER metres of the head/body boundary take the body paint at the same
# surface point (barycentric map HeadUV -> UVMap); the rim faces export_hd.py hands to the body set count as body.
FEATHER = 0.06
from scipy.spatial import cKDTree
rimf = np.load('work/head_rim_faces.npy') if Path('work/head_rim_faces.npy').exists() else np.zeros(0, int)
hd2 = head.copy(); hd2[rimf] = False
tri = D['tri']; co = D['co']
edges = {}
for f, t in enumerate(tri):
    for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
        edges.setdefault((min(a, b), max(a, b)), []).append(f)
seam = np.array([(co[a] + co[b]) / 2 for (a, b), fs in edges.items() if len(fs) == 2 and hd2[fs[0]] != hd2[fs[1]]])
kd = cKDTree(seam)
hs = sets['hd_head']; bs = sets['hd']; S = hs['size']; SB = bs['size']
blend = np.zeros((S, S)); bcol = np.zeros((S, S, 3))
for f in np.nonzero(hd2)[0]:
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
    pos = bary @ co[tri[f]]
    d, _ = kd.query(pos)
    w = 1 - np.clip(d / FEATHER, 0, 1); w = w * w * (3 - 2 * w)
    buv = bary @ D['UV'][f]
    bx = np.clip((buv[:, 0] * SB).astype(int), 0, SB - 1); by = np.clip(((1 - buv[:, 1]) * SB).astype(int), 0, SB - 1)
    w = w * np.clip(1 - bs['gw'][by, bx] - bs['mw'][by, bx], 0, 1)      # never borrow gold or molten spill
    upd = w > blend[py, px]
    blend[py[upd], px[upd]] = w[upd]; bcol[py[upd], px[upd]] = bs['final'][by[upd], bx[upd]]
hs['final'] = hs['final'] * (1 - blend[..., None]) + bcol * blend[..., None]
print('SEAM', len(seam), 'edges; head texels blended', int((blend > 0.01).sum()))
MOLTEN_A = (0.72, 1.3, 0.92)     # hue scale (toward red), saturation scale, value scale: Maestro's red-orange plates
for s_ in sets.values():
    hsv = np.asarray(Image.fromarray((np.clip(s_['final'], 0, 1) * 255).astype(np.uint8)).convert('HSV')).astype(float) / 255
    hue = hsv[..., 0] * 360; hue = np.where(hue > 300, hue - 360, hue)
    hsv[..., 0] = (np.clip(hue * MOLTEN_A[0], -20, 60) % 360) / 360
    hsv[..., 1] = np.clip(hsv[..., 1] * MOLTEN_A[1], 0, 1); hsv[..., 2] = np.clip(hsv[..., 2] * MOLTEN_A[2], 0, 1)
    red = np.asarray(Image.fromarray((hsv * 255).astype(np.uint8), 'HSV').convert('RGB')).astype(float) / 255
    w = (s_['mw'] * s_['cov'])[..., None]
    s_['final'] = s_['final'] * (1 - w) + red * w
sys.path.insert(0, '../claude_shared')
import region_variants as RV
# joint fit of each region over body + head texels (stacked as one column image)
cat = lambda arrs: np.concatenate([a.reshape(-1, *a.shape[2:]) for a in arrs])[:, None]
base = cat([s_['final'] for s_ in sets.values()])
tick('final colours'); looks = {'hd_a': base}
for tk, spec in TIER.items():
    looks[f'hd_{tk}'] = cat([tier_look(s_['final'], s_['gw'] * s_['cov'], s_['mw'] * s_['cov'], s_['skin'], spec) for s_ in sets.values()])
ramps = {v: [] for v in looks}
names = ('gold', 'molten', 'skin')
tick('looks')
for k, wk in enumerate(('gw', 'mw', 'skin')):
    wgt = cat([(s_[wk] * s_['cov']) for s_ in sets.values()])
    fit, err = RV.fit_ramps(base, looks, wgt)
    for vname in looks:
        ramps[vname].append(fit[vname])
    print('FIT', names[k], json.dumps(err)[:200])
tick('fit'); mats = []
for key, bname, prefix in (('hd', 'HornedDemon_A', 'HornedDemon'), ('hd_head', 'HornedDemonHead_A', 'HornedDemonHead')):
    s_ = sets[key]; size = s_['size']
    ms = []
    for wk in ('gw', 'mw', 'skin'):
        m = pad(s_[wk] * s_['cov'], s_['cov']) if key == 'hd' or wk == 'skin' else np.zeros((size, size))
        ms.append(np.asarray(Image.fromarray((np.clip(m, 0, 1) * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS)) / 255.0)
    RV.write_mask(ms, T / f'{key}_region_mask.png', size=1024)
    Image.fromarray((pad(s_['final'], s_['cov']) * 255).round().astype(np.uint8)).save(T / f'{key}_basecolor.png')
    mats.append(dict(base=bname, prefix=prefix, mask=f'{key}_region_mask.png', regions=list(names), ramps=ramps))
    print('FINAL', key, 'mask cover %', [round(float((m > 0.5).mean()) * 100, 1) for m in ms])
# emission mask: molten texels by brightness (body only)
s_ = sets['hd']; vv = s_['final'].max(-1)
em = np.clip(s_['mw'] * s_['cov'] * np.clip((vv - 0.35) / 0.5, 0, 1), 0, 1)
Image.fromarray((pad(em, s_['cov']) * 255).astype(np.uint8)).resize((1024, 1024), Image.LANCZOS).save(T / 'hd_emission_mask.png')
json.dump(dict(variants=list(looks), materials=mats, note='tier A = graded paint toward Maestro; B, C our choice (all rows share xm1022)'),
          open(T / 'hd_ramps.json', 'w'), indent=1)
for vname, look in looks.items():          # tier previews in UV space (body set)
    n = sets['hd']['size'] ** 2
    Image.fromarray((np.clip(look[:n, 0].reshape(sets['hd']['size'], sets['hd']['size'], 3), 0, 1) * 255).astype(np.uint8)).resize((1024, 1024)).save(f'review/tex_{vname}.png')
print('DONE')
