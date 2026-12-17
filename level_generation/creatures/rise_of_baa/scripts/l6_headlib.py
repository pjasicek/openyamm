"""Lane L6 1K head set helpers (l6_compose_head.py, l6_head_regions.py, l6_head_carry.py, l6_head_standin.py):
the head layout work/uv_head1.npz (texpass_head.json), its rasters, the map from head triangles to LOD0 triangles
(the head primitive holds the selected LOD0 faces in their LOD0 order, l6_head_split.py), carrying an image painted
on the body layout work/uv_rob1.npz onto the head layout through the same triangles, skin masks and the neck seam
gain (skin luminance of the head matched to the body's across the seam)."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

CREATURES = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import l6_head_split as HS  # noqa: E402

SKIN_HUE, SKIN_SAT, SKIN_VAL = (0.0, 45.0), (0.15, 0.85), (0.12, 0.95)


class Head:
    def __init__(self, family):
        self.family = family
        self.P = CREATURES / f'rob_{family}_claude'
        sys.path.insert(0, str(self.P / 'scripts'))
        import texlib  # noqa: E402
        self.texlib = texlib
        self.layout = np.load(self.P / 'work' / 'uv_head1.npz')
        self.before = np.load(self.P / 'work' / 'head_before.npz', allow_pickle=True)
        self.dump = np.load(self.P / 'work' / 'lod0_before.npz', allow_pickle=True)
        self.body = np.load(self.P / 'work' / 'uv_rob1.npz')
        assert (self.layout['tri'] == self.before['tri']).all(), 'head layout not made on work/head_before.npz'
        head, _, _ = HS.head_selection(family, self.dump)
        self.head_mask = head
        self.src = np.nonzero(head)[0]                       # head triangle k -> LOD0 triangle src[k]
        a = self.before['pos'][self.before['tri']]
        b = self.dump['pos'][self.dump['tri']][self.src]
        assert a.shape == b.shape and np.allclose(a, b, atol=1e-6), 'head dump does not match the head selection'

    def raster(self, size):
        path = self.P / 'work' / f'head1_raster{size}.npz'
        if not path.exists():
            tri_id, bary = self.texlib.raster(self.layout['uv'], size)
            np.savez_compressed(path, tri_id=tri_id, bary=bary)
        r = np.load(path)
        return r['tri_id'], r['bary']

    def texel_pos(self, size):
        tri_id, bary = self.raster(size)
        cov = tri_id >= 0
        pos = np.zeros(tri_id.shape + (3,))
        pos[cov] = (self.layout['xyz'][tri_id[cov]] * bary[cov][:, :, None]).sum(1)
        return cov, pos

    def carry(self, img, size, nearest=False):
        """img (H, W, C) float painted on the body layout -> (size, size, C) on the head layout, gutters padded."""
        tri_id, bary = self.raster(size)
        cov = tri_id >= 0
        buv = self.body['uv'][self.src][tri_id[cov]]              # body-layout corner UVs of the same triangles
        uv = (buv * bary[cov][:, :, None]).sum(1)
        out = np.zeros((size, size, img.shape[2]))
        out[cov] = (self.texlib.nearest if nearest else self.texlib.bilinear)(img, uv)
        return self.texlib.pad(out, cov)

    def body_samples(self, margin=0.04, n=5):
        """Points on the body faces (LOD0, not head) near the head with their body-layout UVs."""
        d = self.dump
        hp = d['pos'][d['tri'][self.head_mask]].reshape(-1, 3)
        lo, hi = hp.min(0) - margin, hp.max(0) + margin
        cen = d['pos'][d['tri']].mean(1)
        sel = np.nonzero(~self.head_mask & (cen >= lo).all(1) & (cen <= hi).all(1))[0]
        P = d['pos'][d['tri'][sel]]
        U = self.body['uv'][sel]
        pts, uvs = [], []
        for i in range(n + 1):
            for j in range(n + 1 - i):
                w = np.array([i / n, j / n, 1 - i / n - j / n])
                pts.append((P * w[None, :, None]).sum(1))
                uvs.append((U * w[None, :, None]).sum(1))
        return np.concatenate(pts), np.concatenate(uvs)


def hsv(img_u8):
    h = np.asarray(Image.fromarray(img_u8).convert('HSV'), np.float64)
    return h[..., 0] * 360 / 255, h[..., 1] / 255, h[..., 2] / 255


def skin_mask(img_u8, val_max=None):
    H, S, V = hsv(img_u8)
    return ((H >= SKIN_HUE[0]) & (H <= SKIN_HUE[1]) & (S >= SKIN_SAT[0]) & (S <= SKIN_SAT[1])
            & (V >= SKIN_VAL[0]) & (V <= (SKIN_VAL[1] if val_max is None else val_max)))


def to_linear(c):
    c = np.asarray(c, np.float64) / 255
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb8(lin):
    s = np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.clip(lin, 0, None) ** (1 / 2.4) - 0.055)
    return np.clip(s * 255 + 0.5, 0, 255).astype(np.uint8)


LUMA = np.array([0.2126, 0.7152, 0.0722])


def seam_gain(H, head_img_u8, body_img_u8, reach=0.008, min_pairs=40):
    """Skin luminance gain body / head across the neck seam: head texels within `reach` of the body surface paired
    with the nearest body point; both skin-coloured. Returns (gain clipped 0.6-1.6, pairs, report)."""
    S = head_img_u8.shape[0]
    cov, pos = H.texel_pos(S)
    pts, uvs = H.body_samples()
    if not len(pts):
        return 1.0, 0, {'note': 'no body surface near the head'}
    dist, nn = cKDTree(pts).query(pos[cov])
    near = dist < reach
    ys, xs = np.nonzero(cov)
    ys, xs, nn = ys[near], xs[near], nn[near]
    hskin = skin_mask(head_img_u8)[ys, xs]
    bimg = body_img_u8
    bh, bw = bimg.shape[:2]
    bx = np.clip((uvs[nn, 0] * bw).astype(int), 0, bw - 1)
    by = np.clip((uvs[nn, 1] * bh).astype(int), 0, bh - 1)
    bskin = skin_mask(bimg)[by, bx]
    ok = hskin & bskin
    rep = {'near_texels': int(near.sum()), 'skin_pairs': int(ok.sum()), 'reach_mm': reach * 1000}
    if ok.sum() < min_pairs:
        rep['note'] = f'fewer than {min_pairs} skin pairs at the seam: gain 1'
        return 1.0, int(ok.sum()), rep
    hl = np.median(to_linear(head_img_u8[ys[ok], xs[ok]]) @ LUMA)
    bl = np.median(to_linear(bimg[by[ok], bx[ok]]) @ LUMA)
    gain = float(np.clip(bl / max(hl, 1e-6), 0.6, 1.6))
    rep.update(head_lum=round(float(hl), 4), body_lum=round(float(bl), 4), gain=round(gain, 4))
    return gain, int(ok.sum()), rep


def apply_skin_gain(img_u8, cov, gain):
    """Linear gain on the head's skin texels (feathered 2 px), other texels kept."""
    m = skin_mask(img_u8) & cov
    w = np.clip(ndimage.gaussian_filter(m.astype(np.float64), 1.0) * 1.5, 0, 1)
    lin = to_linear(img_u8)
    lin = lin * (1 + (gain - 1) * w[..., None])
    return to_srgb8(lin), float(m.sum() / max(cov.sum(), 1))


# sRGB (D65) <-> CIE Lab, for the seam's skin tone in L, a and b
_M = np.array([[0.4124564, 0.3575761, 0.1804375], [0.2126729, 0.7151522, 0.0721750],
               [0.0193339, 0.1191920, 0.9503041]])
_WHITE = np.array([0.95047, 1.0, 1.08883])


def rgb_to_lab(rgb_u8):
    xyz = (to_linear(rgb_u8) @ _M.T) / _WHITE
    f = np.where(xyz > (6 / 29) ** 3, np.cbrt(xyz), xyz / (3 * (6 / 29) ** 2) + 4 / 29)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def lab_to_rgb(lab):
    fy = (lab[..., 0] + 16) / 116
    f = np.stack([fy + lab[..., 1] / 500, fy, fy - lab[..., 2] / 200], -1)
    xyz = np.where(f > 6 / 29, f ** 3, 3 * (6 / 29) ** 2 * (f - 4 / 29)) * _WHITE
    return to_srgb8(np.clip(xyz @ np.linalg.inv(_M).T, 0, None))


def strict_skin(img_u8):
    """Skin for tone measures: hue 5-40, saturation 0.2-0.75, value 0.25-0.95 (skin_mask's dark end also takes brown
    leather and dark hair: the recruit's neck wrap read as skin at L 9)."""
    H, S, V = hsv(img_u8)
    return (H >= 5) & (H <= 40) & (S >= 0.2) & (S <= 0.75) & (V >= 0.25) & (V <= 0.95)


def body_skin_area(H, tier, size):
    """Head texels the body build itself calls skin: where the family's tier_regions.json[tier] has a region named
    "skin ..." (the skin then takes a tier ramp: recruit, devotee), that channel of textures/rob_<tier>_region_mask.png
    carried onto the head layout, > 0.5. None when the family has no skin region (the paint's own skin is kept)."""
    import json
    rules = json.load(open(H.P / 'scripts' / 'tier_regions.json')).get(tier, [])
    idx = [i for i, r in enumerate(rules) if 'skin' in r['name'].lower()]
    mask = H.P / 'textures' / f'rob_{tier}_region_mask.png'
    if not idx or not mask.exists():
        return None
    m = np.asarray(Image.open(mask).convert('RGBA'), np.float64)[..., idx[0]:idx[0] + 1] / 255
    tri_id, _ = H.raster(size)
    return (H.carry(m, size)[..., 0] > 0.5) & (tri_id >= 0)


def face_skin_lab(H, head_img_u8, body_img_u8, area=None):
    """Median Lab of the skin both paints give the same head surface: the head paint against the body paint carried
    through the same triangles (the body layout still paints the head faces; its face skin was graded with the hands
    and the neck), texels skin in both by strict_skin. The reference for one skin across the neck when the neck
    itself is covered (collars, wraps, coifs, beards). Returns (head_lab, body_lab, pairs); None, None under 40."""
    S = head_img_u8.shape[0]
    tri_id, _ = H.raster(S)
    cov = tri_id >= 0
    carried = np.clip(H.carry(body_img_u8.astype(np.float64), S), 0, 255).round().astype(np.uint8)
    ok = cov & strict_skin(head_img_u8) & (strict_skin(carried) if area is None else area)
    if ok.sum() < 40:
        return None, None, int(ok.sum())
    return np.median(rgb_to_lab(head_img_u8[ok]), 0), np.median(rgb_to_lab(carried[ok]), 0), int(ok.sum())


def seam_skin_lab(H, head_img_u8, body_img_u8, reach=0.008):
    """Median Lab of the skin texels on both sides of the neck seam (head texels within `reach` of the body surface
    and their nearest body point, both strict_skin). Returns (head_lab, body_lab, pairs); None, None under 40."""
    cov, pos = H.texel_pos(head_img_u8.shape[0])
    pts, uvs = H.body_samples()
    if not len(pts):
        return None, None, 0
    dist, nn = cKDTree(pts).query(pos[cov])
    near = dist < reach
    ys, xs = np.nonzero(cov)
    ys, xs, nn = ys[near], xs[near], nn[near]
    bh, bw = body_img_u8.shape[:2]
    bx = np.clip((uvs[nn, 0] * bw).astype(int), 0, bw - 1)
    by = np.clip((uvs[nn, 1] * bh).astype(int), 0, bh - 1)
    ok = strict_skin(head_img_u8)[ys, xs] & strict_skin(body_img_u8)[by, bx]
    if ok.sum() < 40:
        return None, None, int(ok.sum())
    head = np.median(rgb_to_lab(head_img_u8[ys[ok], xs[ok]]), 0)
    return head, np.median(rgb_to_lab(body_img_u8[by[ok], bx[ok]]), 0), int(ok.sum())


def face_skin_spread(H, head_img_u8, body_img_u8, area):
    """(head L p10, p50, p90), (body L p10, p50, p90) of the face_skin_lab pairs."""
    S = head_img_u8.shape[0]
    tri_id, _ = H.raster(S)
    carried = np.clip(H.carry(body_img_u8.astype(np.float64), S), 0, 255).round().astype(np.uint8)
    ok = (tri_id >= 0) & strict_skin(head_img_u8) & (strict_skin(carried) if area is None else area)
    q = (10, 50, 90)
    return np.percentile(rgb_to_lab(head_img_u8[ok])[:, 0], q), np.percentile(rgb_to_lab(carried[ok])[:, 0], q)


def apply_skin_lab(img_u8, cov, shift, l_map=None, val_max=None):
    """Lab offset (dL, da, db) on the head's skin texels (feathered 2 px), other texels kept: the whole head's skin
    (face, ears, neck) moves to the body skin's tone, its own shading and detail kept. l_map (head L median, body L
    median, scale) replaces the L offset by L' = body median + (L - head median) * scale. val_max raises the skin
    mask's value bound (a paint whose brightest skin passes 0.95 after the grade: left out of a large shift, it stays
    pale in patches)."""
    m = skin_mask(img_u8, val_max) & cov
    w = np.clip(ndimage.gaussian_filter(m.astype(np.float64), 1.0) * 1.5, 0, 1)
    lab = rgb_to_lab(img_u8)
    target = lab + np.asarray(shift)[None, None]
    if l_map is not None:
        hm, bm, k = l_map
        target[..., 0] = bm + (lab[..., 0] - hm) * k
    lab = lab + w[..., None] * (target - lab)
    return lab_to_rgb(lab), float(m.sum() / max(cov.sum(), 1))

