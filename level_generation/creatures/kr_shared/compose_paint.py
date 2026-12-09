"""Compose a Meshy 4K paint on a locked Kore layout (lane C; TEXTURE_QUALITY_PASS.md, lanes/C.md 6.2 steps 3 and 5),
the shared part of the projects' compose steps (C-02's compose.py is the pattern). Plain python3:

    import compose_paint
    compose_paint.main(project, layout, job, material, family, skins, regions_of[, dst])

Writes <project>/textures/ (or `dst`): base.png (downsampled once from 4K to 2K, graded gently: fine 1.0, local 0.3, AO 0.5,
contrast 1.06, saturation 1.15), orm.png (R AO, G roughness, B metallic 0; 1K), normal.png (glTF +y up, 1K), mask.png
(one channel per region of the palette family, padded and feathered; 1K), variants.json (the palette's ramps for every
skin, measured on the graded paint's luminance per region) and regions.json; the nearest-texel gutter fill last.

`regions_of(context)` returns one boolean (S, S) mask per region of the family, in the family's order. `context` holds
the 2K raster: `face` (painted face per texel, -1 outside), `covered`, `colour` (graded RGB 0..1), `hue` (degrees),
`sat`, `val`, `piece` (a connected piece id per painted face, from the layout's welded triangles), `bone` (bone name per
painted face) and `centre` (the face centres, Blender coordinates).
"""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

HERE = Path(__file__).resolve().parent
SHARED = HERE.parent / 'claude_shared'
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(SHARED))
import palette  # noqa: E402
from texels import pad, raster  # noqa: E402

SIZE = 2048


def pieces(tri):
    n = int(tri.max()) + 1
    graph = coo_matrix((np.ones(len(tri) * 3), (np.r_[tri[:, 0], tri[:, 1], tri[:, 2]],
                                                 np.r_[tri[:, 1], tri[:, 2], tri[:, 0]])), shape=(n, n))
    _, label = connected_components(graph, directed=False)
    return label[tri[:, 0]]


def piece_stat(context, mask_of_texels):
    """Fraction of each piece's covered texels where mask_of_texels holds."""
    face, covered = context['face'], context['covered']
    piece_of_texel = np.where(covered, context['piece'][np.maximum(face, 0)], -1)
    count = np.bincount(piece_of_texel[covered], minlength=context['piece'].max() + 1)
    hits = np.bincount(piece_of_texel[covered & mask_of_texels], minlength=context['piece'].max() + 1)
    return hits / np.maximum(count, 1), piece_of_texel


def main(project, layout_name, job_name, material, family, skins, regions_of, dst=None):
    project = Path(project)
    layout = project / 'work' / layout_name
    job = project / 'meshy' / job_name
    dst = Path(dst) if dst else project / 'textures'      # a rigid part keeps its own folder (textures_<part>)
    dst.mkdir(exist_ok=True)
    atlas = np.load(layout / 'layout.npz')
    primary = atlas['primary']
    uv = atlas['uv'][primary]
    np.savez_compressed(layout / 'primary_uv.npz', uv=uv)
    groups = json.loads((layout / 'groups.json').read_text())
    bone = np.array([groups[int(b)] if 0 <= int(b) < len(groups) else '' for b in atlas['bone'][primary]])
    face, _ = raster(uv, SIZE)
    covered = face >= 0

    def source(name, mode, resolution=SIZE):
        with Image.open(job / f'texture_urls_0_{name}.png') as image:
            return np.asarray(image.convert(mode).resize((resolution, resolution), Image.Resampling.LANCZOS),
                              np.float32) / 255

    def save(name, values, resolution=SIZE):
        full = pad(np.clip(values, 0, 1), covered)
        image = Image.fromarray(np.rint(full * 255).astype(np.uint8))
        if resolution != SIZE:
            image = image.resize((resolution, resolution), Image.Resampling.LANCZOS)
        image.save(dst / f'{name}.png')

    save('base', source('base_color', 'RGB'))
    subprocess.run([sys.executable, str(SHARED / 'grade_basecolor.py'), '--ao', str(layout / 'ao.png'), '--fine', '1.0',
                    '--local', '0.3', '--ao-strength', '0.5', '--contrast', '1.06', '--saturation', '1.15',
                    str(dst / 'base.png')], check=True)
    colour = np.asarray(Image.open(dst / 'base_graded.png').convert('RGB'), np.float32) / 255
    hsv = np.asarray(Image.fromarray(np.rint(colour * 255).astype(np.uint8)).convert('HSV'), np.float32) / 255
    context = {'face': face, 'covered': covered, 'colour': colour, 'hue': hsv[..., 0] * 360, 'sat': hsv[..., 1],
               'val': hsv[..., 2], 'piece': pieces(atlas['tri'][primary]), 'bone': bone,
               'centre': atlas['xyz'][primary].mean(1)}
    masks = [m & covered for m in regions_of(context)]
    regions = np.stack(masks, axis=-1).astype(np.float32)
    regions = pad(regions, covered)
    if regions.shape[-1] < 3:              # PIL takes RGB or RGBA: a one- or two-region family pads with zeros
        regions = np.concatenate([regions, np.zeros(regions.shape[:2] + (3 - regions.shape[-1],), np.float32)], -1)
    feathered = Image.fromarray(np.rint(regions * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.8))
    regions = np.asarray(feathered, np.float32) / 255

    roughness = np.clip(source('roughness', 'L'), 0.35, 0.9)
    with Image.open(layout / 'ao.png') as image:
        ao = np.asarray(image.convert('L').resize((SIZE, SIZE), Image.Resampling.BILINEAR), np.float32) / 255
    save('orm', np.stack((ao, roughness, np.zeros_like(ao)), axis=-1), 1024)
    normal = source('normal', 'RGB') * 2 - 1
    normal[..., 1] *= -1                       # Meshy +y down -> glTF +y up
    normal /= np.maximum(np.linalg.norm(normal, axis=-1, keepdims=True), 1e-3)
    save('normal', normal * 0.5 + 0.5, 1024)
    save('mask', regions, 1024)
    save('base', colour)

    lum = (np.where(colour <= 0.04045, colour / 12.92, ((colour + 0.055) / 1.055) ** 2.4)
           @ np.array([0.2126, 0.7152, 0.0722]))
    ranges = [palette.region_range(lum, masks[c].astype(np.float32)) for c in range(len(masks))]
    pal = palette.load()
    ramps = {skin: palette.skin_ramps(family, skin, ranges, pal) for skin in skins}
    (dst / 'variants.json').write_text(json.dumps({'variants': list(skins), 'materials': [
        {'base': material, 'prefix': material, 'mask': 'mask.png', 'ramps': ramps}]}, indent=1) + '\n')
    subprocess.run([sys.executable, str(SHARED / 'gutter_fill.py'), str(layout / 'primary_uv.npz'),
                    *[str(dst / f'{name}.png') for name in ('base', 'orm', 'normal', 'mask')], '--in-place'],
                   check=True)
    names = palette.load()['families'][family]['regions']
    stats = {name: round(float(m[covered].mean()), 4) for name, m in zip(names, masks)}
    stats['ranges'] = [[round(v, 4) for v in r] for r in ranges]
    (dst / 'regions.json').write_text(json.dumps(stats, indent=1) + '\n')
    print('composed', stats)
