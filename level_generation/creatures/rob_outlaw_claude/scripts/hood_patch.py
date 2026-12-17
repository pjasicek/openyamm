"""Restore the B hood's cloth mask and dark lining on the final colour atlases."""

import io
import sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd

from glb import Glb
from texlib import raster

g = Glb(sys.argv[1])
d = g.doc
for level in (0, 2, 3):
    suffix = "" if not level else "_LOD" + str(level)
    mesh = d["meshes"][level]
    pr = mesh["primitives"][0]
    a = pr["attributes"]
    P = g.accessor(a["POSITION"])
    N = g.accessor(a["NORMAL"])
    T = g.accessor(pr["indices"]).reshape(-1, 3)
    uv = g.accessor(a["TEXCOORD_0"])
    mat = next(m for m in d["materials"] if m["name"] == "Thief_B" + suffix)
    tex = mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    idx = d["textures"][tex]["source"]
    rgb = np.array(g.image(idx).convert("RGB")).astype("f")
    size = len(rgb)
    tid, bary = raster(uv[T], size)
    rows, cols = np.where((tid >= 0) & (P[T, 1].max(1)[tid] > 1.532))

    def interp(A):
        return np.einsum("ij,ijk->ik", bary[rows, cols], A[T[tid[rows, cols]]])

    # The hood is in the body material. Face and eyes use the head material.
    xyz = interp(P)
    x, y, z = xyz.T
    normal = interp(N)
    q = xyz - [-0.016, 1.692, -0.053]
    dot = (q * normal).sum(1) / np.maximum(0.001, np.linalg.norm(q, axis=1))
    value = rgb.mean(2)
    low = nd.gaussian_filter(value, max(1, size / 512))
    grain = value - low
    pix = rgb[rows, cols]
    hood = ((y > 1.564) | ((y > 1.54) & (z > -0.025))) & (np.abs(x) < 0.135)
    outside = hood & (dot > 0.26) & (z < -0.069)
    mi = d["textures"][mat["extras"]["openyamm_region_mask"]["index"]]["source"]
    mask = np.array(g.image(mi).convert("RGB"))
    assert mask.shape[0] in (size, size // 2)
    msize = len(mask)
    ids, b = raster(uv[T], msize, grow=1)
    iy, ix = np.where((ids >= 0) & (P[T, 1].max(1)[ids] > 1.531))

    def coord(A):
        return np.einsum("ij,ijk->ik", b[iy, ix], A[T[ids[iy, ix]]])

    xyz = coord(P)
    mx, my, mz = xyz.T
    rad = xyz - [-0.016, 1.692, -0.053]
    facet = (rad * coord(N)).sum(1) / np.maximum(0.001, np.linalg.norm(rad, axis=1))
    top = ((my > 1.564) | ((my > 1.54) & (mz > -0.025))) & (np.abs(mx) < 0.135)
    outer = top & (facet > 0.20)
    # Blue selects the grey weave. Red had assigned the brown leather ramp to the lining.
    assert outer.sum() > 800 and top.sum() > outer.sum()
    mask[iy[outer], ix[outer]] = [0, 0, 255]
    mask[iy[top & ~outer], ix[top & ~outer]] = 0
    dist, (r, c) = nd.distance_transform_edt(ids < 0, return_indices=True)
    marked = np.zeros_like(ids, bool)
    marked[iy[top], ix[top]] = 1
    pad = (dist > 0) & (dist < 6) & marked[r, c]
    mask[pad] = mask[r[pad], c[pad]]
    out = io.BytesIO()
    Image.fromarray(mask).save(out, format="PNG")
    g.set_image(mi, out.getvalue())
    inside = hood & (dot < 0.20)
    patch = outside & (low[rows, cols] < 60)
    heal = np.zeros_like(value)
    heal[rows[patch], cols[patch]] = 1
    heal = nd.gaussian_filter(nd.maximum_filter(heal, max(3, size // 120)), max(1, size / 512))
    w = heal[rows, cols] * outside
    # Replace the smooth dark spots with weave from the same hood.
    donor = np.zeros_like(value, bool)
    donor[rows[outside], cols[outside]] = True
    donor &= low > 65
    k = max(4, size // 64)
    cy, cx = np.unravel_index(nd.uniform_filter(donor.astype("f"), 2 * k).argmax(), value.shape)
    tile = grain[cy - k : cy + k, cx - k : cx + k]
    assert tile.shape == (2 * k, 2 * k)
    target = 68 + tile[rows % (2 * k), cols % (2 * k)]
    pix += (target - value[rows, cols])[:, None] * w[:, None]
    pix[inside] = np.clip(0.22 * value[rows, cols][inside] + 22, 32, 49)[:, None] * [1, 0.98, 1.02]
    rgb[rows, cols] = pix
    dist, (r, c) = nd.distance_transform_edt(tid < 0, return_indices=True)
    marked = np.zeros_like(tid, bool)
    marked[rows[inside | outside], cols[inside | outside]] = 1
    pad = (dist > 0) & (dist < 10) & marked[r, c]
    rgb[pad] = rgb[r[pad], c[pad]]
    out = io.BytesIO()
    Image.fromarray(rgb.clip(0, 255).round().astype(np.uint8)).save(out, format="PNG")
    g.set_image(idx, out.getvalue())
    print(size, hood.sum(), inside.sum(), outer.sum())
g.save(sys.argv[2])
