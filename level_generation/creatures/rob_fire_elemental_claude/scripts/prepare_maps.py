"""Runtime maps of one tier's Meshy retexture on the locked uv_v1 layout (TEXTURE_QUALITY_PASS.md §3 steps 4-5; copied from rob_winged_priest_claude):
colour 4K -> 2K once (Lanczos), normal 4K -> 1K (Meshy's convention; prepare_actor_glb.py converts), metal/rough 1K
(G roughness, B metal 0: the creature shader darkens metal without specular). Grading and the gutter re-fill run after
this (grade_basecolor.py, gutter_fill.py). Usage: prepare_maps.py <meshy dir> <out prefix>"""
import sys
import numpy as np
from PIL import Image

src, out = sys.argv[1], sys.argv[2]
Image.MAX_IMAGE_PIXELS = None
col = Image.open(f'{src}/texture_urls_0_base_color.png').convert('RGB')
assert col.size == (4096, 4096), col.size
col.resize((2048, 2048), Image.LANCZOS).save(f'{out}_basecolor.png')
Image.open(f'{src}/texture_urls_0_normal.png').convert('RGB').resize((1024, 1024), Image.LANCZOS).save(
    f'{out}_normal.png')
rough = np.asarray(Image.open(f'{src}/texture_urls_0_roughness.png').convert('L').resize((1024, 1024), Image.LANCZOS))
mr = np.zeros((1024, 1024, 3), np.uint8)
mr[..., 0] = 255
mr[..., 1] = rough
Image.fromarray(mr).save(f'{out}_metal_rough.png')
print('MAPS', out, 'roughness p10/p50/p90', np.percentile(rough, [10, 50, 90]).tolist())
