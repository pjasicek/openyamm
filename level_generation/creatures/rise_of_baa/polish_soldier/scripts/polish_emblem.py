#!/usr/bin/env python3
"""Soldier of Baa chest griffin, texture polish (rob_POLISH, 2026-12-11). User: "the chest logo/texturing is off".
Tier A's blue griffin rendered as a flat royal blue sticker over the quilted gambeson: it sat in the blue-cloth region
(the ramp of the sleeves and trousers, hue 228) and decal_masters.py had pasted the master's flat pixels with only a
fine high-pass of the paint. Tier B's white griffin is pure white with a dark halo (the master's outline). Maestro
(xm1205 / xm1206 front stand frames, polish_maestro_emblem.py): A's griffin is a dark indigo (37,28,138), B's a
lavender white (192,190,237).

Per tier, on the LOD0 maps of the given GLB (layout and every other map untouched):
1. rendered albedo R = base colour through its region ramps (the engine rule, as viewer_variants.py bakes it);
2. the emblem e: A = the blue-cloth region channel inside the chest island; B = the white hole in the blue-cloth
   channel inside the tunic island (round blobs, the buttons, kept as they are); B's dark halo = dark texels within
   4 of the griffin;
3. the cloth under emblem and halo: the cloth colour round it (normalised blur over the cloth texels) times the cloth
   relief of the tier's own Meshy paint (which has no griffin: quilting channels, folds, weave);
4. the emblem colour: Maestro's colour, modulated by the cloth's broad shading (cloth blur / its median), the same
   cloth relief (the quilting runs through the embroidery) and half of the old emblem's own drawing;
5. a soft embroidered edge (feathered, a little stitch noise) and a faint shadow ring outside it;
6. the zone (emblem + halo + 6 texels) leaves every region channel: its final colour is in the base colour; outside
   it nothing changes. The normal map gets the embroidery's slight raised edge on Meshy's cloth normal.
Usage: polish_emblem.py <in.glb> <out dir> [tiers, default ab]   -> <out dir>/<image name>.png per changed image,
       report.json"""
import io
import json
import os
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

SRC, OUT = Path(sys.argv[1]), Path(sys.argv[2])
TIERS = sys.argv[3] if len(sys.argv) > 3 else 'ab'
PROJECT = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_soldier_claude')
W = np.array([0.2126, 0.7152, 0.0722])
# UV boxes of the chest emblem (fractions, v down): the main chest island, and the upper-chest island under the collar
# that holds the griffin's head and wing tops (e11: left untouched, it kept A's old royal blue and B's white there,
# a white wedge between head and wing once B's griffin was lavender)
BOXES = [(0.58, 0.0, 0.84, 0.18), (0.555, 0.165, 0.665, 0.295)]
BLUE_CH = 2                                        # region channel of the blue cloth in both tiers
CFG = {
    'a': dict(material='Guard_A', job='retexture_body_a_v1', maestro=(37, 28, 138), gain=1.0, structure=0.7,
              medium=1.0, fine=0.35, expo_max=1.5, halo_reach=5, halo_dark=0.6),
    # B: Maestro's xm1206 stand frame griffin is (162, 158, 205) (chest box, polish_maestro_emblem.py); the viewer
    # lifts and greys a pale texel (189, 187, 234) to (207, 206, 224), so the texture aims below his colour
    'b': dict(material='Guard_B', job='retexture_body_b_v1', maestro=(152, 147, 226), gain=1.0, structure=0.7,
              medium=1.0, fine=0.35, expo_max=0.6, halo_reach=30, halo_dark=0.75),
}
# expo_max: highlights stop this many stops over Maestro's colour. A keeps its pebbled highlights (+1.5); B stops at
# +0.6, as a pale lavender over 1.5x saturates to white
RELIEF_SIGMA, EDGE_SIGMA, RING_DARK, ZONE_PAD, BUMP = 8.0, 0.9, 0.22, 6, 1.2

rng = np.random.default_rng(7)
DEBUG = os.environ.get('EMBLEM_DEBUG') == '1'   # mask sheets debug_<tier>.png, rendered_before, alpha


def lin(s):
    return np.where(s <= 0.04045, s / 12.92, ((s + 0.055) / 1.055) ** 2.4)


def srgb(l):
    l = np.clip(l, 0, 1)
    return np.where(l <= 0.0031308, l * 12.92, 1.055 * l ** (1 / 2.4) - 0.055)


def read_glb(path):
    raw = path.read_bytes()
    jl = struct.unpack_from('<I', raw, 12)[0]
    return json.loads(raw[20:20 + jl]), raw[28 + jl:]


DOC, BIN = read_glb(SRC)
# small islands under the griffin found on the model (white_on_chest.py): UV box, 3D box of the triangles (bind pose,
# metres, +z front). e13: the tip of the raised claw lies on a diamond island of its own, B's stayed white.
SMALL_ISLANDS = [((0.80, 0.575, 0.85, 0.625), (-0.15, 1.2, 0.02, 0.15, 1.5, 0.2))]


def accessor(i):
    ct = {5121: np.uint8, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
    nc = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}
    a = DOC['accessors'][i]
    v = DOC['bufferViews'][a['bufferView']]
    dt = np.dtype(ct[a['componentType']]); n = nc[a['type']]
    stride = v.get('byteStride', dt.itemsize * n)
    off = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    raw = np.frombuffer(BIN, np.uint8, count=stride * (a['count'] - 1) + dt.itemsize * n, offset=off)
    return np.lib.stride_tricks.as_strided(raw, (a['count'], dt.itemsize * n), (stride, 1)).copy() \
        .view(dt).reshape(a['count'], n).astype(float)


def footprint(S, uvbox, box3d):
    """Texels covered by the LOD0 body triangles whose UV centroid is in uvbox and 3D centroid in box3d."""
    mi = next(i for i, m in enumerate(DOC['materials']) if m['name'] == 'Guard_A')
    lo, hi = np.array(box3d[:3]), np.array(box3d[3:])
    out = np.zeros((S, S), bool)
    for mesh in DOC['meshes']:
        if 'LOD' in mesh['name'] or 'Shadow' in mesh['name']:
            continue
        for p in mesh['primitives']:
            if p.get('material') != mi:
                continue
            P = accessor(p['attributes']['POSITION']); U = accessor(p['attributes']['TEXCOORD_0'])
            tri = accessor(p['indices']).astype(int).reshape(-1, 3)
            c, cu = P[tri].mean(1), U[tri].mean(1)
            sel = np.all(c >= lo, 1) & np.all(c <= hi, 1) & (cu[:, 0] >= uvbox[0]) & (cu[:, 0] <= uvbox[2]) & \
                (cu[:, 1] >= uvbox[1]) & (cu[:, 1] <= uvbox[3])
            for k in np.nonzero(sel)[0]:
                t = U[tri[k]] * S
                x0, y0 = np.floor(t.min(0)).astype(int); x1, y1 = np.ceil(t.max(0)).astype(int)
                xs, ys = np.meshgrid(np.arange(x0, x1 + 1), np.arange(y0, y1 + 1))
                pts = np.stack([xs.ravel() + 0.5, ys.ravel() + 0.5], 1)
                m_ = np.array([[t[1, 0] - t[0, 0], t[2, 0] - t[0, 0]], [t[1, 1] - t[0, 1], t[2, 1] - t[0, 1]]])
                if abs(np.linalg.det(m_)) < 1e-9:
                    continue
                bc = np.linalg.solve(m_, (pts - t[0]).T).T
                ok = (bc[:, 0] >= -0.02) & (bc[:, 1] >= -0.02) & (bc.sum(1) <= 1.02)
                ix, iy = xs.ravel()[ok], ys.ravel()[ok]
                good = (ix >= 0) & (ix < S) & (iy >= 0) & (iy < S)
                out[iy[good], ix[good]] = True
    return out


def image(tex):
    im = DOC['images'][DOC['textures'][tex]['source']]
    v = DOC['bufferViews'][im['bufferView']]
    s = v.get('byteOffset', 0)
    return Image.open(io.BytesIO(BIN[s:s + v['byteLength']])), im.get('name')


def ramp(colors, t):
    c = np.array(colors, float)
    x = np.clip(t, 0, 1) * (len(c) - 1)
    i = np.minimum(x.astype(int), len(c) - 2)
    f = (x - i)[..., None]
    return c[i] * (1 - f) + c[i + 1] * f


def bake(base_l, mask4, ramps):
    lum = base_l @ W
    out = base_l.copy()
    for c, reg in enumerate(ramps):
        lo, hi = reg['range']
        out = out * (1 - mask4[..., c:c + 1]) + ramp(reg['colors'], (lum - lo) / (hi - lo)) * mask4[..., c:c + 1]
    return out


def nblur(a, m, sig):
    """Blur of a over the texels in m only (normalised convolution), any number of channels."""
    w = ndimage.gaussian_filter(m.astype(float), sig)
    if a.ndim == 3:
        return np.stack([ndimage.gaussian_filter(a[..., k] * m, sig) for k in range(a.shape[2])], -1) / np.maximum(w, 1e-6)[..., None]
    return ndimage.gaussian_filter(a * m, sig) / np.maximum(w, 1e-6)


def nfill(a, m, sigmas=(12.0, 40.0, 120.0)):
    """nblur of a over m at the first sigma whose kernel holds enough of m (texels enclosed far from m, as the cloth
    between the griffin's limbs, take a wider reach instead of going black)."""
    out = np.zeros_like(a, dtype=float)
    done = np.zeros(m.shape, bool)
    for s in sigmas:
        w = ndimage.gaussian_filter(m.astype(float), s)
        take = ~done & ((w > 0.02) | (s == sigmas[-1]))
        out[take] = nblur(a, m, s)[take]
        done |= take
    return out


def hsv(l):
    h = np.asarray(Image.fromarray((srgb(l) * 255).astype(np.uint8)).convert('HSV')).astype(float) / 255
    return h[..., 0] * 360, h[..., 1], h[..., 2]


def round_blobs(m, S):
    """Small round connected blobs of m (buttons, studs)."""
    el, en = ndimage.label(m)
    out = np.zeros_like(m)
    for k, sl in enumerate(ndimage.find_objects(el), 1):
        sub = el[sl] == k
        area = int(sub.sum()); ext = max(sub.shape)
        if ext < 0.014 * S and area > 0.5 * ext * ext * np.pi / 4:
            out[sl] |= sub
    return out


OUT.mkdir(parents=True, exist_ok=True)
report = {}
for t in TIERS:
    cfg = CFG[t]
    mat = next(m for m in DOC['materials'] if m['name'] == cfg['material'])
    base_im, base_name = image(mat['pbrMetallicRoughness']['baseColorTexture']['index'])
    mask_im, mask_name = image(mat['extras']['openyamm_region_mask']['index'])
    nrm_im, nrm_name = image(mat['normalTexture']['index'])
    ramps = mat['extras']['openyamm_region_ramps']
    base = lin(np.asarray(base_im.convert('RGB')).astype(float) / 255)
    S = base.shape[0]
    m4_1k = np.asarray(mask_im.convert('RGBA')).astype(float) / 255
    M = m4_1k.shape[0]
    m4 = np.stack([np.asarray(Image.fromarray((m4_1k[..., k] * 255).astype(np.uint8)).resize((S, S), Image.BILINEAR))
                   for k in range(4)], -1).astype(float) / 255
    R = bake(base, m4, ramps)
    H, Sat, V = hsv(R)
    blue_reg = m4[..., BLUE_CH]
    blue = (H > 200) & (H < 268) & (Sat > 0.35)
    white = (Sat < 0.3) & (V > 0.5)
    lumR = R @ W
    if t == 'a':
        cloth_c = white & (blue_reg < 0.5)
        seed = cloth_c | (blue_reg > 0.5)
    else:
        cloth_c = blue & (blue_reg > 0.5)
        seed = cloth_c | white | (blue_reg < 0.5)
    # per box, the island holding the most cloth texels
    chest = np.zeros((S, S), bool)
    for bx in BOXES:
        box = np.zeros((S, S), bool)
        box[int(bx[1] * S):int(bx[3] * S), int(bx[0] * S):int(bx[2] * S)] = True
        # padded, so the closing keeps the island's texels on the atlas edge (the main island reaches v = 0, and an
        # unpadded closing dropped its top texel row)
        closed = ndimage.binary_closing(np.pad(seed & box, 4), iterations=2)[4:-4, 4:-4]
        lab, n = ndimage.label(closed)
        big = np.bincount(lab[cloth_c & box & (lab > 0)]).argmax()
        island = ndimage.binary_fill_holes(lab == big) & box
        print('ISLAND', t, bx, int(island.sum()), 'texels')
        chest |= island
    for uvbox, box3d in SMALL_ISLANDS:
        island = ndimage.binary_dilation(footprint(S, uvbox, box3d), iterations=2)
        print('ISLAND', t, uvbox, int(island.sum()), 'texels (footprint)')
        chest |= island
    if t == 'a':
        # the griffin is partly the blue-cloth region, partly blue painted into the base (decal_masters): both count
        # (dark navy outlines and shading included: blueness = how far blue stands above red and green)
        s8 = srgb(R)
        bi = (s8[..., 2] - np.maximum(s8[..., 0], s8[..., 1])) / np.maximum(s8[..., 2], 0.02)
        alpha_hue = np.clip((bi - 0.08) / 0.22, 0, 1)
        alpha_src = np.maximum(np.clip((blue_reg - 0.12) / 0.6, 0, 1), alpha_hue) * chest
        # the master's black drawing lines (feather and limb outlines) belong to the emblem: near-black texels next
        # to the blue, darker than a third of the quilting
        cl_med = float(np.median(lumR[cloth_c & chest]))
        near_blue = ndimage.binary_dilation(alpha_src > 0.5, iterations=4)
        lines = near_blue & (lumR < 0.3 * cl_med) & chest
        alpha_src = np.where(lines, np.maximum(alpha_src, np.clip((0.3 * cl_med - lumR) / (0.15 * cl_med), 0, 1)),
                             alpha_src)
        e = alpha_src > 0.5
        el, en = ndimage.label(e)
        sizes = np.bincount(el.ravel()); sizes[0] = 0
        e = (sizes >= 30)[el]
        # pin holes inside the griffin (pebbles of the paint under it) close
        hl, hn = ndimage.label(~e & chest)
        hs = np.bincount(hl.ravel()); hs[0] = 0
        pin = (hs < 40)[hl] & (hl > 0)
        e = e | pin
        alpha_src = np.where(pin, 1.0, alpha_src)
        alpha_src = alpha_src * ndimage.binary_dilation(e, iterations=3)
        keep = np.zeros_like(e)
        rebuild = ((blue_reg > 0.02) | (alpha_src > 0.02)) & chest
    else:
        cand = (blue_reg < 0.5) & white & chest
        keep = ndimage.binary_dilation(round_blobs(cand, S), iterations=2)
        e = cand & ~keep
        el, en = ndimage.label(e)
        sizes = np.bincount(el.ravel()); sizes[0] = 0
        e = (sizes >= 30)[el]
        near = ndimage.binary_dilation(e, iterations=3) & chest & ~keep & (blue_reg < 0.5)
        lo = float(np.percentile(lumR[near & ~e], 10)); hi = float(np.median(lumR[e]))
        alpha_src = np.clip((lumR - lo) / max(hi - lo, 1e-4), 0, 1) * near
        rebuild = near | e
        # Meshy's pale streaks in the blue cloth next to the griffin (a light shaft between its head and wing read
        # as a white wedge once the griffin was no longer white) are rebuilt as cloth
        streak = chest & (blue_reg >= 0.5) & (Sat < 0.45) & (V > 0.5) & ~keep & ~e & \
            ndimage.binary_dilation(e, iterations=14)
        rebuild = rebuild | streak
        print('STREAK', t, int(streak.sum()), 'texels rebuilt as cloth')
    # dark halo round the griffin (the master's outline and dark anti-aliased edge), rebuilt as cloth; the cloth
    # reference leaves out dark outliers (halo remnants, deep folds). B's master sat in a wide dark shadow that filled
    # the spaces between its limbs (Maestro's has none): B reaches further and takes the half-dark texels too
    cmed = float(np.median(lumR[cloth_c & chest & ~ndimage.binary_dilation(e, iterations=6)]))
    halo = ndimage.binary_dilation(e, iterations=cfg['halo_reach']) & ~e & chest & ~keep & \
        (lumR < cfg['halo_dark'] * cmed)
    print('HALO', t, int(halo.sum()), 'texels rebuilt as cloth')
    if DEBUG:
        dn = ndimage.binary_dilation(e, iterations=cfg['halo_reach']) & ~e & (lumR < cfg['halo_dark'] * cmed)
        print('HALO-MISS', t, 'dark near', int(dn.sum()), 'outside chest', int((dn & ~chest).sum()), 'kept',
              int((dn & keep).sum()))
        hm = np.zeros((S, S, 3), np.uint8); hm[chest] = (60, 60, 60); hm[dn & ~chest] = (255, 0, 0)
        hm[dn & keep] = (0, 255, 255); hm[halo] = (0, 160, 0); hm[e] = (255, 255, 0)
        Image.fromarray(hm).save(OUT / f'halo_{t}.png')
    rebuild = (rebuild | halo) & ~keep
    cloth = cloth_c & chest & ~ndimage.binary_dilation(rebuild, iterations=2) & ~keep & (lumR > 0.6 * cmed)
    # the tier's own Meshy paint (no griffin there): its broad shading and its relief at two scales; bright stray
    # blobs (B's paint has a few white specks) are filled from round them first
    raw = lin(np.asarray(Image.open(PROJECT / 'meshy' / cfg['job'] / 'texture_urls_0_base_color.png').convert('RGB')
                         .resize((S, S), Image.LANCZOS)).astype(float) / 255)
    lr = np.log2(np.maximum(raw @ W, 1e-4))
    stray = ndimage.binary_opening((lr - nblur(lr, chest, RELIEF_SIGMA) > 1.0) & chest, iterations=3)
    stray = ndimage.binary_dilation(stray, iterations=3)
    lr = np.where(stray, nblur(lr, chest & ~stray, 3.0), lr)
    broad = nblur(lr, chest, RELIEF_SIGMA)
    fine = lr - ndimage.gaussian_filter(lr, 1.5)                   # the weave and pebbles
    medium = ndimage.gaussian_filter(lr, 1.5) - broad              # quilting channels, seams, folds
    relief = np.clip(fine + medium, -1.5, 1.5)
    # layout check: the raw paint's relief against the shipped base's relief on the cloth (same layout -> high)
    lb = np.log2(np.maximum(base @ W, 1e-4))
    hb = lb - nblur(lb, chest, RELIEF_SIGMA)
    corr = float(np.corrcoef(relief[cloth], hb[cloth])[0, 1])
    # cloth under the griffin: the shipped cloth's colour and level round it, the paint's relief (its luminance over
    # its own local mean). e15 took the paint's luminance times a gain fitted on the cloth round it: B's wide halo is
    # where the master's darker cloth was pasted over a lighter paint, and the rebuilt cloth came out a pale patch
    level = nfill(lumR, cloth)
    chroma_c = nfill(R / np.maximum(lumR, 1e-5)[..., None], cloth)
    cloth_under = chroma_c * (level * 2.0 ** np.clip(lr - broad, -1.5, 1.5))[..., None]
    # the emblem: Maestro's colour with the paint's broad shading (+-0.5 stop), the quilting and folds through it
    # (fine weave damped), and the old emblem's own drawing lines (2-4 texels) damped
    le = np.log2(np.maximum(lumR, 1e-4))
    struct_ = np.clip(ndimage.gaussian_filter(le, 1.0) - nblur(le, e, 4.0), -2.5, 1.0) * e
    shade = np.clip(broad - float(np.median(broad[cloth])), -0.5, 0.5)
    mc = lin(np.array(cfg['maestro'], float) / 255)
    expo = shade + cfg['medium'] * medium + cfg['fine'] * fine + cfg['structure'] * struct_
    # highlights stop at cfg expo_max stops over Maestro's colour (e13: B's old drawing on the upper-chest island, white
    # stretched bars, reached +1.5 stops and stayed white)
    print('EXPO', t, 'p50/p90/p99 %.2f %.2f %.2f' % tuple(np.percentile(expo[e], [50, 90, 99])),
          'over max %.2f %%' % (100 * float((expo[e] > cfg['expo_max']).mean())))
    emblem = mc[None, None, :] * (cfg['gain'] * 2.0 ** np.clip(expo, -2, cfg['expo_max']))[..., None]
    if DEBUG:
        dbg = np.zeros((S, S, 3), np.uint8)
        dbg[chest] = (60, 60, 60); dbg[cloth] = (0, 120, 0)
        dbg[ndimage.binary_dilation(rebuild, iterations=ZONE_PAD) & chest] = (0, 0, 160)
        dbg[rebuild] = (255, 0, 0); dbg[e] = (255, 255, 0); dbg[keep] = (0, 255, 255)
        Image.fromarray(dbg).save(OUT / f'debug_{t}.png')
        Image.fromarray((srgb(R) * 255 + 0.5).astype(np.uint8)).save(OUT / f'rendered_before_{t}.png')
        Image.fromarray((alpha_src * 255).astype(np.uint8)).save(OUT / f'alpha_{t}.png')
    # soft embroidered edge (the mask's own anti-aliasing, softened) with a little stitch noise, a faint shadow
    # just outside it
    noise = ndimage.gaussian_filter(rng.standard_normal((S, S)), 0.7); noise /= noise.std()
    es = ndimage.gaussian_filter(alpha_src, EDGE_SIGMA * 0.6)
    ee = np.clip(es + 0.12 * noise * (es > 0.03) * (es < 0.97), 0, 1) * ~keep
    ring = np.clip(ndimage.gaussian_filter(alpha_src, 2.2) - ee, 0, 1) * ~keep
    ring = ring / max(float(ring.max()), 1e-6)
    cloth_fill = np.where(rebuild[..., None], cloth_under, R)
    newR = cloth_fill * (1 - ee[..., None]) * (1 - RING_DARK * ring[..., None]) + emblem * ee[..., None]
    newR = np.where(keep[..., None], R, newR)
    # the zone leaves every region at 1K; the base colour carries the final colour over its whole 2K footprint
    zone = ndimage.binary_dilation(rebuild, iterations=ZONE_PAD) & chest
    z1 = np.asarray(Image.fromarray(zone.astype(np.uint8) * 255).resize((M, M), Image.BOX)) > 0
    z1 = ndimage.binary_dilation(z1, iterations=1)
    foot = np.asarray(Image.fromarray(ndimage.binary_dilation(z1, iterations=1).astype(np.uint8) * 255)
                      .resize((S, S), Image.NEAREST)) > 0
    outR = np.where(zone[..., None], newR, R)
    if DEBUG:
        dk = zone & ~e & ((outR @ W) < 0.35 * cmed)
        d2 = np.asarray(Image.open(OUT / f'debug_{t}.png')).copy(); d2[dk] = (255, 0, 255)
        Image.fromarray(d2).save(OUT / f'debug_{t}.png')
        print('DARK', t, int(dk.sum()), 'in rebuild', int((dk & rebuild).sum()), 'cloth', int((dk & cloth).sum()),
              'blue_reg>0', int((dk & (blue_reg > 0.02)).sum()), 'ring>0.3', int((dk & (ring > 0.3)).sum()))
    b8 = np.asarray(base_im.convert('RGB')).copy()
    b8[foot] = (srgb(outR[foot]) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(b8).save(OUT / f'{base_name}.png')
    m_out = m4_1k * (1 - z1[..., None])
    Image.fromarray((np.clip(m_out, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(OUT / f'{mask_name}.png')
    if DEBUG:
        mo = np.stack([np.asarray(Image.fromarray((np.clip(m_out[..., k], 0, 1) * 255).astype(np.uint8))
                                  .resize((S, S), Image.BILINEAR)) for k in range(4)], -1).astype(float) / 255
        Ra = bake(lin(b8.astype(float) / 255), mo, ramps)
        Image.fromarray((srgb(Ra) * 255 + 0.5).astype(np.uint8)).save(OUT / f'rendered_after_{t}.png')
    # normal: Meshy's cloth normal stays (it never had the griffin); the embroidery adds a slight raised edge
    nm = np.asarray(nrm_im.convert('RGB')).astype(float) / 127.5 - 1
    N = nm.shape[0]
    h = np.asarray(Image.fromarray((ee * 255).astype(np.uint8)).resize((N, N), Image.BOX)).astype(float) / 255
    h = ndimage.gaussian_filter(h, 0.6) * BUMP
    du = np.gradient(h, axis=1); dv = -np.gradient(h, axis=0)
    nn = nm.copy(); nn[..., 0] -= du; nn[..., 1] -= dv
    nn /= np.linalg.norm(nn, axis=-1, keepdims=True)
    Image.fromarray(np.clip((nn + 1) * 127.5 + 0.5, 0, 255).astype(np.uint8)).save(OUT / f'{nrm_name}.png')
    # continuity of the cloth normal through the emblem: fine-band energy inside vs round it
    e1 = np.asarray(Image.fromarray(e.astype(np.uint8) * 255).resize((N, N), Image.BOX)) > 127
    c1 = np.asarray(Image.fromarray(cloth.astype(np.uint8) * 255).resize((N, N), Image.BOX)) > 127
    band = np.hypot(*(nm[..., k] - ndimage.gaussian_filter(nm[..., k], 3) for k in (0, 1)))
    core = ndimage.binary_erosion(e, iterations=1)

    def med(a, m):
        return [int(round(x)) for x in np.median(srgb(a[m]) * 255, 0)]
    report[t] = dict(images=[base_name, mask_name, nrm_name], emblem_texels=int(e.sum()), halo_texels=int(halo.sum()),
                     kept_texels=int(keep.sum()), zone_texels=int(zone.sum()), relief_corr=round(corr, 3),
                     before_srgb=med(R, core), after_srgb=med(outR, core), cloth_srgb=med(R, cloth),
                     normal_band_inside=round(float(band[e1].mean()), 4), normal_band_cloth=round(float(band[c1].mean()), 4),
                     emblem_factors=dict(shade=round(float(np.median(shade[core])), 3),
                                         relief=round(float(np.median(relief[core])), 3),
                                         structure=round(float(np.median(struct_[core])), 3)))
    print('EMBLEM', t, json.dumps(report[t]))
json.dump(report, open(OUT / 'report.json', 'w'), indent=1)
