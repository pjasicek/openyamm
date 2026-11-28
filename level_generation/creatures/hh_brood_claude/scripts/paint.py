"""Brood maps from the frozen 4K Meshy paint on our UVs (meshy/<job>/texture_urls_0_*.png, layout export/body_upload.glb):
colour 4K -> 2K once (Lanczos), gentle grade (AO .5, fine 1.0, local .3, contrast 1.06, saturation 1.15), normal/ORM
1K, ember-seam emission mask, region mask (flesh, chitin, seams; bone keeps the paint in every tier) and the tier
ramps for skins hh_brood_a/b/c/d and hh_brood_mother (textures/body_ramps.json), then gutter fill on every map.
Usage: paint.py <job>"""
import json, subprocess, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

P = Path(__file__).resolve().parents[1]
shared = P.parent / 'claude_shared'
sys.path.insert(0, str(shared))
from gutter_fill import coverage, pad, uv_triangles  # noqa: E402
from region_variants import fit_ramps  # noqa: E402

job = sys.argv[1]
src = P / 'meshy' / job
tex = P / 'textures'; tex.mkdir(exist_ok=True)
tri_uv = uv_triangles(str(P / 'export' / 'body_upload.glb'))
cov1k = coverage(tri_uv, 1024, 1024)
Image.MAX_IMAGE_PIXELS = None


def load(kind, size, mode):
    return Image.open(src / f'texture_urls_0_{kind}.png').convert(mode).resize((size, size), Image.LANCZOS)


def write(array, label):
    array = np.uint8(np.clip(np.asarray(array), 0, 255))
    cov = cov1k if array.shape[:2] == cov1k.shape else coverage(tri_uv, *array.shape[:2])
    Image.fromarray(pad(array, cov)).save(tex / f'body_{label}.png')


raw = tex / 'body_base_raw.png'
load('base_color', 2048, 'RGB').save(raw)
subprocess.run([sys.executable, shared / 'grade_basecolor.py', '--ao', tex / 'body_ao.png', '--fine', '1.0', '--local', '.3',
                '--ao-strength', '.5', '--contrast', '1.06', '--saturation', '1.15', raw], check=True)
col = np.asarray(Image.open(raw.with_name(raw.stem + '_graded.png')).convert('RGB'), np.float32)
col += 10 * np.exp(-col / 27)  # soft dark-floor lift: deep cavities stay legible in a dark room
rgb = np.asarray(Image.fromarray(np.uint8(np.clip(col, 0, 255))).resize((1024, 1024), Image.LANCZOS), np.float32) / 255
r, g, b = rgb.transpose(2, 0, 1)
lum = rgb @ np.array([.2126, .7152, .0722], np.float32)


def smooth(x):
    x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)


# Surfaces by hue: ivory bone (warm, light, low chroma), ember seams (bright orange), red flesh, purple chitin.
heat = smooth((r - .42) / .35) * smooth((g - .16) / .30) * smooth((r - b - .30) / .25) * smooth((g - b - .04) / .15)
heat = gaussian_filter(heat, .6)
bone = smooth((g - .55 * r) / .10) * smooth((lum - .28) / .14) * smooth((g - b + .02) / .08) * (1 - heat)
chitin = smooth((b - .80 * g - .005) / .05) * smooth((b - .60 * r + .02) / .08) * (1 - bone) * (1 - heat)
flesh = smooth((r - np.maximum(1.25 * g, 1.1 * b) - .01) / .06) * (1 - bone) * (1 - heat) * (1 - chitin)
flesh, chitin = gaussian_filter(flesh, .7), gaussian_filter(chitin, .7)
glow = np.clip((heat - .12) / .88, 0, 1) ** 1.1
# The paint carries almost no ember seams (0.15 %): add thin continuous cracks in rest space (a jittered Voronoi
# sheet, as creature_ember_skin.py) on the flesh of the thorax and abdomen, between the chitin plates.
sys.path.insert(0, str(P.parents[1] / 'projects' / 'hesper_hive' / 'tools'))
from creature_ember_skin import skin_positions  # noqa: E402
from scipy.spatial import cKDTree  # noqa: E402
pos = skin_positions(str(P / 'export' / 'body_upload.glb'), 1024)
px, ph, pf = pos.transpose(2, 0, 1)       # glTF: x, height, forward (+ = the creature's front)
torso = smooth((.30 - np.abs(px)) / .08) * smooth((ph - .42) / .10) * smooth((1.30 - ph) / .10) * smooth((pf + 1.0) / .1)
coords = pos.reshape(-1, 3).astype(np.float32) * 9.0
coords += .17 * np.sin(coords[:, [2, 0, 1]] * 2.7) + .09 * np.sin(coords[:, [1, 2, 0]] * 4.1 + .4)
rng = np.random.default_rng(10080)
lo = np.floor(coords.min(0)).astype(int) - 2; hi = np.ceil(coords.max(0)).astype(int) + 2
grid = np.stack(np.meshgrid(*(np.arange(a, b) for a, b in zip(lo, hi)), indexing='ij'), -1).reshape(-1, 3)
dist = cKDTree(grid + rng.uniform(.03, .97, grid.shape)).query(coords, k=2)[0]
crack = (dist[:, 1] - dist[:, 0]).reshape(ph.shape)
spot = .68 + .32 * np.sin(px * 27 + ph * 21 + np.sin(pf * 17))
strength = torso * np.clip(flesh * 1.4, 0, 1) * (1 - bone)
core = np.exp(-((crack / (.034 + .009 * spot)) ** 2)) * strength * spot
rim = np.exp(-((crack / (.085 + .013 * spot)) ** 2)) * strength
glow = core  # the paint's own orange specks are mostly lit bone: only the rest-space cracks glow
up = lambda m: np.asarray(Image.fromarray(np.asarray(m, np.float32)).resize((2048, 2048), Image.BILINEAR))[..., None]
rim2, hot2 = up(rim), up(core)
col = col * (1 - .5 * rim2) + np.array([200, 50, 14]) * .5 * rim2
col = col * (1 - hot2) + np.array([255, 150, 45]) * hot2
heat = np.clip(core * 1.3, 0, 1)
rgb = np.asarray(Image.fromarray(np.uint8(np.clip(col, 0, 255))).resize((1024, 1024), Image.LANCZOS), np.float32) / 255
lum = rgb @ np.array([.2126, .7152, .0722], np.float32)
print('surface shares: flesh %.1f%% chitin %.1f%% bone %.1f%% seams %.2f%%' % tuple(
    100 * float(np.mean(w[cov1k] > .5)) for w in (flesh, chitin, bone, glow)))
print('emission footprint %.2f%%' % (100 * float(np.mean(glow[cov1k] > .25))))
write(col, 'base')
write(glow * 255, 'emission')
normal = np.asarray(load('normal', 1024, 'RGB'), np.float32) / 127.5 - 1
normal[..., 1] *= -1
normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-4)
write((normal + 1) * 127.5, 'normal')
rough_p = np.asarray(load('roughness', 1024, 'L'), np.float32) / 255
ao = np.asarray(Image.open(tex / 'body_ao.png').convert('L').resize((1024, 1024)), np.float32)
rough = np.clip(flesh * (.45 * rough_p + .55 * .74) + chitin * (.45 * rough_p + .55 * .46) + bone * .52
                + (1 - np.clip(flesh + chitin + bone, 0, 1)) * (.5 * rough_p + .5 * .62), .3, .92)
write(np.stack([ao, rough * 255, np.zeros_like(rough)], -1), 'orm')
mask = np.stack([flesh, chitin, gaussian_filter(np.clip(heat * 1.5, 0, 1), .4), np.zeros_like(flesh)], -1)
write(mask * 255, 'region_mask')

SKINS = ['hh_brood_a', 'hh_brood_b', 'hh_brood_c', 'hh_brood_d', 'hh_brood_mother']
# Tier looks (H-3: one paint; flesh, chitin and seams differ by ramp): (shadow, light) sRGB 0-255 per region.
# H-61 (2026-11-25): green only on C, D and the Mother, as a weak sickly yellow-green brood bile (hue about 74 degrees,
# saturation about .55), not the cyan-leaning tech green; D's and the Mother's seams keep their dark flesh colour
# except at the hottest crack cores (SEAM_POWER), so flesh and chitin dominate. Flesh dark red-maroon, chitin
# near-black purple.
LOOK = {
    'hh_brood_b': {'flesh': ([40, 4, 12], [150, 30, 48]), 'chitin': ([14, 8, 20], [92, 62, 112]),
                   'seam': ([150, 80, 10], [255, 225, 110])},
    'hh_brood_c': {'flesh': ([24, 12, 20], [110, 58, 80]), 'chitin': ([9, 6, 14], [72, 58, 96]),
                   'seam': ([34, 26, 14], [165, 190, 85])},
    'hh_brood_d': {'flesh': ([40, 8, 20], [146, 46, 72]), 'chitin': ([12, 7, 16], [84, 56, 96]),
                   'seam': ([36, 10, 16], [150, 172, 80])},
    'hh_brood_mother': {'flesh': ([46, 6, 10], [172, 40, 38]), 'chitin': ([10, 6, 12], [84, 56, 74]),
                        'seam': ([40, 8, 12], [160, 182, 84])},
}
SEAM_POWER = {'hh_brood_c': 1.2, 'hh_brood_d': 2.4, 'hh_brood_mother': 2.4}
weights = [flesh, chitin, mask[..., 2]]
keys = ['flesh', 'chitin', 'seam']
variants, report = {}, {}
for name in SKINS:
    ramps = []
    for ch, w in enumerate(weights):
        use = w * cov1k
        if name == 'hh_brood_a':
            target = rgb
        else:
            lo, hi = np.percentile(lum[use > .8], [1, 99])
            level = np.clip((lum - lo) / max(.04, hi - lo), 0, 1)
            dark, light = (np.array(c, np.float32) / 255 for c in LOOK[name][keys[ch]])
            power = SEAM_POWER.get(name, .85) if keys[ch] == 'seam' else .85
            target = dark + (light - dark) * level[..., None] ** power
        fitted, err = fit_ramps(rgb, {name: target}, use, core_threshold=.80)
        ramps.append(fitted[name]); report[f'{name}/{keys[ch]}'] = err
    variants[name] = ramps
cfg = {'variants': SKINS, 'materials': [{'base': 'Body', 'prefix': 'HesperBody', 'mask': 'body_region_mask.png',
                                         'ramps': variants}]}
(tex / 'body_ramps.json').write_text(json.dumps(cfg, indent=1) + '\n')
print('RAMP_FIT', json.dumps(report))
print('PAINT_DONE')
