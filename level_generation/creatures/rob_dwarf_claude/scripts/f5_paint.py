"""Paint fixes of the close-up audit, lane F5 (2026-12-12, ../rise_of_baa/audit_20261212/dwarf/REVIEW.md rows 2, 3,
5, 6), on the graded 2K paint: runs after grade_steel.py (reads textures/rob_<t>_steel.png) and writes
textures/rob_<t>_fixed.png, which tier_regions.py and finalize_maps.py read. Each edit selects its texels by bind
position (layout raster) and LOD0 piece, takes colour only inside that place, and blends soft-edged per texel. After
the edits every map it wrote is re-padded from the centre-covered texels (texlib.pad, cov = raster tri_id >= 0): the
compose step's pad of the old paint must not stay in the border texels a bilinear lookup still reads.

Tier A (row 6): Meshy painted the beard's bead band as two flat, saturated red stripes, and the "rest" region's skin
ramp turned them peach. The band (vivid red texels on the beard front, bind |x| < 0.16 m, y 0.90-1.08 m) is repainted
as two rows of round beads from the front master (references_hd/01_front.png): bead shading on the band's own rows
(cylindrical arc length round the beard, rows split at the band's mid-height), its values quantile-matched to the
master's bead pixels, then the rest region's linear gain (the value step every other A texel of the beard gets).
textures/rob_a_band_mask.png keeps the band out of the rest region (tier_regions.json "exclude_masks").

Tier B (row 5, the pale web on the hands): B's "rest" ramp (skin, beard, hair; gain 0.42) spans the skin's luminance
(0-0.42), and its top stop also took the eye whites and teeth (linear luminance > WHITE_LUM, clamped onto it), so it
fitted a pale grey-pink and every bright crease on the hands turned pale. Those white texels (non-metal, bind y >
WHITE_Y: the head) leave the rest region (textures/rob_b_white_mask.png, "exclude_masks") and take the region's gain
here, so they render as before in value while the ramp's top stops fit skin.

Tier C (rows 2, 3), on the helmet piece (the LOD0 component over the head, bind y > 1.1 m), which C draws as a white
hair dome: the horn socket plates (olive/gold, round each horn's base, |theta| 65-120 deg round the head axis) and the
brim's front (forehead skin and eyebrows painted on the brim, |theta| < 60 deg, y < 1.2 m) are repainted as hair. A
target texel copies the helmet hair at its own height and relative radius, turned round the head's vertical axis away
from the front (sockets 40 deg, from the hair behind them; then the brim 65 deg, from the brim's sides; one turn per
side keeps neighbours reading neighbours and the strands their direction), in base colour, metal/rough, Meshy's
metallic (C's plates were metal: as hair they must not fall into the steel region) and the normal map (copied at
half strength: the source chart's tangent frame may differ, as hide_spike_c.py does for the cap). Writes
rob_c_{normal,metal_rough,metallic_2k}_fixed.png beside the compose step's maps.

Usage (project folder): python3 scripts/f5_paint.py <tier a|b|c>"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import texlib  # noqa: E402

TIER = sys.argv[1]
T = HERE / 'textures'
S = 2048
CFG = json.load(open(HERE / 'rob.json'))
layout = np.load(HERE / CFG['layout'])
r = np.load(HERE / 'work' / f'raster{S}.npz')
tri_id, bary = r['tri_id'], r['bary']
cov = tri_id >= 0
pos = np.zeros((S, S, 3))
pos[cov] = (layout['xyz'][tri_id[cov]] * bary[cov][:, :, None]).sum(1)
report = {'tier': TIER}

# bead band (A)
BAND_BOX = dict(absx=0.16, y=(0.90, 1.08))
BEAD_BOX = (430, 432, 600, 484)      # x0, y0, x1, y1 of the bead rows in references_hd/01_front.png
BEAD_ASPECT = 1.05       # bead pitch along the row / row height (the master's rondelles are about as wide as tall)
LIGHT = np.array([-0.35, 0.55, 1.0])

# whites out of B's skin ramp
WHITE_LUM, WHITE_Y = 0.5, 0.8

# helmet hair (C)
SOCKET_TURN, BRIM_TURN = 40.0, 65.0   # degrees round the head axis, away from the front (see helmet_hair)
RN_SCALE = 0.02    # m per unit of relative radius in the source search (keeps the inner shell and the brim underside apart)
SOCKET_THETA = (65.0, 120.0)
BRIM_THETA, BRIM_Y = 60.0, 1.20


def load(name, mode='RGB'):
    return np.asarray(Image.open(T / name).convert(mode), np.float64)


def save(arr, name, mode=None):
    img = texlib.pad(arr, cov)
    Image.fromarray(np.clip(np.round(img), 0, 255).astype(np.uint8), mode).save(T / name)


def hsv(rgb):
    return np.asarray(Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert('HSV'), np.float64) / 255.0


def srgb_to_lin(v):
    v = v / 255.0
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def lin_to_srgb(v):
    v = np.clip(v, 0, 1)
    return 255.0 * np.where(v <= 0.0031308, v * 12.92, 1.055 * v ** (1 / 2.4) - 0.055)


def bead_band(col):
    """A: two rows of red beads in place of the flat stripes (row 6)"""
    box = cov & (np.abs(pos[..., 0]) < BAND_BOX['absx']) & (pos[..., 1] > BAND_BOX['y'][0]) \
        & (pos[..., 1] < BAND_BOX['y'][1]) & (pos[..., 2] > 0)
    R, G, B = col[..., 0], col[..., 1], col[..., 2]
    vivid = box & (R > 150) & (G < 80) & (R - np.maximum(G, B) > 110)
    lab, n = ndimage.label(ndimage.binary_dilation(vivid, iterations=2))
    sizes = ndimage.sum(vivid, lab, range(1, n + 1))
    band = vivid & (lab == np.argmax(sizes) + 1)              # the band's chart (stray red flecks elsewhere stay)
    band = ndimage.binary_closing(band, iterations=1) & box
    p = pos[band]
    # the beard's vertical axis: circle fit of the band in x, z
    A = np.c_[2 * p[:, 0], 2 * p[:, 2], np.ones(len(p))]
    cx, cz, c0 = np.linalg.lstsq(A, p[:, 0] ** 2 + p[:, 2] ** 2, rcond=None)[0]
    rad = np.sqrt(c0 + cx ** 2 + cz ** 2)
    s = rad * np.arctan2(p[:, 0] - cx, p[:, 2] - cz)          # arc length, 0 at the front
    y = p[:, 1]
    # rows: per 2 mm of arc, the band's top and bottom (smoothed), split at mid-height
    bins = np.round(s / 0.002).astype(int)
    ub = np.unique(bins)
    top = np.array([np.percentile(y[bins == b], 98) for b in ub])
    bot = np.array([np.percentile(y[bins == b], 2) for b in ub])
    top = ndimage.median_filter(top, 5)
    bot = ndimage.median_filter(bot, 5)
    k = np.searchsorted(ub, bins)
    t_, b_ = top[k], bot[k]
    mid = (t_ + b_) / 2
    h = np.maximum((t_ - b_) / 4, 1e-4)                       # half a row's height
    upper = y >= mid
    yc = np.where(upper, (mid + t_) / 2, (b_ + mid) / 2)
    pitch = 2 * h * BEAD_ASPECT
    phase = np.where(upper, 0.0, 0.25)                        # the master's rows sit slightly staggered
    q = s / pitch + phase
    u = 2 * (q - np.round(q))                                 # -1..1 across a bead
    v = np.clip((y - yc) / h, -1, 1)
    nz = np.sqrt(np.clip(1 - 0.85 * u ** 2 - 0.85 * v ** 2, 0, 1))
    nrm = np.stack([0.9 * u, 0.9 * v, nz + 0.05], 1)
    nrm /= np.linalg.norm(nrm, axis=1, keepdims=True)
    L = LIGHT / np.linalg.norm(LIGHT)
    diff = np.clip(nrm @ L, 0, 1)
    refl = 2 * (nrm @ L)[:, None] * nrm - L
    spec = np.clip(refl[:, 2], 0, 1) ** 40
    shade = 0.12 + 0.88 * diff + 0.8 * spec
    # master bead pixels: the two red rows under the mouth (BEAD_BOX, master pixels), saturated red or their white
    # highlights (the beard round them is a browner red: saturation < 0.7)
    m = np.asarray(Image.open(HERE / 'references_hd' / '01_front.png').convert('RGBA'), np.float64)
    x0, y0, x1, y1 = BEAD_BOX
    mb = m[y0:y1, x0:x1]
    mh = hsv(mb[..., :3])
    red_m = ((mh[..., 0] < 0.04) | (mh[..., 0] > 0.96)) & (mh[..., 1] > 0.75) & (mb[..., 0] > 40)
    hi_m = (mb[..., 0] > 200) & (mb[..., 1] > 150)
    keep = (mb[..., 3] > 200) & (red_m | (hi_m & ndimage.binary_dilation(red_m, iterations=2)))
    pal = mb[..., :3][keep]
    pal = pal[np.argsort(pal @ [0.2126, 0.7152, 0.0722])]
    pal = lin_to_srgb(ndimage.uniform_filter1d(srgb_to_lin(pal), max(len(pal) // 64, 1), axis=0))   # palette stops, no pixel noise
    rank = np.argsort(np.argsort(shade)) / max(len(shade) - 1, 1)
    bead = pal[np.clip(np.round(rank * (len(pal) - 1)).astype(int), 0, len(pal) - 1)]
    # the value step of A's rest region (skin, beard, hair): the band leaves that region, so it takes the gain here
    gain = rest_gain('a')
    bead = lin_to_srgb(srgb_to_lin(bead) * gain)
    w = np.clip(ndimage.gaussian_filter(band.astype(np.float64), 0.6) * 1.6, 0, 1) * box
    w[band] = 1.0
    full = col.copy()
    full[band] = bead
    out = col * (1 - w[..., None]) + full * w[..., None]
    excl = ndimage.binary_dilation(band, iterations=1) & cov
    Image.fromarray((excl * 255).astype(np.uint8), 'L').save(T / 'rob_a_band_mask.png')
    report['bead_band'] = {'texels': int(band.sum()), 'axis_xz': [round(cx, 4), round(cz, 4)], 'radius_m': round(rad, 4),
                           'row_height_mm': round(float(np.median(2 * h)) * 1000, 1),
                           'bead_pitch_mm': round(float(np.median(pitch)) * 1000, 1),
                           'master_pixels': int(len(pal)), 'gain': gain}
    return out


def rest_gain(tier):
    return next(r_['gain'] for r_ in json.load(open(HERE / 'scripts' / 'tier_regions.json'))[tier]
                if r_['name'].startswith('rest'))


def whites(col):
    """B: eye whites and teeth out of the rest ramp, its gain applied here"""
    met = load(f'rob_{TIER}_metallic_2k.png', 'L') / 255
    lum = srgb_to_lin(col) @ [0.2126, 0.7152, 0.0722]
    wm = cov & (lum > WHITE_LUM) & (met < 0.5) & (pos[..., 1] > WHITE_Y)
    gain = rest_gain(TIER)
    out = col.copy()
    out[wm] = lin_to_srgb(srgb_to_lin(col[wm]) * gain)
    Image.fromarray((wm * 255).astype(np.uint8), 'L').save(T / f'rob_{TIER}_white_mask.png')
    report['whites'] = {'texels': int(wm.sum()), 'gain': gain}
    return out


def helmet_texels():
    """texel mask of the helmet piece: the LOD0 connected component over the head (bind y min > 1.1 m)"""
    d = np.load(HERE / 'work' / 'lod0_before.npz')
    P, Tr = d['pos'], d['tri']
    key = np.round(P / 1e-5).astype(np.int64)
    _, wl = np.unique(key, axis=0, return_inverse=True)
    wl = wl.reshape(-1)
    nv = wl.max() + 1
    a = np.r_[wl[Tr[:, 0]], wl[Tr[:, 1]], wl[Tr[:, 2]]]
    b = np.r_[wl[Tr[:, 1]], wl[Tr[:, 2]], wl[Tr[:, 0]]]
    _, lab = connected_components(coo_matrix((np.ones(len(a)), (a, b)), shape=(nv, nv)), directed=False)
    tl = lab[wl[Tr[:, 0]]]
    best, area = None, 0
    for c in np.unique(tl):
        v = P[Tr[tl == c].ravel()]
        if v[:, 1].min() > 1.1 and abs(np.median(v[:, 0])) < 0.03 and (tl == c).sum() > area:
            best, area = c, (tl == c).sum()
    out = np.zeros((S, S), bool)
    out[cov] = tl[tri_id[cov]] == best
    report['helmet_triangles'] = int(area)
    return out


def helmet_hair(col, maps):
    """C: socket plates and brim front repainted with the dome's own hair (rows 2, 3)"""
    helm = helmet_texels()
    p = pos[helm]
    cx, cz = np.median(p[:, 0]), np.median(p[:, 2])
    th = np.full((S, S), np.nan)
    th[helm] = np.degrees(np.arctan2(p[:, 0] - cx, p[:, 2] - cz))
    hs = hsv(col)
    sat, val = hs[..., 1], hs[..., 2]
    hair = helm & (sat < 0.22) & (val > 0.35)
    # sockets: non-hair texels round each horn's base, closed and grown 2 texels into the hair
    win_s = helm & (np.abs(th) >= SOCKET_THETA[0]) & (np.abs(th) <= SOCKET_THETA[1]) \
        & (pos[..., 1] > 1.13) & (pos[..., 1] < 1.27)
    sock = win_s & ~hair
    sock = ndimage.binary_opening(sock, iterations=1)
    sock = ndimage.binary_fill_holes(ndimage.binary_closing(sock, iterations=3))
    sock = ndimage.binary_dilation(sock, iterations=2) & win_s
    # brim front: skin-coloured texels (forehead and the eyebrows inside it) on the helmet's lower front
    win_b = helm & (np.abs(th) <= BRIM_THETA) & (pos[..., 1] < BRIM_Y)
    skin = win_b & (hs[..., 0] * 360 < 40) & (sat > 0.18) & (val > 0.25)
    skin = ndimage.binary_opening(skin, iterations=1)
    brim = ndimage.binary_fill_holes(ndimage.binary_closing(skin, iterations=4))
    brim = ndimage.binary_dilation(brim, iterations=2) & win_b
    # cylindrical coordinates round the head axis; the radius taken relative to the helmet's outermost radius at that
    # angle and height (the helmet is oval: a plain 3D turn of a front texel lands off the surface at the side)
    rr = np.hypot(pos[..., 0] - cx, pos[..., 2] - cz)
    tb = np.floor((th[helm] + 180) / 3).astype(int) % 120
    yb = np.clip(((pos[helm][:, 1] - 1.10) / 0.005).astype(int), 0, 59)
    rmax = np.zeros((120, 60))
    np.maximum.at(rmax, (tb, yb), rr[helm])
    rmax = ndimage.maximum_filter(rmax, size=(3, 1), mode='wrap')
    RM = float(np.median(rr[helm]))

    def feature(theta, y, r):
        b = np.floor((theta + 180) / 3).astype(int) % 120
        k = np.clip(((y - 1.10) / 0.005).astype(int), 0, 59)
        rn = r / np.maximum(rmax[b, k], 1e-4)
        return np.c_[RM * np.radians(theta), y, RN_SCALE * rn]

    def fill(arrays, target, turn, src):
        """every target texel copies the source texel nearest to its own place turned by `turn` degrees round the
        head axis (one turn per side: neighbouring targets read neighbouring sources, no flat copies of one texel)"""
        sy, sx = np.nonzero(src)
        sf = feature(th[src], pos[src][:, 1], rr[src])
        sf = np.r_[sf, sf + [2 * np.pi * RM, 0, 0], sf - [2 * np.pi * RM, 0, 0]]   # wrap at +-180 deg
        sid = np.tile(np.arange(len(sy)), 3)
        ty, tx = np.nonzero(target)
        tt = th[target]
        dist, idx = cKDTree(sf).query(feature(tt + turn(tt), pos[target][:, 1], rr[target]))
        got = sid[idx]
        w = np.clip(ndimage.gaussian_filter(target.astype(np.float64), 0.8) * 1.4, 0, 1) * helm
        w[target] = 1.0
        out = []
        for arr, kind in arrays:
            full = arr.copy()
            val_ = arr[sy[got], sx[got]]
            if kind == 'normal':                              # half strength round +z (tangent frames may differ)
                nv = val_ / 255 * 2 - 1
                nv[:, :2] *= 0.5
                nv /= np.linalg.norm(nv, axis=1, keepdims=True)
                val_ = (nv + 1) / 2 * 255
            full[ty, tx] = val_
            ww = w if arr.ndim == 2 else w[..., None]
            out.append((arr * (1 - ww) + full * ww, kind))
        return out, np.percentile(dist, [50, 95]).round(4).tolist()

    arrays = [(col, 'colour')] + maps
    # sockets first, from the hair behind them (40 deg toward the back); then the brim front from the brim's sides
    # (65 deg out), which may read the repainted sockets' lower edge
    arrays, d_sock = fill(arrays, sock & helm, lambda t: SOCKET_TURN * np.sign(t), helm & ~sock & ~brim & hair)
    hs2 = hsv(arrays[0][0])
    hair2 = helm & (hs2[..., 1] < 0.22) & (hs2[..., 2] > 0.35)
    arrays, d_brim = fill(arrays, brim & helm, lambda t: BRIM_TURN * np.where(t < 0, -1, 1), helm & ~brim & hair2)
    out = [a_ for a_, _ in arrays]
    report['helmet_hair'] = {'socket_texels': int(sock.sum()), 'brim_texels': int(brim.sum()),
                             'turn_deg': {'socket': SOCKET_TURN, 'brim': BRIM_TURN},
                             'source_dist_p50_p95': {'socket': d_sock, 'brim': d_brim},
                             'axis_xz': [round(cx, 4), round(cz, 4)]}
    return out


col = load(f'rob_{TIER}_steel.png')
if TIER == 'a':
    col = bead_band(col)
elif TIER == 'b':
    col = whites(col)
elif TIER == 'c':
    nrm = load(f'rob_{TIER}_normal.png')
    mr = load(f'rob_{TIER}_metal_rough.png')
    met = load(f'rob_{TIER}_metallic_2k.png', 'L')
    assert nrm.shape[:2] == mr.shape[:2] == met.shape == (S, S)
    col, nrm, mr, met = helmet_hair(col, [(nrm, 'normal'), (mr, 'mr'), (met, 'metallic')])
    save(nrm, f'rob_{TIER}_normal_fixed.png')
    save(mr, f'rob_{TIER}_metal_rough_fixed.png')
    save(met, f'rob_{TIER}_metallic_2k_fixed.png', 'L')
save(col, f'rob_{TIER}_fixed.png')
json.dump(report, open(HERE / 'work' / f'f5_paint_{TIER}.json', 'w'), indent=1)
print('F5', report)
