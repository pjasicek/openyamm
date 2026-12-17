#!/usr/bin/env python3
"""Lane L6: one paint touch on a tier's head base colour, between l6_head_regions.py and l6_finalize_head.py
(l6_head_paint.sh runs it). Reads textures/<prefix>_<t>_raw_graded.png, writes <prefix>_<t>_raw_touched.png, which
l6_finalize_head.py then takes as the base colour; without ops for the tier in scripts/head_touch.json it removes a
stale raw_touched. Rerunnable: the input is never changed. A before/after crop goes to review/head/touch_<t>_*.png.

head_touch.json: {"<tier>": [<op>, ...]}. Ops:
- {"op": "skin_ramp_knee", "channel": c, "knee": k, "top": m}: head skin texels (region mask channel c > 0) whose
  position on the tier's skin ramp (textures/rob_<t>_ramps.json ramp c; the shader's position: linear luminance
  between the ramp's range) is above k are pulled down on a soft knee that never passes m. The colour is scaled
  linearly, so the highlight keeps its gradient but stays below the ramp's top stops (the devotee's ramp turns gold
  there: nose tip, lips, round the eyes). "keep_sclera": true leaves light unsaturated texels (sat < 0.25, value
  > 0.45: eye whites) alone.
- {"op": "mask_clear_sclera", "channel": c, "max_component_m": e}: on the eye shells, the region mask channel c is
  cleared on light unsaturated texels (sat < 0.25, value > 0.45) and their 1-texel rim, so the eye whites show their
  own paint instead of the ramp's colour. Writes <prefix>_<t>_region_mask_touched.png (l6_finalize_head.py takes it).
- {"op": "carry", "tris": [head-layout triangle ids], "max_mm": 3}: the listed triangles' texels take colour and
  region mask from the nearest point on the other head triangles (folded flaps and thin outer layers of the base mesh
  that Meshy painted apart from the skin under them). Writes <prefix>_<t>_region_mask_touched.png.
- {"op": "lid_shadow", "max_component_m": e, "upper": [start, full, strength], "lower": [start, full, strength]}:
  on each eye shell (connected head-layout triangles no larger than e metres), texels above the iris centre (mean 3D
  position of the shell's darkest texels) are darkened by up to "strength" between start and full (in eyeball radii
  above the centre; "lower" the same below), smoothstep: an eyelid's shadow over the top (and bottom) of the iris and
  sclera, so the whole iris no longer floats in a ring of white.
- {"op": "recolour", "where": <sel>, "target": {"rgb": [r, g, b]} or {"sample": <sel>}, "lum_match": m,
  "detail": k, "detail_sigma": s, "feather": px, "clear_mask": true}: the selected texels take the target's chroma
  at their own luminance (linear); with lum_match m the selection's median luminance moves towards the target's by
  the share m (shading kept); with detail k its fine luminance detail (above a Gaussian of s texels, default 3) is
  scaled by k. The target colour is an sRGB triple or the median of a sample selection. Lane B1 2026-12-12: the
  titan's red helmet dome (A) and the violet patches under its helmet rim (C).
- {"op": "copy_tier", "from": "<tier>", "where": <sel>, "feather": px, "clear_mask": true}: the selected texels
  take another tier's graded head paint as it is (same layout). Lane B1 2026-12-12: the titan B face, painted
  gold-tan, takes tier A's grey stone face, the skin of both tiers' masters.
  "clear_mask" (both ops) zeroes the region mask on the touched texels (written to <prefix>_<t>_region_mask_touched),
  so they show the new paint rather than a region ramp fitted to the old colour.
  <sel>: {"tier": t (whose graded paint the colour tests read; default this tier), "hue": [[lo, hi], ...] (degrees),
  "sat": [lo, hi], "val": [lo, hi], "y": [lo, hi], "z": [lo, hi] (metres, bind pose), "shells": [ids],
  "and": <sel>, "not": <sel>}; all given tests must hold. "feather" blends over a Gaussian of that many texels.
Usage: l6_head_touch.py <family> <tier> [--prefix rob_head]"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

CREATURES = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(CREATURES / 'claude_shared'))
import region_variants as RV  # noqa: E402

args = sys.argv[1:]
prefix = 'rob_head'
if '--prefix' in args:
    i = args.index('--prefix')
    prefix = args[i + 1]
    del args[i:i + 2]
fam, tier = args[0], args[1]
P = CREATURES / f'rob_{fam}_claude'
T = P / 'textures'
cfg_path = P / 'scripts' / 'head_touch.json'


def to_srgb(lin):
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.clip(lin, 0, None) ** (1 / 2.4) - 0.055)


def shells():
    """Head-layout triangles grouped into connected shells (welded by position): labels, the layout."""
    d = np.load(P / 'work' / 'uv_head1.npz', allow_pickle=True)
    key = np.round(d['xyz'].reshape(-1, 3) / 1e-5).astype(np.int64)
    _, vid = np.unique(key, axis=0, return_inverse=True)
    vid = vid.reshape(-1, 3)
    n = len(vid)
    order = np.argsort(vid.ravel())
    tri_of = np.repeat(np.arange(n), 3)[order]
    vs = vid.ravel()[order]
    same = np.nonzero(vs[1:] == vs[:-1])[0]
    g = coo_matrix((np.ones(len(same)), (tri_of[same], tri_of[same + 1])), shape=(n, n))
    _, lab = connected_components(g, directed=False)
    return lab, d


def eye_texels(max_extent):
    """Texel mask of the small shells (eyes) on the 1K head raster, and their triangle count."""
    lab, d = shells()
    small = np.zeros(len(lab), bool)
    for c in np.unique(lab):
        p = d['xyz'][lab == c].reshape(-1, 3)
        if (p.max(0) - p.min(0)).max() <= max_extent:
            small |= lab == c
    tid = np.load(P / 'work' / 'head1_raster1024.npz')['tri_id']
    m = tid >= 0
    m[m] = small[tid[m]]
    return m, int(small.sum())


def texel_xyz():
    """3D position of every texel (raster tri_id + barycentrics on the layout's triangles), the shell label per texel
    (-1 off the layout) and the shell extents."""
    lab, d = shells()
    r = np.load(P / 'work' / 'head1_raster1024.npz')
    tid, bary = r['tri_id'], r['bary']
    on = tid >= 0
    xyz = np.zeros(tid.shape + (3,))
    xyz[on] = np.einsum('nk,nkc->nc', bary[on], d['xyz'][tid[on]])
    sl = np.full(tid.shape, -1)
    sl[on] = lab[tid[on]]
    ext = {int(c): float(np.ptp(d['xyz'][lab == c].reshape(-1, 3), 0).max()) for c in np.unique(lab)}
    return xyz, sl, ext


def carry(col, m_arr, op):
    """op "carry": the texels of the listed head-layout triangles take the colour and region mask of the nearest
    point on the other head triangles (within max_mm), bilinear from the current maps. For folded flaps and thin outer
    layers of the base mesh that Meshy painted apart from the skin they lie on (the devotee's inward-facing temple flap
    painted dark, which z-fights with the temple; the nose-bridge flap chart): the same 3D spot shows one paint."""
    from scipy.spatial import cKDTree
    xyz, _, _ = texel_xyz()
    d = np.load(P / 'work' / 'uv_head1.npz', allow_pickle=True)
    tid = np.load(P / 'work' / 'head1_raster1024.npz')['tri_id']
    S = col.shape[0]
    listed = np.zeros(len(d['xyz']), bool)
    listed[op['tris']] = True
    sel = tid >= 0
    sel[sel] = listed[tid[sel]]
    # dense samples of the other triangles: barycentric grid, about 0.2 mm apart on the largest
    g = 32
    a, b = np.meshgrid(np.arange(g + 1), np.arange(g + 1))
    keep = a + b <= g
    bc = np.stack([a[keep], b[keep], g - a[keep] - b[keep]], 1) / g
    others = np.nonzero(~listed)[0]
    pts = np.einsum('sk,tkc->tsc', bc, d['xyz'][others]).reshape(-1, 3)
    uvs = np.einsum('sk,tkc->tsc', bc, d['uv'][others]).reshape(-1, 2)
    dist, idx = cKDTree(pts).query(xyz[sel])
    ok = dist <= op.get('max_mm', 3.0) / 1000
    uv = uvs[idx[ok]]
    x, y = uv[:, 0] * S - 0.5, uv[:, 1] * S - 0.5
    x0 = np.clip(np.floor(x).astype(int), 0, S - 2)
    y0 = np.clip(np.floor(y).astype(int), 0, S - 2)
    fx = np.clip(x - x0, 0, 1)[:, None]
    fy = np.clip(y - y0, 0, 1)[:, None]

    def bil(img):
        return (img[y0, x0] * (1 - fx) * (1 - fy) + img[y0, x0 + 1] * fx * (1 - fy)
                + img[y0 + 1, x0] * (1 - fx) * fy + img[y0 + 1, x0 + 1] * fx * fy)
    ys, xs = np.nonzero(sel)
    ys, xs = ys[ok], xs[ok]
    col = col.copy()
    col[ys, xs] = bil(col)
    m_arr[ys, xs] = np.clip(bil(m_arr.astype(np.float64)) + 0.5, 0, 255).astype(m_arr.dtype)
    done = np.zeros(sel.shape, bool)
    done[ys, xs] = True
    print(f'TOUCH {fam} {tier} carry: {int(ok.sum())} texels of {int(listed.sum())} triangles {op["tris"]} from the '
          f'nearest other head surface (median {np.median(dist[ok]) * 1000:.2f} mm, max {dist[ok].max() * 1000:.2f} mm; '
          f'{int((~ok).sum())} texels beyond {op.get("max_mm", 3.0)} mm left)')
    return col, done


def smoothstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def crop_pair(before, after, mask, name):
    ys, xs = np.nonzero(mask)
    if not len(xs):
        return
    y0, y1, x0, x1 = max(ys.min() - 6, 0), min(ys.max() + 7, 1024), max(xs.min() - 6, 0), min(xs.max() + 7, 1024)
    a = Image.fromarray(before[y0:y1, x0:x1])
    b = Image.fromarray(after[y0:y1, x0:x1])
    s = max(1, min(4, 900 // max(a.width, a.height)))
    a, b = a.resize((a.width * s, a.height * s), Image.NEAREST), b.resize((b.width * s, b.height * s), Image.NEAREST)
    sheet = Image.new('RGB', (a.width * 2 + 8, a.height), (40, 40, 40))
    sheet.paste(a, (0, 0))
    sheet.paste(b, (a.width + 8, 0))
    out = P / 'review' / 'head' / f'touch_{tier}_{name}.png'
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print('SHEET', out)


def tier_paint(t):
    return np.asarray(Image.open(T / f'{prefix}_{t}_raw_graded.png').convert('RGB')).astype(np.float64) / 255


def select(spec, col):
    """Texel mask of a <sel> (see the docstring); col is this tier's working colour."""
    img = col if spec.get('tier', tier) == tier else tier_paint(spec['tier'])
    tid = np.load(P / 'work' / 'head1_raster1024.npz')['tri_id']
    m = tid >= 0
    mx, mn = img.max(-1), img.min(-1)
    sat = (mx - mn) / np.maximum(mx, 1e-6)
    if 'hue' in spec:
        r, g, b = img[..., 0], img[..., 1], img[..., 2]
        d = np.maximum(mx - mn, 1e-9)
        h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
        hm = np.zeros_like(m)
        for lo, hi in spec['hue']:
            hm |= (h >= lo) & (h <= hi)
        m &= hm
    if 'sat' in spec:
        m &= (sat >= spec['sat'][0]) & (sat <= spec['sat'][1])
    if 'val' in spec:
        m &= (mx >= spec['val'][0]) & (mx <= spec['val'][1])
    if any(k in spec for k in ('y', 'z', 'shells')):
        xyz, sl, _ = texel_xyz()
        for k, i in (('y', 1), ('z', 2)):
            if k in spec:
                m &= (xyz[..., i] >= spec[k][0]) & (xyz[..., i] <= spec[k][1])
        if 'shells' in spec:
            m &= np.isin(sl, spec['shells'])
    if 'and' in spec:
        m &= select(spec['and'], col)
    if 'not' in spec:
        m &= ~select(spec['not'], col)
    return m


def feathered(m, px):
    if not px:
        return m.astype(np.float64)
    from scipy import ndimage
    tid = np.load(P / 'work' / 'head1_raster1024.npz')['tri_id']
    w = ndimage.gaussian_filter(m.astype(np.float64), px)
    # blend inside the selection's 1-texel dilation only, on layout texels
    return np.where(ndimage.binary_dilation(m, iterations=max(1, int(px))) & (tid >= 0), np.maximum(w, m * 0.5), 0)


def recolour(col, op):
    m = select(op['where'], col)
    lin = RV.srgb_to_linear(col)
    lum = RV.luminance(col)
    if 'rgb' in op['target']:
        tgt = RV.srgb_to_linear(np.array(op['target']['rgb'], np.float64) / 255)
    else:
        s = select(op['target']['sample'], col)
        tgt = np.median(lin[s], 0)
    tl = float(tgt @ np.array([0.2126, 0.7152, 0.0722]))
    med = float(np.median(lum[m])) if m.any() else tl
    gain = (tl / max(med, 1e-6)) ** op.get('lum_match', 0.0)
    if 'detail' in op:
        # damp the selection's fine luminance detail (Meshy's crest bristles painted over the titan's dome)
        from scipy import ndimage
        sg = op.get('detail_sigma', 3.0)
        mf = m.astype(np.float64)
        low = ndimage.gaussian_filter(lum * mf, sg) / np.maximum(ndimage.gaussian_filter(mf, sg), 1e-6)
        lum = np.where(m, low + op['detail'] * (lum - low), lum)
    new = tgt[None, None, :] * (lum * gain / max(tl, 1e-6))[..., None]
    w = feathered(m, op.get('feather', 0))[..., None]
    out = to_srgb(lin * (1 - w) + new * w)
    print(f'TOUCH {fam} {tier} recolour: {int(m.sum())} texels -> linear {np.round(tgt, 3).tolist()} '
          f'(median luminance {med:.3f}, gain {gain:.2f})')
    return out, w[..., 0] > 0.02


def copy_tier(col, op):
    m = select(op['where'], col)
    src = tier_paint(op['from'])
    w = feathered(m, op.get('feather', 0))[..., None]
    out = to_srgb(RV.srgb_to_linear(col) * (1 - w) + RV.srgb_to_linear(src) * w)
    print(f'TOUCH {fam} {tier} copy_tier: {int(m.sum())} texels from tier {op["from"]}')
    return out, w[..., 0] > 0.02


def main():
    cfg = json.load(open(cfg_path)) if cfg_path.exists() else {}
    ops = cfg.get(tier, [])
    dst = T / f'{prefix}_{tier}_raw_touched.png'
    mdst = T / f'{prefix}_{tier}_region_mask_touched.png'
    mask_ops = ('mask_clear_sclera', 'carry')
    edits_mask = any(o['op'] in mask_ops or o.get('clear_mask') for o in ops)
    if not edits_mask and mdst.exists():
        mdst.unlink()
    if not ops:
        if dst.exists():
            dst.unlink()
        print('TOUCH', fam, tier, 'none')
        return
    im = Image.open(T / f'{prefix}_{tier}_raw_graded.png')
    mode = im.mode
    arr = np.asarray(im.convert('RGBA')).astype(np.float64) / 255
    col = arr[..., :3].copy()
    changed = np.zeros(col.shape[:2], bool)
    # one working region mask for all ops (carry and mask_clear_sclera edit it; written once at the end)
    m_img = Image.open(T / f'{prefix}_{tier}_region_mask.png')
    m_arr = np.asarray(m_img).copy()
    for op in ops:
        if op['op'] == 'carry':
            col, done = carry(col, m_arr, op)
            changed |= done
        elif op['op'] in ('recolour', 'copy_tier'):
            col, done = (recolour if op['op'] == 'recolour' else copy_tier)(col, op)
            changed |= done
            if op.get('clear_mask'):
                # the touched texels show their new paint, not a region ramp fitted to the old colour
                m_arr[done] = 0
                print(f'   region mask cleared on {int(done.sum())} texels')
        elif op['op'] == 'skin_ramp_knee':
            c = op['channel']
            mask = m_arr[..., c].astype(np.float64) / 255
            lo, hi = json.load(open(T / f'rob_{tier}_ramps.json'))['ramps'][c]['range']
            lum = RV.luminance(col)
            pos = (lum - lo) / (hi - lo)
            k, top = op['knee'], op['top']
            over = (mask > 0) & (pos > k)
            if op.get('keep_sclera'):
                mx = col.max(-1)
                over &= ~(((mx - col.min(-1)) / np.maximum(mx, 1e-6) < 0.25) & (mx > 0.45))
            span = top - k
            new_pos = np.where(over, k + span * (1 - np.exp(-(pos - k) / span)), pos)
            scale = np.where(over, (lo + new_pos * (hi - lo)) / np.maximum(lum, 1e-9), 1.0)
            col = to_srgb(RV.srgb_to_linear(col) * scale[..., None])
            changed |= over
            print(f'TOUCH {fam} {tier} skin_ramp_knee: {int(over.sum())} skin texels above {k}; max position '
                  f'{pos[mask > 0].max():.2f} -> {new_pos[mask > 0].max():.2f}')
        elif op['op'] == 'mask_clear_sclera':
            from scipy import ndimage
            c = op['channel']
            eye, _ = eye_texels(op.get('max_component_m', 0.04))
            mx = col.max(-1)
            scl = eye & ((mx - col.min(-1)) / np.maximum(mx, 1e-6) < 0.25) & (mx > 0.45)
            clear = ndimage.binary_dilation(scl, iterations=1) & eye & (m_arr[..., c] > 0)
            m_arr[..., c][clear] = 0
            print(f'TOUCH {fam} {tier} mask_clear_sclera: channel {c} cleared on {int(clear.sum())} eye texels '
                  f'({int(scl.sum())} sclera)')
        elif op['op'] == 'lid_shadow':
            xyz, sl, ext = texel_xyz()
            mx = col.max(-1)
            sat = (mx - col.min(-1)) / np.maximum(mx, 1e-6)
            for c, e in ext.items():
                if e > op.get('max_component_m', 0.04):
                    continue
                sel = sl == c
                # iris and pupil: the shell's dark, unsaturated texels (skin shadow is dark but saturated)
                grey = sel & (sat < 0.25)
                dark = grey & (mx <= np.percentile(mx[grey], 50))
                centre = xyz[dark].mean(0)
                front = xyz[sel][np.argmax(xyz[sel][:, 2])]
                print(f'   shell {c}: iris centre {np.round(centre, 4).tolist()} from {int(dark.sum())} texels, '
                      f'front-most point {np.round(front, 4).tolist()}')
                radius = e / 2
                dy = (xyz[..., 1] - centre[1]) / radius
                f = np.ones(col.shape[:2])
                a, b, s = op['upper']
                f -= s * smoothstep(a, b, dy)
                if 'lower' in op:
                    a, b, s = op['lower']
                    f -= s * smoothstep(a, b, -dy)
                f = np.where(sel, f, 1.0)
                col = to_srgb(RV.srgb_to_linear(col) * f[..., None] ** 2.2)
                changed |= sel & (f < 1)
                print(f'TOUCH {fam} {tier} lid_shadow: shell {c} ({int(sel.sum())} texels, radius {radius * 1000:.1f} '
                      f'mm, iris centre {np.round(centre, 4).tolist()}): {int((sel & (f < 1)).sum())} texels darkened, '
                      f'min factor {f[sel].min():.2f}')
    out = arr.copy()
    if edits_mask:
        Image.fromarray(m_arr, m_img.mode).save(mdst)
        print('WROTE', mdst)
    out[..., :3] = np.clip(col, 0, 1)
    after = np.clip(out * 255 + 0.5, 0, 255).astype(np.uint8)
    Image.fromarray(after, 'RGBA').convert(mode).save(dst)
    before = np.clip(arr * 255 + 0.5, 0, 255).astype(np.uint8)
    crop_pair(before[..., :3], after[..., :3], changed, 'before_after')
    print('WROTE', dst)


if __name__ == '__main__':
    main()
