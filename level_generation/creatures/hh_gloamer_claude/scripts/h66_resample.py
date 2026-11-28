#!/usr/bin/env python3
"""H-66: carry the retained Meshy paint (meshy/retexture_body_v1, 4K colour and normal, 2K roughness and metallic) and
the v1 AO bake (textures/v1/gloamer_ao_2k.png) from the v1 atlas to the repacked body layout (work/h66_charts.npz from
scripts/h66_repack.py). No new paint, no re-bake: every chart moved rigidly (one uniform scale, a translation and a
rotation per chart), so each texel of the new layout maps exactly to one point of the old one through its chart's
transform (the same surface point in 3D). Texels outside the charts take the nearest chart's transform, which reads
the old map's own gutter (gutter_fill.py refills them later anyway).

Normal map: tangent space follows the UV axes, so a chart rotated by theta in UV space has its normal's xy rotated by
theta in a +X along +u, +Y along +v (Blender UV v up) frame. Meshy's maps are +y-down (DirectX; normal_map_convention.py
measures -0.999 on this paint, prepare_actor_glb.py flips them later), so the raw map's xy turns by -theta; the
measure is checked to stay near -1 after the move (a wrong turn drops it towards 0).
Colour and normal are sampled bicubic (clipped), masks and AO bilinear.

Writes texturing/h66/texture_urls_0_{base_color,normal,roughness,metallic}.png (scripts/compose.py reads them),
textures/gloamer_ao_2k.png, work/uv3d.npz (body only, new UVs; the sac keeps its own maps) and
work/h66_layout_gltf.npz (uv in glTF v-down for gutter_fill.py / texture_quality-style checks)."""
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / 'meshy/retexture_body_v1/texture_urls_0'
OUT = ROOT / 'texturing/h66'
C = np.load(ROOT / 'work/h66_charts.npz')
isl, A, t, uv_new = C['island'], C['A'], C['t'], C['uv_new']
Ainv = np.linalg.inv(A)
theta = np.arctan2(A[:, 1, 0], A[:, 0, 0])


def chart_map(size):
    """Chart id per texel of the new layout (nearest chart outside the islands)."""
    im = Image.new('I', (size, size), 0)
    dr = ImageDraw.Draw(im)
    for f in range(len(uv_new)):
        p = [(float(u * size), float((1 - v) * size)) for u, v in uv_new[f]]
        dr.polygon(p, fill=int(isl[f]) + 1)
    ids = np.asarray(im, np.int32) - 1
    covered = ids >= 0
    _, (iy, ix) = ndimage.distance_transform_edt(~covered, return_indices=True)
    return ids[iy, ix], covered


def old_coords(ids, size):
    """Pixel coordinates (row, col) in an old map of the same size for each texel centre of the new layout."""
    y, x = np.mgrid[0:size, 0:size].astype(np.float64)
    u = (x + 0.5) / size; v = 1 - (y + 0.5) / size
    Ai = Ainv[ids]; tt = t[ids]
    du, dv = u - tt[..., 0], v - tt[..., 1]
    uo = Ai[..., 0, 0] * du + Ai[..., 0, 1] * dv
    vo = Ai[..., 1, 0] * du + Ai[..., 1, 1] * dv
    return (1 - vo) * size - 0.5, uo * size - 0.5


def resample(img, ids, size, order):
    rows, cols = old_coords(ids, size)
    a = np.asarray(img, np.float32)
    if a.ndim == 2:
        a = a[..., None]
    out = np.stack([ndimage.map_coordinates(a[..., c], [rows, cols], order=order, mode='nearest')
                    for c in range(a.shape[-1])], -1)
    return np.clip(out, 0, 255)


def save(a, path, mode):
    a = (a + 0.5).astype(np.uint8)
    Image.fromarray(a[..., 0] if mode == 'L' else a, mode).save(path, optimize=True)
    print('WROTE', path.relative_to(ROOT), a.shape)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    cache = {}
    for name, order in (('base_color', 3), ('normal', 3), ('roughness', 1), ('metallic', 1)):
        img = Image.open(f'{SRC}_{name}.png').convert('RGB')
        size = img.size[0]
        if size not in cache:
            cache[size] = chart_map(size)
        ids, covered = cache[size]
        out = resample(img, ids, size, order)
        if name == 'normal':
            n = out / 255.0 * 2 - 1
            th = -theta[ids]   # +y-down source: y flipped, turned by theta, flipped back
            c, s = np.cos(th), np.sin(th)
            x, y = n[..., 0].copy(), n[..., 1].copy()
            n[..., 0] = c * x - s * y
            n[..., 1] = s * x + c * y
            out = np.clip((n + 1) * 0.5 * 255, 0, 255)
        if name == 'normal':
            import sys; sys.path.insert(0, str(ROOT.parents[2] / 'tools'))
            import normal_map_convention
            m_old, m_new = normal_map_convention.measure(np.asarray(img)), normal_map_convention.measure(out)
            print('NORMAL convention measure v1 %.3f, resampled %.3f' % (m_old, m_new))
            assert m_new < -0.9, 'the normal map lost its slope consistency (rotation sign?)'
        save(out, OUT / f'texture_urls_0_{name}.png', 'RGB')
    ao = Image.open(ROOT / 'textures/v1/gloamer_ao_2k.png').convert('RGB')
    ids, _ = cache.get(2048) or chart_map(2048)
    save(resample(ao, ids, 2048, 1), ROOT / 'textures/gloamer_ao_2k.png', 'RGB')
    d = dict(np.load(ROOT / 'work/v1/uv3d.npz'))
    body = d['mpart'] < 100
    assert np.abs(d['uv'][body] - C['uv_old']).max() < 1e-6
    new = {k: (v[body] if isinstance(v, np.ndarray) and v.shape[:1] == body.shape else v) for k, v in d.items()}
    new['uv'] = uv_new.astype(np.float32)
    np.savez(ROOT / 'work/uv3d.npz', **new)
    g = uv_new.copy(); g[..., 1] = 1 - g[..., 1]
    np.savez(ROOT / 'work/h66_layout_gltf.npz', uv=g.astype(np.float32))
    print('UV3D body tris', int(body.sum()), 'rotations deg', np.round(np.degrees(theta[:8]), 1))


if __name__ == '__main__':
    main()
