#!/usr/bin/env python3
"""Bear texture set from the 4K Meshy paint on the locked uv_atlas layout (TEXTURE_QUALITY_PASS.md §0 step 6, the
Rise of Baa rule "keep Meshy's detail"). One look, no tiers, no region mask. Run with the gltf venv python.

  colour: 4K -> 2K Lanczos once, then grade_basecolor.py gently (AO 0.45, local contrast 0.3, fine detail kept whole
          --fine 1.0, contrast 1.05, saturation 1.0) -> textures/bear_basecolor.png
  normal: Meshy's at full strength, 4K -> 2K Lanczos (fur by paint and normal) -> textures/bear_normal.png
  metal/roughness 1K: R = AO, G = Meshy roughness (at least 0.7: fur is matte), B = 0 (no metal)
          -> textures/bear_metal_rough.png
  every map: nearest-texel gutter re-fill last (gutter_fill.pad on the UV coverage).
Then detail_ratio.py of the shipped colour against the raw paint.

    compose_bear.py <meshy job dir> <uv.npz> <ao.png>
"""
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parents[1]
CS = HERE.parents[0] / 'claude_shared'
sys.path.insert(0, str(CS))
from gutter_fill import coverage, pad  # noqa: E402

JOB, NPZ, AO = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
T = HERE / 'textures'
T.mkdir(exist_ok=True)
uv = np.load(NPZ)['uv'].astype(np.float64)
uv[..., 1] = 1.0 - uv[..., 1]                   # Blender v-up -> glTF v-down
cov = {s: coverage(uv, s, s) for s in (1024, 2048)}


def load(name, size, mode='RGB'):
    im = Image.open(JOB / name).convert(mode)
    print('IN', name, im.size, flush=True)
    return np.asarray(im.resize((size, size), Image.LANCZOS) if im.size[0] != size else im)


raw = load('texture_urls_0_base_color.png', 2048)
Image.fromarray(pad(raw, cov[2048])).save(T / 'bear_raw.png')
nrm = load('texture_urls_0_normal.png', 2048)
Image.fromarray(pad(nrm, cov[2048])).save(T / 'bear_normal.png')
rgh = load('texture_urls_0_roughness.png', 1024, 'L')
ao1 = np.asarray(Image.open(AO).convert('L').resize((1024, 1024), Image.LANCZOS))
orm = np.dstack([ao1, np.maximum(rgh, 180), np.zeros_like(rgh)]).astype(np.uint8)
Image.fromarray(pad(orm, cov[1024])).save(T / 'bear_metal_rough.png')
r = subprocess.run([sys.executable, str(CS / 'grade_basecolor.py'), '--ao', str(AO), '--ao-strength', '0.45',
                    '--local', '0.3', '--fine', '1.0', '--contrast', '1.05', '--saturation', '1.0',
                    str(T / 'bear_raw.png')], capture_output=True, text=True)
print('GRADE', (r.stdout + r.stderr).strip().splitlines()[-1][:200] if (r.stdout + r.stderr).strip() else r.returncode)
graded = np.asarray(Image.open(T / 'bear_raw_graded.png').convert('RGB'))
Image.fromarray(pad(graded, cov[2048])).save(T / 'bear_basecolor.png')
Image.fromarray((cov[2048] * 255).astype(np.uint8)).save(T / 'bear_coverage.png')
print('ATLAS', round(float(cov[2048].mean()) * 100, 1), '%')
d = subprocess.run([sys.executable, str(HERE.parents[0] / 'rise_of_baa' / 'scripts' / 'detail_ratio.py'),
                    str(JOB / 'texture_urls_0_base_color.png'), str(T / 'bear_basecolor.png'),
                    str(T / 'bear_coverage.png')], capture_output=True, text=True)
print('DETAIL', (d.stdout + d.stderr).strip()[-600:])
