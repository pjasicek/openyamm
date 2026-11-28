"""Hellwyrm maps from the frozen 4K Meshy paints on our UVs (meshy/<job>/texture_urls_0_*.png; layouts work/uv_sets.npz):
colour 4K -> 2K once (Lanczos), gentle grade (AO .5, fine 1.0, local .3, contrast 1.06, saturation 1.15), normal / ORM
1K, lava-crack emission mask, region mask and the reference ramps of skin hw_a (the paint itself; kc_apply.py keys the
tiers from it), gutter fill last. Head set: the approved mouth strip (glTF v < 0.1975) keeps the Dragon King head maps'
texels (base, normal, ORM from its metal-rough), outside every mask.

Region channels: R plates (scales, spars, head plates), G wing membrane, B belly and throat plates. Bone (horns, spikes,
claws, teeth), eyes and the cracks keep the paint in every tier.
Usage: compose.py <body job> <head job>"""
import io, json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter

P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P / 'scripts'))
sys.path.insert(0, str(P.parent / 'claude_shared'))
import glbanim as g  # noqa: E402
from region_variants import fit_ramps  # noqa: E402
SH = P.parent / 'claude_shared'
TEX = P / 'textures'; TEX.mkdir(exist_ok=True)
Image.MAX_IMAGE_PIXELS = None
JOBS = {'body': sys.argv[1], 'head': sys.argv[2]}
uvz = np.load(P / 'work/uv_sets.npz')
mat, mouth, tri_uv, tri_pos = uvz['mat'], uvz['mouth'], uvz['uv'], uvz['pos']
LUMA = np.array([.2126, .7152, .0722], np.float32)

# per-triangle dominant joint (LOD0 order: body primitive, then head)
j, b = g.read(P / 'work/dk_runtime.glb')
names = [j['nodes'][i]['name'] for i in j['skins'][0]['joints']]
dom = []
for p in j['meshes'][0]['primitives']:
    idx = g.acc(j, b, p['indices'])[:, 0].astype(np.int64).reshape(-1, 3)
    J, W = g.acc(j, b, p['attributes']['JOINTS_0']), g.acc(j, b, p['attributes']['WEIGHTS_0'])
    acc = np.zeros((len(idx), len(names)))
    for k in range(3):
        for c in range(4):
            np.add.at(acc, (np.arange(len(idx)), J[idx[:, k], c]), W[idx[:, k], c])
    dom += [names[i] for i in acc.argmax(1)]
dom = np.array(dom)
e1, e2 = tri_pos[:, 1] - tri_pos[:, 0], tri_pos[:, 2] - tri_pos[:, 0]
nrm = np.cross(e1, e2); nrm /= np.maximum(np.linalg.norm(nrm, axis=1, keepdims=True), 1e-9)
cen = tri_pos.mean(1)
TORSO = ('Xcenter', 'Xback', 'XbackA', 'XbackB', 'Xneckpiv', 'XneckA', 'XneckB', 'XneckD', 'XspineA', 'Xspine',
         'Bip01 Head', 'Xtailbase', 'XspineA.001', 'Xbotfinpiv', 'Xbotfinpiv01')
wing = np.array([d.startswith('Y') for d in dom])
belly = np.isin(dom, TORSO) & (nrm[:, 2] > .3) & (np.abs(cen[:, 0]) < 1.2)
throat = (mat == 1) & (nrm[:, 2] > .2) & (nrm[:, 1] < -.25) & (cen[:, 1] < 15.6)


def raster(sel, size):
    im = Image.new('L', (size, size), 0)
    d = ImageDraw.Draw(im)
    for t in tri_uv[sel]:
        d.polygon([(float(u * size), float(v * size)) for u, v in t], fill=255)
    return np.asarray(im, np.float32) / 255


def smooth(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


def dk_head_maps():
    """The Dragon King head maps (2K base, 1K normal, 1K metal-rough) for the mouth strip."""
    out = {}
    for m in j['materials']:
        if m['name'] != 'DragonKing_Head':
            continue
        for key, tex in (('base', m['pbrMetallicRoughness']['baseColorTexture']),
                         ('mr', m['pbrMetallicRoughness']['metallicRoughnessTexture']), ('normal', m['normalTexture'])):
            img = j['images'][j['textures'][tex['index']]['source']]
            v = j['bufferViews'][img['bufferView']]
            out[key] = Image.open(io.BytesIO(bytes(b[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']])))
    return out


sys.path.insert(0, str(SH))
from gutter_fill import pad  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402
sys.path.insert(0, str(P.parents[1] / 'projects' / 'hesper_hive' / 'tools'))
from creature_ember_skin import skin_positions  # noqa: E402

report, variants_cfg = {}, []
strip = None
for part, job in JOBS.items():
    sel = (mat == 0) if part == 'body' else ((mat == 1) & ~mouth)
    src = P / 'meshy' / job
    load = lambda kind, size, mode: Image.open(src / f'texture_urls_0_{kind}.png').convert(mode).resize(
        (size, size), Image.LANCZOS)
    cov2 = raster(sel, 2048) > 0
    cov1 = raster(sel, 1024) > 0
    raw = TEX / f'{part}_base_raw.png'
    load('base_color', 2048, 'RGB').save(raw)
    subprocess.run([sys.executable, SH / 'grade_basecolor.py', '--ao', TEX / f'{part}_ao.png', '--fine', '1.0',
                    '--local', '.3', '--ao-strength', '.5', '--contrast', '1.06', '--saturation', '1.15', raw], check=True)
    col = np.asarray(Image.open(raw.with_name(raw.stem + '_graded.png')).convert('RGB'), np.float32)
    col += 8 * np.exp(-col / 27)   # soft dark-floor lift: plates stay legible in a dark room
    rgb = np.asarray(Image.fromarray(np.uint8(np.clip(col, 0, 255))).resize((1024, 1024), Image.LANCZOS),
                     np.float32) / 255
    r, gg, bb = rgb.transpose(2, 0, 1)
    lum = rgb @ LUMA
    heat = smooth((r - .45) / .3) * smooth((gg - .14) / .3) * smooth((r - bb - .32) / .25) * smooth((gg - bb - .05) / .15)
    heat = gaussian_filter(heat, .6)
    bone = smooth((gg - .6 * r) / .1) * smooth((lum - .22) / .14) * smooth((gg - bb + .02) / .08) * (1 - heat)
    red = smooth((r - np.maximum(1.35 * gg, 1.15 * bb) - .02) / .08)
    wing1 = raster(sel & wing, 1024)
    membrane = gaussian_filter(wing1 * red * (1 - bone) * (1 - heat), .7) if part == 'body' else np.zeros_like(r)
    bel = gaussian_filter(raster(sel & (belly if part == 'body' else throat), 1024), 1.0) * (1 - bone) * (1 - heat) \
        * (1 - membrane)
    eye = smooth((r - .6) / .2) * smooth((gg - .35) / .2) * (1 - wing1) if part == 'head' else 0
    plates = np.clip(1 - bone - heat - membrane - bel - eye, 0, 1) * cov1
    # Lava cracks (the paint carries almost none): thin continuous cracks in rest space (a jittered Voronoi sheet, as
    # creature_ember_skin.py / hh_brood paint.py) on the plates and belly seams, patchy (a low-frequency gate).
    pos = skin_positions(str(P / 'export' / f'{part}_upload.glb'), 1024)
    coords = pos.reshape(-1, 3).astype(np.float32) * 1.7
    coords += .17 * np.sin(coords[:, [2, 0, 1]] * 2.7) + .09 * np.sin(coords[:, [1, 2, 0]] * 4.1 + .4)
    rng = np.random.default_rng(10220)
    lo = np.floor(coords.min(0)).astype(int) - 2; hi = np.ceil(coords.max(0)).astype(int) + 2
    grid = np.stack(np.meshgrid(*(np.arange(a, c) for a, c in zip(lo, hi)), indexing='ij'), -1).reshape(-1, 3)
    dist = cKDTree(grid + rng.uniform(.03, .97, grid.shape)).query(coords, k=2)[0]
    crack = (dist[:, 1] - dist[:, 0]).reshape(r.shape)
    px, ph, pf = pos.transpose(2, 0, 1)
    gate = smooth((np.sin(px * 1.3 + ph * .9) + np.sin(ph * .7 - pf * 1.1 + 1.0) + np.sin(pf * 1.7 + px * .5)) / 1.6 + .25)
    spot = .7 + .3 * np.sin(px * 9 + ph * 7 + np.sin(pf * 6))
    where = np.clip(plates + .6 * bel, 0, 1) * gate * (.55 if part == 'head' else 1.0)
    core = np.exp(-((crack / (.05 + .012 * spot)) ** 2)) * where * spot
    rim = np.exp(-((crack / (.12 + .02 * spot)) ** 2)) * where
    up = lambda m: np.asarray(Image.fromarray(np.asarray(m, np.float32)).resize((2048, 2048), Image.BILINEAR))[..., None]
    rim2, hot2 = up(rim), up(core)
    col = col * (1 - .55 * rim2) + np.array([150, 34, 10]) * .55 * rim2
    col = col * (1 - hot2) + np.array([255, 140, 40]) * hot2
    plates = plates * (1 - np.clip(core * 1.5, 0, 1))
    bel = bel * (1 - np.clip(core * 1.5, 0, 1))
    heat = np.clip(heat + core * 1.3, 0, 1)
    glow = np.clip(np.maximum(np.clip((heat - .12) / .88, 0, 1) ** 1.1, core), 0, 1) * cov1
    mask = np.stack([plates, membrane * cov1, bel * cov1, np.zeros_like(r)], -1)
    if part == 'head':
        hm = dk_head_maps()
        rows = int(round(.1975 * 2048))
        base2 = np.asarray(hm['base'].convert('RGB').resize((2048, 2048), Image.LANCZOS), np.float32)
        col[:rows] = base2[:rows]
        r1 = int(round(.1975 * 1024))
        mask[:r1] = 0; glow[:r1] = 0
        strip = (hm, r1)
    report[part] = {'plates': float((plates[cov1] > .5).mean()), 'membrane': float((membrane[cov1] > .5).mean()),
                    'belly': float((bel[cov1] > .5).mean()), 'bone': float((bone[cov1] > .5).mean()),
                    'glow': float((glow[cov1] > .25).mean())}
    full2 = raster(sel | ((mat == 1) & mouth) if part == 'head' else sel, 2048) > 0
    full1 = raster(sel | ((mat == 1) & mouth) if part == 'head' else sel, 1024) > 0
    Image.fromarray(pad(np.uint8(np.clip(col, 0, 255)), full2)).save(TEX / f'{part}_base.png')
    Image.fromarray(pad(np.uint8(np.clip(glow * 255, 0, 255)), full1)).save(TEX / f'{part}_emission.png')
    Image.fromarray(pad(np.uint8(np.clip(mask * 255, 0, 255)), full1)).save(TEX / f'{part}_region_mask.png')
    normal = np.asarray(load('normal', 1024, 'RGB'), np.float32)
    normal[..., 1] = 255 - normal[..., 1]   # Meshy's normal map is +y down: glTF convention here (the strip is already)
    rough = np.asarray(load('roughness', 1024, 'L'), np.float32) / 255
    ao = np.asarray(Image.open(TEX / f'{part}_ao.png').convert('L').resize((1024, 1024)), np.float32)
    rough = np.clip(plates * (.5 * rough + .5 * .55) + bone * .5 + membrane * .78 + bel * .6 + heat * .7
                    + (1 - np.clip(plates + bone + membrane + bel + heat, 0, 1)) * rough, .3, .92)
    orm = np.stack([ao, rough * 255, np.zeros_like(rough)], -1)
    if part == 'head':
        hm, r1 = strip
        normal[:r1] = np.asarray(hm['normal'].convert('RGB').resize((1024, 1024)), np.float32)[:r1]
        mr = np.asarray(hm['mr'].convert('RGB').resize((1024, 1024)), np.float32)
        orm[:r1, :, 1] = mr[:r1, :, 1]
        orm[:r1, :, 0] = 255
    Image.fromarray(pad(np.uint8(np.clip(normal, 0, 255)), full1)).save(TEX / f'{part}_normal.png')
    Image.fromarray(pad(np.uint8(np.clip(orm, 0, 255)), full1)).save(TEX / f'{part}_orm.png')
    # reference ramps (skin hw_a = the paint); kc_apply.py keys every bound skin from these
    ramps, errs = [], {}
    for ch in range(3):
        w = mask[..., ch]
        if (w > .8).sum() < 50:
            ramps.append({'range': [0.0, 1.0], 'colors': [[i / 15] * 3 for i in range(16)]})
            continue
        fitted, err = fit_ramps(rgb, {'hw_a': rgb}, w, core_threshold=.8)
        ramps.append(fitted['hw_a']); errs['RGB'[ch]] = err
    report[part]['ramp_fit'] = errs
    variants_cfg.append({'base': 'HwBody' if part == 'body' else 'HwHead',
                         'prefix': 'HwBody' if part == 'body' else 'HwHead', 'mask': f'{part}_region_mask.png',
                         'ramps': {v: ramps for v in ('hw_a', 'hw_b', 'hw_c', 'hw_matriarch')}})
cfg = {'variants': ['hw_a', 'hw_b', 'hw_c', 'hw_matriarch'], 'materials': variants_cfg}
(TEX / 'ramps.json').write_text(json.dumps(cfg, indent=1) + '\n')
(P / 'work/compose_report.json').write_text(json.dumps(report, indent=1, default=str))
print('COMPOSE', json.dumps(report, default=str))
