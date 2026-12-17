#!/usr/bin/env python3
"""Audit F5 paint pass (Rise of Baa close-up audit, 2026-12-12; rise_of_baa/audit_20261212/soldier/REVIEW.md rows 4,
5, 6): edits the LOD0 body maps of every tier in an exported rob_soldier GLB, after the emblem polish
(rise_of_baa/polish_soldier: polish_emblem.py, clean_smear.py) and before the gutter fill.

Why here and not in compose_tier.py / tier_regions.py: the installed body is the polish lane's v4, built on the grip
lane's v3 clips, which were edited on the exported GLB. A rebuild from build_candidate.sh would drop those clips and the
emblem. tier_regions.py has the same hand rule (below) for any later rebuild.

1. Hands (row 4; also row 8). The hand mesh (its own component, with the wrist that runs into the sleeve) takes no
   region weight past the cuff. Tier C's "red cloth" rule (hue 0-15/340-360, sat >= 0.45, no height band) took pink
   skin texels on the knuckles and fingers, and its master-red ramp drew them as blood-red blotches. Its "plate and
   mail" rule (sat <= 0.28) took pale skin, which drew as grey-black smudges. A's grey quilting rule did the same on
   the left fingertips. Meshy also painted cuff cloth (dark red, pink and white highlights) up to 5 cm onto the hand.
   Skin is judged by chroma: a texel more than 3 sigma off the hand's own skin (a*, b*) statistics is refilled. The
   first 8 mm past the cuff are refilled outright. The fill is the clean skin's smooth colour (normalized convolution)
   plus its fine detail, tiled; no nearest-texel streaks.
2. Cuffs (row 5). The sleeve is its own mesh. It ends in an open, ragged rim 1-2 cm before the wrist, and the wrist
   under it is thicker than the rim in places and pokes through. Meshy painted skin onto the rim's last triangles and
   dark cloth onto the wrist: the teeth. Each texel gets its t along the forearm axis (PCA of the forearm vertices,
   0 where the hand weight crosses 0.5); the rim comes from the sleeve's open boundary edges. Sleeve texels within
   CUFF of the rim's median t become a plain cuff band in the masters' colour: A the grey gambeson, B blue, C red.
   Wrist texels up to the rim's furthest tooth tip take the same cloth. The cuff then ends in one straight ring and
   the sleeve and the poking wrist meet in one colour. The band is the cloth's median colour plus the fine weave
   (clipped to its 3-97 % range) of a plain skirt patch of the same region, tiled mirrored, as in stripe_fix.py.
   Its mask takes that region (A grey quilting, B blue cloth, C red cloth), so the tier ramp draws it like the rest
   of the cloth. Skin-coloured sleeve texels past the band are refilled from the nearest clean sleeve texel round the
   same angle further up the arm (the stripes run along it).
3. Sash (row 6, A and B). On the flanks (|theta| 48-128 deg round the body axis, 0 = front) Meshy broke the sash: a
   white gambeson band and a smeared patch on A, blue tunic stripes on B. The band's height range lo/hi is measured on
   the clean front (|theta| 20-45) and back (130-180) and interpolated across the flank. Flank texels in the band take
   the back sash's texels at the same band height, theta mirrored into the back's clean range, mask included. On A,
   the smeared quilting above the band (up to 6 cm, |theta| 55-118) is copied from the quilting below the band,
   mirrored about it: the stitch lines are vertical. On B, the torn sash ends under the band (2.5 cm) take the tunic
   from 3 cm lower. Edges are soft by position (4 deg, 3 mm), never by face.

Usage: f5_paint.py <in glb> <out dir> [tiers, default abc]
Writes <out dir>/{gua_basecolor,gua_region_mask,rob_b_basecolor,rob_b_region_mask,rob_c_basecolor,rob_c_region_mask}.png
(the tiers given) and <out dir>/f5_report.json. Every edited map is re-padded from the centre-covered islands. The mask
alpha is padded the same way before it is box-downsampled to 1K. gutter_fill.py runs after this (f5_round.sh)."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import f5_texels as F  # noqa: E402
import texlib  # noqa: E402

POLISH_IMAGES = HERE.parent / 'rise_of_baa' / 'polish_soldier' / 'scripts' / 'polish_glb_images.py'
CUFF = {'a': 0.012, 'b': 0.015, 'c': 0.018}   # cuff band along the forearm (masters: A a thin grey ring, C 2 cm)
CUFF_SOFT = 0.003
LINING = 1.0          # wrist texels under the rim: cuff cloth at this brightness (they show through the rim)
RIM_SOFT = 0.003      # skin <-> lining blend across the rim
NAMES = {'a': ('gua_basecolor', 'gua_region_mask'), 'b': ('rob_b_basecolor', 'rob_b_region_mask'),
         'c': ('rob_c_basecolor', 'rob_c_region_mask')}
# region channel of the cuff cloth per tier (tier_regions.json order): A 3 grey quilting, B 2 blue cloth, C 1 red cloth
CUFF_CH = {'a': 3, 'b': 2, 'c': 1}
SASH_CH = 1


def _hsv(rgb):
    hsv = np.asarray(Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)[None]).convert('HSV'), np.float32)[0]
    return hsv[:, 0] * 360 / 255, hsv[:, 1] / 255, hsv[:, 2] / 255


def lab_ab(rgb):
    """CIE a*, b* (D65) of sRGB 0..255 colours (N x 3)."""
    c = rgb / 255.0
    lin = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    xyz = lin @ np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]]).T
    xyz /= np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([500 * (f[:, 0] - f[:, 1]), 200 * (f[:, 1] - f[:, 2])], 1)


def skin_like(rgb):
    """Lit skin (the reference texels and the skin painted onto sleeves)."""
    h, s, v = _hsv(rgb)
    return (h >= 4) & (h <= 35) & (s >= 0.15) & (s <= 0.62) & (v >= 0.5)


def not_skin(rgb):
    """Paint that is no skin at all, shading kept: saturated red, grey, blue or near black."""
    h, s, v = _hsv(rgb)
    red = ((h < 6) | (h > 340)) & (s > 0.55)
    return red | (s < 0.12) | ((h > 180) & (h < 300) & (s > 0.15)) | (v < 0.22)


def skin_fill(img, oy, ox, by, bx):
    """Skin for the texels (by, bx): the clean skin's smooth colour round them (normalized convolution in texture
    space over the clean texels (oy, ox), the smallest of sigma 4/8/16/32 texels with support) plus the fine detail
    (high-pass) of the clean skin, mirrored-tiled from its largest clean window. No nearest-texel streaks."""
    ok = np.zeros(img.shape[:2], np.float32)
    ok[oy, ox] = 1
    out = np.zeros((len(by), 3), np.float32)
    done = np.zeros(len(by), bool)
    for sig in (4, 8, 16, 32):
        wsum = ndimage.gaussian_filter(ok, sig)
        sup = wsum[by, bx] > 0.02
        take = sup & ~done
        if take.any():
            for c in range(3):
                v = ndimage.gaussian_filter(img[..., c] * ok, sig)
                out[take, c] = v[by[take], bx[take]] / wsum[by[take], bx[take]]
            done |= take
    if not done.all():
        out[~done] = np.median(img[oy, ox], axis=0)
    blur = np.stack([ndimage.gaussian_filter(img[..., c], 1.5) for c in range(3)], -1)
    hp = img - blur
    frac = ndimage.uniform_filter(ok, 32)
    cy, cx = np.unravel_index(np.argmax(frac), frac.shape)
    patch = hp[max(cy - 16, 0):cy + 16, max(cx - 16, 0):cx + 16]
    ph, pw = patch.shape[:2]
    my, mx = by % (2 * ph), bx % (2 * pw)
    return out + patch[np.where(my < ph, my, 2 * ph - 1 - my), np.where(mx < pw, mx, 2 * pw - 1 - mx)]


def smoothstep(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


def main():
    glb, out = Path(sys.argv[1]), Path(sys.argv[2])
    tiers = sys.argv[3] if len(sys.argv) > 3 else 'abc'
    out.mkdir(parents=True, exist_ok=True)
    src = out / 'src'
    subprocess.run([sys.executable, str(POLISH_IMAGES), 'dump', str(glb), str(src),
                    *[n for t in tiers for n in NAMES[t]]], check=True, stdout=subprocess.DEVNULL)
    f = F.texel_fields(2048)
    cov, pos = f['cov'], f['pos']
    comp_tri, comp_info = F.components()
    tc = np.full(cov.shape, -1, np.int32)
    tc[cov] = comp_tri[f['tri'][cov]]
    report = {'glb': str(glb), 'components': comp_info}

    # ---- wrist geometry per side: forearm axis, rim of the sleeve (open boundary of the sleeve component)
    wrist = {}
    for side in 'LR':
        ax = F.forearm_axis(side)
        sleeve_c, hand_c = comp_info[f'sleeve_{side}'], comp_info[f'hand_{side}']
        rim_phi, rim_t = F.rim(side, sleeve_c, ax)
        sel = cov & ((tc == sleeve_c) | (tc == hand_c))
        ys, xs = np.nonzero(sel)
        t, phi = F.axial(pos[ys, xs], ax)
        rt = np.interp(phi, rim_phi, rim_t, period=360)
        wrist[side] = dict(ys=ys, xs=xs, d=rt - t, sleeve=tc[ys, xs] == sleeve_c, hand=tc[ys, xs] == hand_c,
                           t=t, ax=ax, ring=float(np.median(rim_t)), tips=float(rim_t.max()))
        report[f'rim_{side}'] = {'vertices': int(len(rim_t)), 't_min': round(float(rim_t.min()), 4),
                                 't_max': round(float(rim_t.max()), 4)}

    # ---- torso angle / height (sash)
    torso = cov & (tc == comp_info['torso']) & (F.group(f, 'UpperArm', 'Forearm', 'Clavicle') < 0.3) \
        & (pos[..., 1] > 0.9) & (pos[..., 1] < 1.4)
    th, ty = F.torso_theta(pos, torso)

    for tier in tiers:
        bname, mname = NAMES[tier]
        img = np.asarray(Image.open(src / f'{bname}.png').convert('RGB'), np.float32)
        mask1k = np.asarray(Image.open(src / f'{mname}.png').convert('RGBA'), np.float32) / 255
        # 2K working mask (nearest up, edited texels only are written back)
        mask = np.repeat(np.repeat(mask1k, 2, 0), 2, 1)
        new = img.copy()
        newm = mask.copy()
        alpha = np.zeros(cov.shape, np.float32)      # texels whose mask was edited (for the 1K composite)
        rep = {}

        # cuff cloth: base colour and weave from a plain patch of the cuff region's own cloth (skirt)
        ch = CUFF_CH[tier]
        skirt = cov & (F.group(f, 'Skirt') > 0.5) & (mask[..., ch] > 0.95)
        blur = np.stack([ndimage.gaussian_filter(img[..., c], 1.2) for c in range(3)], -1)
        weave = 0.8 * (img - blur)
        # A's quilting stitches are fine dark lines: clip the weave to its 3-97 % range (cloth grain only)
        weave = np.clip(weave, *np.percentile(weave[skirt], [3, 97], axis=0))
        lum4 = ndimage.gaussian_filter(img.mean(-1), 4)
        var = ndimage.uniform_filter(lum4 ** 2, 64) - ndimage.uniform_filter(lum4, 64) ** 2
        full = ndimage.uniform_filter(skirt.astype(np.float32), 64) > 0.999
        score = np.where(full, var, np.inf)
        cy, cx = np.unravel_index(np.argmin(score), score.shape)
        patch_w = weave[cy - 32:cy + 32, cx - 32:cx + 32]
        base = np.median(img[cy - 32:cy + 32, cx - 32:cx + 32].reshape(-1, 3), axis=0)
        rep['cuff_patch'] = {'at': [int(cx), int(cy)], 'base': base.round(1).tolist(), 'region_channel': ch}

        def cloth(ys, xs):
            my, mx = ys % 128, xs % 128
            return base + patch_w[np.where(my < 64, my, 127 - my), np.where(mx < 64, mx, 127 - mx)]

        def region_only(c):
            v = np.zeros(4, np.float32)
            v[c] = 1.0
            return v

        for side in 'LR':
            W = wrist[side]
            ys, xs, d = W['ys'], W['xs'], W['d']
            col = img[ys, xs]
            # sleeve: cuff band at d < CUFF (soft edge), then skin-coloured sleeve texels further up -> sleeve cloth
            s = W['sleeve']
            # the band's upper edge is a straight ring (CUFF above the rim's median t), not the ragged rim moved up
            cw = CUFF[tier]
            dr = W['ring'] - W['t']
            a_cuff = np.where(s, 1 - smoothstep((dr - cw) / CUFF_SOFT + 0.5), 0)
            clean_sleeve = s & (dr > cw + 0.01) & ~skin_like(col)
            bad_sleeve = s & (dr >= cw) & (dr < 0.08) & skin_like(col)
            if bad_sleeve.any():
                tree = cKDTree(F.lift(pos[ys[clean_sleeve], xs[clean_sleeve]], W['ax']))
                _, j = tree.query(F.lift(pos[ys[bad_sleeve], xs[bad_sleeve]], W['ax']))
                new[ys[bad_sleeve], xs[bad_sleeve]] = img[ys[clean_sleeve][j], xs[clean_sleeve][j]]
                newm[ys[bad_sleeve], xs[bad_sleeve]] = mask[ys[clean_sleeve][j], xs[clean_sleeve][j]]
                alpha[ys[bad_sleeve], xs[bad_sleeve]] = 1
            k = a_cuff > 0
            c = cloth(ys[k], xs[k])
            a = a_cuff[k][:, None]
            new[ys[k], xs[k]] = c * a + new[ys[k], xs[k]] * (1 - a)
            newm[ys[k], xs[k]] = region_only(ch) * a + newm[ys[k], xs[k]] * (1 - a)
            alpha[ys[k], xs[k]] = np.maximum(alpha[ys[k], xs[k]], a[:, 0])
            # hand: lining under the rim, skin past it; no region weight on skin
            h = W['hand']
            # the cuff cloth on the wrist ends in a straight ring at the rim's furthest tooth tip: where the wrist
            # shows between the sleeve's ragged teeth it is cuff too, so the cuff ends in one clean edge
            de = W['tips'] + 0.001 - W['t']
            a_lin = np.where(h, smoothstep((de - RIM_SOFT / 2) / RIM_SOFT + 0.5), 0)   # 1 inside the cuff
            hy, hx, hd, ha = ys[h], xs[h], de[h], a_lin[h]
            skin_zone = ha < 1
            hc = img[hy, hx]
            # Meshy painted cuff cloth (dark red, pink and white highlights) up to 5 cm past the rim on the hand: a
            # hue/value test passes the pale pinks. So skin is judged by chroma: the hand's own skin (a*, b*)
            # statistics from the texels well past the rim, and a texel more than 3 sigma off them is refilled
            # (hair and creases keep, they share the skin's chroma); the first 8 mm past the rim are refilled
            # outright, easing back to the paint by 12 mm.
            ref = skin_zone & (hd < -0.06) & skin_like(hc)
            ab = lab_ab(hc)
            mu = np.median(ab[ref], axis=0)
            cv = np.cov((ab[ref] - mu).T) + np.eye(2) * 1e-3
            md = np.sqrt(np.einsum('ni,ij,nj->n', ab - mu, np.linalg.inv(cv), ab - mu))
            off = (md > 3.0) | (hc.max(-1) < 40)
            near = smoothstep((hd + 0.012) / 0.004) * skin_zone
            bad = skin_zone & (off | (near > 0))
            ok_skin = skin_zone & ~off & (hd < -0.012)
            fixed = hc.copy()
            if bad.any():
                fill = skin_fill(img, hy[ok_skin], hx[ok_skin], hy[bad], hx[bad])
                bw = np.where(off[bad], 1.0, near[bad])[:, None]
                fixed[bad] = fill * bw + hc[bad] * (1 - bw)
            lin = cloth(hy, hx) * LINING
            aa = ha[:, None]
            new[hy, hx] = lin * aa + fixed * (1 - aa)
            newm[hy, hx] = region_only(ch) * aa
            alpha[hy, hx] = 1
            rep[f'{side}'] = {'cuff_texels': int(k.sum()), 'sleeve_skin_refilled': int(bad_sleeve.sum()),
                              'hand_lining_texels': int((ha > 0.5).sum()), 'hand_skin_refilled': int(bad.sum()),
                              'hand_texels_unmasked': int((mask[hy, hx].max(-1) > 0.12)[skin_zone].sum())}

        if tier in 'ab':
            rep['sash'] = sash(img, mask, new, newm, alpha, torso, th, ty, tier)

        # write: colour re-padded from the centre-covered islands; mask composited at 1K by the padded edit weight
        new = texlib.pad(new, cov)
        Image.fromarray(np.clip(new + 0.5, 0, 255).astype(np.uint8)).save(out / f'{bname}.png')
        a_pad = texlib.pad(alpha, cov)
        m_pad = texlib.pad(newm, cov)
        a1 = a_pad.reshape(1024, 2, 1024, 2).mean((1, 3))[..., None]
        m1 = (m_pad * a_pad[..., None]).reshape(1024, 2, 1024, 2, 4).sum((1, 3)) / np.maximum(
            a_pad.reshape(1024, 2, 1024, 2).sum((1, 3)), 1e-6)[..., None]
        mask_out = mask1k * (1 - a1) + m1 * a1
        Image.fromarray(np.clip(mask_out * 255 + 0.5, 0, 255).astype(np.uint8), 'RGBA').save(out / f'{mname}.png')
        rep['changed_texels_2k'] = int((np.abs(new - img).max(-1) > 2).sum())
        report[tier] = rep
        print(tier, json.dumps(rep))
    json.dump(report, open(out / 'f5_report.json', 'w'), indent=1)
    print('WROTE', out)


def sash(img, mask, new, newm, alpha, torso, th, ty, tier):
    """Row 6: the sash band round the flanks from the clean back sash (see the module docstring)."""
    ys, xs = np.nonzero(torso)
    T, Y = th[ys, xs], ty[ys, xs]
    red = mask[ys, xs, SASH_CH] > 0.5
    # band limits per 5 deg bin on the clean parts
    bins = np.arange(-180, 180, 5)
    lo = np.full(len(bins), np.nan)
    hi = np.full(len(bins), np.nan)
    for i, b in enumerate(bins):
        m = (T >= b) & (T < b + 5) & red & (Y > 1.0) & (Y < 1.22)
        if m.sum() > 200 and (20 <= abs(b + 2.5) <= 45 or abs(b + 2.5) >= 130):
            lo[i], hi[i] = np.percentile(Y[m], 2), np.percentile(Y[m], 98)
    c = bins + 2.5
    ok = ~np.isnan(lo)
    LO = np.interp(T, c[ok], lo[ok], period=360)
    HI = np.interp(T, c[ok], hi[ok], period=360)
    aT = np.abs(T)
    # flank weight: 1 in |theta| 52..124, easing to 0 at 48 and 128
    w_th = smoothstep((aT - 48) / 4) * smoothstep((128 - aT) / 4)
    w_y = smoothstep((Y - LO) / 0.003 + 0.5) * smoothstep((HI - Y) / 0.003 + 0.5)
    w = w_th * w_y
    # source: the back sash (|theta| 132..178), same band fraction, theta mirrored (ping-pong) into that range
    back = red & (aT >= 132) & (aT <= 178) & (Y > LO - 0.002) & (Y < HI + 0.002)
    vb = (Y[back] - LO[back]) / np.maximum(HI[back] - LO[back], 1e-3)
    R = 0.15                                                   # metres per radian (arc length for the tree)
    tree = cKDTree(np.stack([np.radians(T[back]) * R, vb * 0.07], 1))
    k = w > 0
    v = (Y[k] - LO[k]) / np.maximum(HI[k] - LO[k], 1e-3)
    dd = aT[k] - 52
    span = 46.0
    pp = np.mod(dd, 2 * span)
    ts = np.sign(T[k]) * (132 + np.where(pp < span, pp, 2 * span - pp))
    _, j = tree.query(np.stack([np.radians(ts) * R, v * 0.07], 1))
    sy, sx = ys[back][j], xs[back][j]
    ty_, tx_ = ys[k], xs[k]
    a = w[k][:, None]
    new[ty_, tx_] = img[sy, sx] * a + new[ty_, tx_] * (1 - a)
    newm[ty_, tx_] = mask[sy, sx] * a + newm[ty_, tx_] * (1 - a)
    alpha[ty_, tx_] = np.maximum(alpha[ty_, tx_], w[k])
    rep = {'band_front_lo_hi': [round(float(np.nanmean(lo[(np.abs(c) >= 20) & (np.abs(c) <= 45)])), 3),
                                round(float(np.nanmean(hi[(np.abs(c) >= 20) & (np.abs(c) <= 45)])), 3)],
           'band_back_lo_hi': [round(float(np.nanmean(lo[np.abs(c) >= 130])), 3),
                               round(float(np.nanmean(hi[np.abs(c) >= 130])), 3)],
           'sash_texels': int((w > 0.5).sum())}
    if tier == 'a':
        # smeared quilting above the band on both flanks: mirrored from below the band (vertical stitch lines)
        wq = smoothstep((aT - 55) / 4) * smoothstep((118 - aT) / 4) * smoothstep((Y - HI) / 0.003 + 0.5) \
            * smoothstep((HI + 0.06 - Y) / 0.01)
        q = wq > 0
        below = (Y < LO - 0.004) & (Y > LO - 0.12) & (aT > 45) & (aT < 128) & (mask[ys, xs, SASH_CH] < 0.2)
        tq = cKDTree(np.stack([np.radians(T[below]) * R, Y[below]], 1))
        ysrc = LO[q] - 0.004 - (Y[q] - HI[q])
        _, j = tq.query(np.stack([np.radians(T[q]) * R, ysrc], 1))
        sy, sx = ys[below][j], xs[below][j]
        ty_, tx_ = ys[q], xs[q]
        a = wq[q][:, None]
        new[ty_, tx_] = img[sy, sx] * a + new[ty_, tx_] * (1 - a)
        newm[ty_, tx_] = mask[sy, sx] * a + newm[ty_, tx_] * (1 - a)
        alpha[ty_, tx_] = np.maximum(alpha[ty_, tx_], wq[q])
        rep['quilting_texels'] = int((wq > 0.5).sum())
    if tier == 'b':
        # B: torn sash ends (red and magenta slivers) hang 1-2 cm under the band on the flanks: the tunic there is
        # copied from 3 cm lower at the same angle (the piping runs vertically)
        wb = smoothstep((aT - 50) / 4) * smoothstep((128 - aT) / 4) * smoothstep((LO - Y) / 0.003 + 0.5) \
            * smoothstep((Y - (LO - 0.025)) / 0.008)
        q = wb > 0
        tunic = (Y < LO - 0.03) & (Y > LO - 0.15) & (aT > 45) & (aT < 132) & (mask[ys, xs, SASH_CH] < 0.05)
        tq = cKDTree(np.stack([np.radians(T[tunic]) * R, Y[tunic]], 1))
        _, j = tq.query(np.stack([np.radians(T[q]) * R, Y[q] - 0.03], 1))
        sy, sx = ys[tunic][j], xs[tunic][j]
        ty_, tx_ = ys[q], xs[q]
        a = wb[q][:, None]
        new[ty_, tx_] = img[sy, sx] * a + new[ty_, tx_] * (1 - a)
        newm[ty_, tx_] = mask[sy, sx] * a + newm[ty_, tx_] * (1 - a)
        alpha[ty_, tx_] = np.maximum(alpha[ty_, tx_], wb[q])
        rep['below_band_texels'] = int((wb > 0.5).sum())
    return rep


if __name__ == '__main__':
    main()
