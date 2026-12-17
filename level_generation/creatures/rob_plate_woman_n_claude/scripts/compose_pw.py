"""Plate woman texture sets from the 4K Meshy paints, one per tier on its own layout UV_<T> (TEXTURE_QUALITY_PASS.md;
after rob_witch_claude/scripts/compose_wi.py). The tiers differ in pattern and geometry, so each has its own base
colour, normal and ORM.
--stage raw   --tier a|b|c  colour 4K -> 2K Lanczos once -> textures/pw_<t>_raw.png (for grade_basecolor.py); normal
              and ORM at 1K (ORM = (AO 255, roughness, metallic), Meshy's own maps), gutters padded.
--stage final --tier a|b|c  reads textures/pw_<t>_raw_graded.png, applies the tier's paint grade (C: Maestro's darker
              gunmetal thighs and maroon crotch flap, the reviewers' note) and writes textures/pw_<t>_basecolor.png,
              gutters re-filled from the nearest island texel (gutter_fill.pad, last).
Coverage from work/head_tris_<t>.npz (`bu` = UV_<T> of every tier face). Run with the gltf venv python."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE.parents[0] / 'claude_shared'))
from gutter_fill import coverage, pad  # noqa: E402
T = HERE / 'textures'; T.mkdir(exist_ok=True)
STAGE = sys.argv[sys.argv.index('--stage') + 1]
TIER = sys.argv[sys.argv.index('--tier') + 1]
JOB = HERE / f'meshy/pw_retex_body_{TIER}_v1'
D = np.load(HERE / f'work/head_tris_{TIER}.npz')
tri_uv = D['bu'].copy(); tri_uv[..., 1] = 1 - tri_uv[..., 1]       # glTF v-down, as gutter_fill expects
part, P = D['part'], D['p']


def find(key):
    c = sorted(JOB.glob(f'*{key}*.png'))
    if not c: raise FileNotFoundError(f'{JOB}/*{key}*.png')
    return c[0]


if STAGE == 'raw':
    cov2 = coverage(tri_uv, 2048, 2048); cov1 = coverage(tri_uv, 1024, 1024)
    col = np.asarray(Image.open(find('base_color')).convert('RGB').resize((2048, 2048), Image.LANCZOS))
    Image.fromarray(pad(col, cov2)).save(T / f'pw_{TIER}_raw.png')
    nm = np.asarray(Image.open(find('normal')).convert('RGB').resize((1024, 1024), Image.LANCZOS))
    Image.fromarray(pad(nm, cov1)).save(T / f'pw_{TIER}_normal_1k.png')
    rg = np.asarray(Image.open(find('roughness')).convert('L').resize((1024, 1024), Image.LANCZOS))
    try:
        mt = np.asarray(Image.open(find('metallic')).convert('L').resize((1024, 1024), Image.LANCZOS))
    except FileNotFoundError:
        mt = np.zeros_like(rg)
    orm = np.dstack([np.full_like(rg, 255), np.maximum(rg, 60), mt])
    Image.fromarray(pad(orm, cov1)).save(T / f'pw_{TIER}_metal_rough_1k.png')
    print('RAW', TIER, 'atlas', round(float(cov2.mean()) * 100, 1), 'rough median', int(np.median(rg[cov1])),
          'metal median', int(np.median(mt[cov1])))
    sys.exit()
# ---- final
col = np.asarray(Image.open(T / f'pw_{TIER}_raw_graded.png').convert('RGB')).astype(np.float32) / 255
cov = coverage(tri_uv, 2048, 2048)
if TIER == 'c':
    # texel -> face part and height (raster of the face index over UV_C)
    from PIL import ImageDraw
    im = Image.new('I', (2048, 2048)); dr = ImageDraw.Draw(im)
    for f in range(len(tri_uv)):
        dr.polygon([(float(u * 2048), float(v * 2048)) for u, v in tri_uv[f]], fill=f + 1)
    lab = np.asarray(im) - 1; ok = lab >= 0; fl = np.where(ok, lab, 0)
    cz = P.mean(1)[:, 2]; cx = P.mean(1)[:, 0]; cy = P.mean(1)[:, 1]
    zt = np.where(ok, cz[fl], 9); pt = np.where(ok, part[fl], 0)
    hsv = np.asarray(Image.fromarray((col * 255).round().astype(np.uint8)).convert('HSV')).astype(np.float32) / 255
    sat, val = hsv[..., 1], hsv[..., 2]
    # per-texel bind position (barycentric inside the face that covers the texel centre)
    gy, gx = np.nonzero(ok)
    q = np.stack([(gx + 0.5) / 2048, (gy + 0.5) / 2048], 1)
    f = fl[gy, gx]
    a_, b_, c_ = tri_uv[f, 0], tri_uv[f, 1], tri_uv[f, 2]
    v0, v1, v2 = b_ - a_, c_ - a_, q - a_
    den = v0[:, 0] * v1[:, 1] - v1[:, 0] * v0[:, 1]
    den = np.where(np.abs(den) < 1e-12, 1e-12, den)
    w1 = (v2[:, 0] * v1[:, 1] - v1[:, 0] * v2[:, 1]) / den
    w2 = (v0[:, 0] * v2[:, 1] - v2[:, 0] * v0[:, 1]) / den
    bw = np.clip(np.stack([1 - w1 - w2, w1, w2], 1), 0, 1)
    bw /= np.maximum(bw.sum(1, keepdims=True), 1e-6)
    ztx = np.full((2048, 2048), 9.0, np.float32)
    ztx[gy, gx] = (P[f][:, :, 2] * bw).sum(1)
    # thighs (the body between the mail skirt's hem and the knee cops): unsaturated steel -> darker gunmetal (value
    # x0.62, a cool tint, Maestro's darker cuisses); gold trim (saturated) stays. Audit F5 (2026-12-12): the cut was
    # per face centre at z -0.05, which drew the triangles' sawtooth (grey teeth over the dark lower thigh) half way
    # down the thigh: now per texel, from the knee cops (fading in over -0.35 .. -0.33) up to the hem (fading out over
    # +0.01 .. +0.04, under the skirt), and the saturation limit is soft (0.25 .. 0.35)
    def ramp(x, lo, hi):
        return np.clip((x - lo) / (hi - lo), 0, 1)
    thw = (ok & np.isin(pt, [1, 5])) * ramp(ztx, -0.35, -0.33) * (1 - ramp(ztx, 0.01, 0.04)) * (1 - ramp(sat, 0.25, 0.35))
    thigh = thw > 0
    gun = np.array([0.80, 0.84, 0.92], np.float32)
    col = col * (1 - thw[..., None]) + np.clip(col * 0.62 * gun, 0, 1) * thw[..., None]
    # crotch flap: the maroon grade of the mail skirt's front centre panel (part 23, |x| < 0.07, front half) is gone
    # (audit F5, 2026-12-12, blocker): it recoloured the panel's gold chain mail itself, half of it by a saturation
    # threshold, and read as a red bloodstain on the groin; the master (tier_c/01_front.png) and the back of the same
    # skirt have gold mail, which Meshy painted there. Maestro's maroon cloth flap has no geometry on this model.
    flap = np.zeros_like(ok)
    print('GRADE c thigh texels', int(thigh.sum()), 'flap texels', int(flap.sum()))
out = pad((col * 255).round().astype(np.uint8), cov)
Image.fromarray(out).save(T / f'pw_{TIER}_basecolor.png')
print('FINAL', TIER, 'atlas', round(float(cov.mean()) * 100, 1))
