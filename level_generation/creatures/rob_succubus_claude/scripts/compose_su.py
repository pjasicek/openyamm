"""Succubus texture set from the 4K Meshy paint (su_retex_body_v1) on the witch's UV layout (the same upload mesh,
rob_witch_claude/work/uv_v1_faces.npz; after rob_witch_claude/scripts/compose_wi.py). Colour 4K -> 2K Lanczos once;
normal and ORM 1K from this paint, padded into the gutters; ORM = (AO from the witch's bake, roughness, metallic 0).
--stage raw    writes textures/su_raw.png (for grade_basecolor.py) and the 1K normal/ORM.
--stage final  reads textures/su_raw_graded.png and writes textures/su_basecolor.png.
Run with the gltf venv python."""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage
HERE = Path(__file__).resolve().parents[1]
WITCH = HERE.parent / 'rob_witch_claude'
T = HERE / 'textures'; T.mkdir(exist_ok=True)
D = np.load(WITCH / 'work/uv_v1_faces.npz')
STAGE = sys.argv[sys.argv.index('--stage') + 1]
JOB = HERE / 'meshy/su_retex_body_v1'
part, P, UV = D['part'].copy(), D['P'], D['UV']


def raster(faces, values, size):
    im = Image.new('I', (size, size)); d = ImageDraw.Draw(im)
    for f, v in zip(faces, values):
        d.polygon([(float(u * size), float((1 - w) * size)) for u, w in UV[f]], fill=int(v))
    return np.asarray(im)


def pad(img, cov):
    _, (iy, ix) = ndimage.distance_transform_edt(~cov, return_indices=True)
    return img[iy, ix]


faces = np.arange(len(part))
if STAGE == 'raw':
    lab = raster(faces, faces + 1, 2048); cov = lab > 0
    col = np.asarray(Image.open(JOB / 'texture_urls_0_base_color.png').convert('RGB').resize((2048, 2048), Image.LANCZOS))
    Image.fromarray(pad(col, cov)).save(T / 'su_raw.png')
    np.save(HERE / 'work/su_labels.npy', lab)
    lab1 = raster(faces, faces + 1, 1024); cov1 = lab1 > 0
    nm = np.asarray(Image.open(JOB / 'texture_urls_0_normal.png').convert('RGB').resize((1024, 1024), Image.LANCZOS))
    rg = np.asarray(Image.open(JOB / 'texture_urls_0_roughness.png').convert('L').resize((1024, 1024), Image.LANCZOS))
    ao = np.asarray(Image.open(WITCH / 'textures/wi_ao.png').convert('L').resize((1024, 1024), Image.LANCZOS))
    Image.fromarray(pad(nm, cov1)).save(T / 'su_normal_1k.png')
    Image.merge('RGB', [Image.fromarray(pad(ao, cov1)), Image.fromarray(pad(np.maximum(rg, 110), cov1)),
                        Image.new('L', (1024, 1024), 0)]).save(T / 'su_metal_rough_1k.png')
    print('RAW atlas', round(float(cov.mean()) * 100, 1))
    sys.exit()
col = np.asarray(Image.open(T / 'su_raw_graded.png').convert('RGB'))
lab = np.load(HERE / 'work/su_labels.npy') - 1; cov = lab >= 0
Image.fromarray(pad(col, cov)).save(T / 'su_basecolor.png')
print('FINAL', T / 'su_basecolor.png')
