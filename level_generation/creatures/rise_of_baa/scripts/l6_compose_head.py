#!/usr/bin/env python3
"""Lane L6: 1K head texture set of one tier from its 4K Meshy head retexture on the head layout work/uv_head1.npz
(texpass_head.json; TEXTURE_QUALITY_PASS.md section 0), after rob_soldier_claude/scripts/compose_head.py:
- colour 4K -> 1K once (Lanczos), gutters padded;
- normal 4K -> 1K (glTF +y up, tilt p90 matched to the base's normal map as l6_compose.py, never raised);
- metal/roughness 1K (R = head AO textures/tp_head_ao_1k.png, G = roughness floored at 128, B = 0);
- the body's gentle grade (grade_basecolor.py --fine 1.0 --local 0.3 --ao-strength 0.5 --contrast 1.06
  --saturation 1.15, as l6_compose.py);
- neck seam: the head's skin luminance matched to the body's graded paint textures/rob_<body tier>_raw_graded.png
  across the seam (l6_headlib.seam_gain: head texels within 8 mm of the body surface, skin on both sides, median
  luminance body / head, clipped 0.6-1.6; under 40 pairs gain 1), applied to the head's skin texels only (goblin
  lesson: skin luminance only, the colour comes from the shared ramps);
- or, by default ("seam": "auto" or no key in scripts/head_split.json) when the seam's skin medians differ by more
  than 3 in a or b (coordinator 2026-12-11: one skin across the neck), and always where it says "seam": "lab"
  (crossbowman, prophet: the head skin must land on the body's skin in L, a and b; skin is no ramp region there), and
  "seam": "luminance" keeps the gain only; the head's skin texels moved by
  the Lab offset body - head of the seam's skin medians (l6_headlib.seam_skin_lab / apply_skin_lab; dL clipped to
  +-25, da and db to +-15);
- report: the seam's skin Lab on both sides before and after (seam.lab_before / lab_after).

Usage: l6_compose_head.py <family> <tier> <meshy job dir, relative to the project> [--prefix rob_head] [--body <tier>]
Writes textures/<prefix>_<t>_raw.png, _raw_graded.png (seam gain in), _normal_1k.png, _metal_rough_1k.png,
_compose.json."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import l6_headlib as HL  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument('family')
ap.add_argument('tier')
ap.add_argument('job')
ap.add_argument('--prefix', default='rob_head')
ap.add_argument('--body', help='body paint tier the seam is matched to (default: the same letter)')
a = ap.parse_args()
H = HL.Head(a.family)
HERE = H.P
sys.path.insert(0, str(HL.CREATURES.parents[1] / 'tools'))
import normal_map_convention as NM  # noqa: E402

job = (HERE / a.job).resolve()
T = HERE / 'textures'
S = 1024
name = f'{a.prefix}_{a.tier}'
tri_id, _ = H.raster(S)
cov = tri_id >= 0
AO = T / 'tp_head_ao_1k.png'
texlib = H.texlib


def load(path, mode='RGB'):
    img = Image.open(path).convert(mode)
    if img.size != (S, S):
        img = img.resize((S, S), Image.Resampling.LANCZOS)
    return np.asarray(img, np.float32)


def base_normal():
    """The base's LOD0 normal map (l6_compose.py's tilt reference), base/textures/base_normal.png."""
    path = HERE / 'base' / 'textures' / 'base_normal.png'
    if not path.exists():
        import tp  # noqa: E402
        path.parent.mkdir(parents=True, exist_ok=True)
        g = tp.Glb(HERE / 'base' / f'{tp.CFG["targets"][0][1]}.glb')
        mesh = g.doc['meshes'][tp.mesh_index(g.doc, tp.CFG['layout_meshes'][0])]
        g.image(tp.material_images(g.doc, mesh['primitives'][0]['material'])['normal']).convert('RGB').save(path)
    return np.asarray(Image.open(path).convert('RGB'), np.float32) / 127.5 - 1


report = {'family': a.family, 'tier': a.tier, 'prefix': a.prefix, 'job': str(job.relative_to(HERE)),
          'layout': 'work/uv_head1.npz'}
report['meshy_size'] = list(Image.open(job / 'texture_urls_0_base_color.png').size)
col = load(job / 'texture_urls_0_base_color.png')
Image.fromarray(texlib.pad(col, cov).round().astype(np.uint8)).save(T / f'{name}_raw.png')

big = np.asarray(Image.open(job / 'texture_urls_0_normal.png').convert('RGB'), np.float32) / 127.5 - 1
conv = NM.measure(np.clip((big + 1) * 127.5, 0, 255).astype(np.uint8))
if conv < -0.1:
    big[..., 1] *= -1
cov_big = np.asarray(Image.fromarray(cov.astype(np.uint8) * 255).resize(big.shape[:2][::-1], Image.NEAREST)) > 0
target = float(np.percentile(np.linalg.norm(base_normal()[..., :2], axis=-1), 90))
current = float(np.percentile(np.linalg.norm(big[..., :2], axis=-1)[cov_big], 90))
k = min(1.0, target / max(current, 1e-6))
big[..., :2] *= k
big[..., 2] = np.sqrt(np.clip(1 - (big[..., :2] ** 2).sum(-1), 0.0025, 1))
big /= np.linalg.norm(big, axis=-1, keepdims=True)
nimg = Image.fromarray(np.clip((big + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)).resize((S, S), Image.Resampling.LANCZOS)
n = np.asarray(nimg, np.float32) / 127.5 - 1
n = texlib.pad(n, cov)
nimg = Image.fromarray(np.clip((n + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8))
nimg.save(T / f'{name}_normal_1k.png')
report['normal'] = {'meshy_convention': round(conv, 3), 'out_convention': round(NM.measure(np.asarray(nimg)), 3),
                    'base_p90_tilt': round(target, 3), 'paint_p90_tilt': round(current, 3), 'scale': round(k, 3)}

rough = load(job / 'texture_urls_0_roughness.png', 'L')
ao = load(AO, 'L')
mr = np.stack([ao, np.maximum(rough, 128), np.zeros_like(ao)], -1)
Image.fromarray(texlib.pad(mr, cov).round().astype(np.uint8)).save(T / f'{name}_metal_rough_1k.png')
report['roughness_p50'] = float(np.median(rough[cov]))

subprocess.run([sys.executable, str(HL.CREATURES / 'claude_shared' / 'grade_basecolor.py'), '--ao', str(AO),
                '--fine', '1.0', '--local', '0.3', '--ao-strength', '0.5', '--contrast', '1.06', '--saturation', '1.15',
                str(T / f'{name}_raw.png')], check=True)
report['grade'] = 'fine 1.0 local 0.3 ao 0.5 contrast 1.06 saturation 1.15'

graded = np.asarray(Image.open(T / f'{name}_raw_graded.png').convert('RGB'))
body_tier = a.body or a.tier
hs_cfg = json.load(open(HERE / 'scripts' / 'head_split.json'))
# head_split.json "skin_val_max" (a number, or per tier): the seam shift's skin mask value bound (default 0.95)
val_max = hs_cfg.get('skin_val_max')
if isinstance(val_max, dict):
    val_max = val_max.get(a.tier)
if val_max is not None:
    report['skin_val_max'] = val_max
# "seam_ref": "preview" (a family whose head paints are per tier and whose head keeps its skin out of the skin ramp,
# head_regions without the skin region): the reference is the body as the game shows it, rob_<t>_preview.png (the
# shader's ramp mix at 2K), so the head's own skin lands on the ramped body skin (recruit: its skin ramps step from
# brown to peach, and a ramped head face broke into patches)
ramp_ref = hs_cfg.get('seam_ref') == 'preview'
body = np.asarray(Image.open(T / f'rob_{body_tier}_{"preview" if ramp_ref else "raw_graded"}.png').convert('RGB'))
mode = json.load(open(HERE / 'scripts' / 'head_split.json')).get('seam', 'auto')
r1 = lambda v: None if v is None else [round(float(x), 1) for x in v]  # noqa: E731
area = None if ramp_ref else HL.body_skin_area(H, body_tier, graded.shape[0])
fix_area = cov if area is None else cov & area  # where the skin correction may act (feathered by skin_mask)
head_skin = json.load(open(HERE / 'scripts' / 'head_split.json')).get('head_skin')
if head_skin is not None and 'hue_max' not in head_skin:
    head_skin = head_skin.get(a.tier)  # per tier: {"a": {...}, "b": {...}}
if head_skin is not None and area is not None:
    # the head's skin region by l6_head_regions.py's head_skin bounds: the correction acts on exactly the texels the
    # skin ramp will take (the body's own skin channel is patchy on the face; texels left bright outside it hit the
    # ramp's pale top end)
    hh, ss, vv = HL.hsv(graded)
    fix_area = cov & ((hh <= head_skin['hue_max']) | (hh >= 345)) & (ss >= head_skin['sat_min'])
    fix_area &= (vv >= head_skin['val_min']) & (vv <= 0.98)
hlab, blab, pairs = HL.face_skin_lab(H, graded, body, area)
ref = 'face' if area is None else 'face (body skin region)'
if hlab is None:
    hlab, blab, pairs = HL.seam_skin_lab(H, graded, body)
    ref = 'seam'
asked = mode
if mode == 'auto':
    mode = 'lab' if hlab is not None and np.abs(blab[1:] - hlab[1:]).max() > 3 else 'luminance'
seam = {'mode': mode, 'asked': asked, 'reference': ref, 'skin_pairs': pairs}
if hlab is None:
    seam['note'] = 'fewer than 40 skin pairs on the face and at the seam: head skin unchanged'
    out, skin_share = graded, 0.0
elif area is not None:
    # the skin is a ramp region: L median and spread (p10-p90) to the body face skin's, so the head skin falls in the
    # ramp's luminance range; a and b shifted too (the ramp sets the colour, this keeps the raw paint consistent)
    hq, bq = HL.face_skin_spread(H, graded, body, area)
    k = float(np.clip((bq[2] - bq[0]) / max(hq[2] - hq[0], 1e-3), 0.5, 1.5))
    shift = np.clip(blab - hlab, [-25, -15, -15], [25, 15, 15])
    out, skin_share = HL.apply_skin_lab(graded, fix_area, shift, (float(hq[1]), float(bq[1]), k), val_max)
    seam.update(mode='ramp', lab_shift=[round(float(v), 2) for v in shift], l_scale=round(k, 3),
                l_p10_50_90_before={'head': r1(hq), 'body': r1(bq)})
elif mode == 'lab':
    shift = np.clip(blab - hlab, [-25, -15, -15], [25, 15, 15])
    out, skin_share = HL.apply_skin_lab(graded, fix_area, shift, val_max=val_max)
    seam['lab_shift'] = [round(float(v), 2) for v in shift]
else:
    lum = lambda lab: HL.to_linear(HL.lab_to_rgb(np.asarray(lab)[None, None])[0, 0]) @ HL.LUMA  # noqa: E731
    gain = float(np.clip(lum(blab) / max(lum(hlab), 1e-6), 0.6, 1.6))
    out, skin_share = HL.apply_skin_gain(graded, fix_area, gain)
    seam['gain'] = round(gain, 4)
out = texlib.pad(out.astype(np.float32), cov).round().astype(np.uint8)
Image.fromarray(out).save(T / f'{name}_raw_graded.png')
fh, fb, fp = HL.face_skin_lab(H, out, body, area)
sh0, sb, sp = HL.seam_skin_lab(H, graded, body)
sh1, _, _ = HL.seam_skin_lab(H, out, body)
fref = ref != 'seam'
seam.update(face_lab_before={'head': r1(hlab if fref else None), 'body': r1(blab if fref else None)},
            face_lab_after={'head': r1(fh), 'body': r1(fb), 'pairs': fp},
            neck_seam_lab_before={'head': r1(sh0), 'body': r1(sb), 'pairs': sp},
            neck_seam_lab_after={'head': r1(sh1), 'body': r1(sb)},
            body_paint=f'rob_{body_tier}_{"preview" if ramp_ref else "raw_graded"}.png',
            skin_share_of_head=round(skin_share, 3))
report['seam'] = seam
json.dump(report, open(T / f'{name}_compose.json', 'w'), indent=1)
print('COMPOSED HEAD', json.dumps(report))
