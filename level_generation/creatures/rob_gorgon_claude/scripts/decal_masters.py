"""Tier A/B paint fixes on the 4K Meshy paint before the single downsample (the C stripe fix's route): Meshy left out
the chest griffin of both tiers' front masters and, on A, smeared the sash's red over the quilting above and below it.
The masters are projected orthographically onto the body in the Standing pose (master_projection.py; each texel
takes the master it faces: front, back, left or right, weight by how squarely it faces; the griffin front only;
the side views only clear red smears, and only where they show the tunic's own cloth, above 0.8 m).

- emblem: the master's griffin pixels (A: blue on the quilting; B: white on the blue) inside the chest box are painted
  onto the chest texels, feathered 1.5 px at the master's scale, with half the paint's fine high-pass on top (the
  quilting or cloth weave shows through the embroidery).
- sash and skirt (both tiers): the master's sash painted where the paint has none (A's front sash came out broken);
  torso texels whose paint is sash red (hue <= 15 or >= 340, saturation > 0.45) where the master shows no
  red take the master's colour (2 texels of fringe included); on the quilted skirt under the sash, texels far darker than
  the master (Meshy's dark smudge on the back hem) take the master's colour with the paint's fine high-pass.

Usage: decal_masters.py <tier a|b> <meshy job dir> <out dir>   (writes <out dir>/texture_urls_0_*.png: base colour
edited, the other maps copied)"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).resolve().parent))
import master_projection as MP  # noqa: E402

HERE = Path(__file__).resolve().parents[1]
TIER, JOB, OUT = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
MASTERS = HERE / 'requests' / f'masters_{TIER}'
# chest box in front-master pixels (the griffin), torso limits in metres (Standing pose)
EMBLEM_BOX = (380, 300, 650, 600)          # x0, y0, x1, y1
TORSO_X, TORSO_Y = 0.22, (0.68, 1.42)
SKIRT_TOP = 1.0                            # m: the skirt under the sash


def hsv(rgb):
    return np.asarray(Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8)).convert('HSV'), np.float32) / 255.0


def emblem_mask(m):
    rgb, a = m[..., :3], m[..., 3]
    h = hsv(rgb)
    H, S, V = h[..., 0] * 360, h[..., 1], h[..., 2]
    if TIER == 'a':
        sel = (H >= 200) & (H <= 265) & (S > 0.45)
    else:
        sel = (S < 0.3) & (V > 0.6)
    box = np.zeros(a.shape, bool)
    x0, y0, x1, y1 = EMBLEM_BOX
    box[y0:y1, x0:x1] = True
    sel &= box & (a > 200)
    sel = ndimage.binary_opening(sel, iterations=1)
    return np.clip(ndimage.gaussian_filter(sel.astype(np.float32), 1.5) * 1.6, 0, 1)


def bilinear(img, x, y):
    H, W = img.shape[:2]
    x = np.clip(x, 0, W - 2); y = np.clip(y, 0, H - 2)
    ix, iy = np.floor(x).astype(int), np.floor(y).astype(int)
    fx, fy = x - ix, y - iy
    if img.ndim == 3:
        fx, fy = fx[:, None], fy[:, None]
    return (img[iy, ix] * (1 - fx) * (1 - fy) + img[iy, ix + 1] * fx * (1 - fy)
            + img[iy + 1, ix] * (1 - fx) * fy + img[iy + 1, ix + 1] * fx * fy)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for f in JOB.glob('texture_urls_0_*.png'):
        if 'base_color' not in f.name:
            shutil.copy2(f, OUT / f.name)
    img = np.asarray(Image.open(JOB / 'texture_urls_0_base_color.png').convert('RGB')).astype(np.float32)
    S = img.shape[0]
    r = np.load(HERE / 'work' / f'raster{S}.npz')
    tri_id, bary = r['tri_id'], r['bary']
    cov = tri_id >= 0
    xyz = MP.body()
    face = MP.facing(xyz)
    n = np.cross(xyz[:, 1] - xyz[:, 0], xyz[:, 2] - xyz[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    cen = xyz.mean(1)
    if np.mean(np.sum(n * (cen - cen.mean(0)), 1)) < 0:
        n = -n
    ys, xs = np.nonzero(cov)
    t = tri_id[ys, xs]
    P = (xyz[t] * bary[ys, xs][:, :, None]).sum(1)
    fz = n[t, 2] * face                                            # +1 facing the front master
    blur = np.stack([ndimage.gaussian_filter(img[..., c], 1.5) for c in range(3)], -1)
    hp = img - blur
    out = img.copy()
    report = {}
    torso = (np.abs(P[:, 0]) < TORSO_X) & (P[:, 1] > TORSO_Y[0]) & (P[:, 1] < TORSO_Y[1])
    torso_side = (np.abs(P[:, 0]) < TORSO_X + 0.06) & (P[:, 1] > TORSO_Y[0]) & (P[:, 1] < TORSO_Y[1])
    # arms never take a torso master pixel (the hanging arms cross the sash in the side views)
    d0 = np.load(HERE / 'work' / 'lod0_before.npz')
    jn = [str(x) for x in d0['joint_names']]
    wsum = np.zeros((len(d0['tri']), len(jn)))
    for c in range(3):
        v = d0['tri'][:, c]
        for k in range(4):
            np.add.at(wsum, (np.arange(len(v)), d0['joints'][v, k]), d0['weights'][v, k])
    arm_tri = np.array([any(w in jn[j] for w in ('Clavicle', 'UpperArm', 'Forearm', 'Hand', 'Finger'))
                        for j in wsum.argmax(1)])
    not_arm = ~arm_tri[t]
    torso &= not_arm
    torso_side &= not_arm
    MP.FACE[0] = face
    fx_ = n[t, 0] * face                                           # +1 facing the character's left
    for view, name, fdot in (('front', '01_front.png', fz), ('back', '02_back.png', -fz),
                             ('left', '03_left.png', fx_), ('right', '04_right.png', -fx_)):
        m = np.asarray(Image.open(MASTERS / name).convert('RGBA')).astype(np.float32)
        fp = MP.fit(m[..., 3], xyz, view)
        w_face = np.clip((fdot - 0.45) / 0.25, 0, 1) if view in ('left', 'right') else np.clip((fdot - 0.25) / 0.25, 0, 1)
        use = (torso_side if view in ('left', 'right') else torso) & (w_face > 0)
        px, py = MP.project(P[use], view, fp, face)
        mcol = bilinear(m[..., :3], px, py)
        ma = bilinear(m[..., 3], px, py)
        uy, ux = ys[use], xs[use]
        wf = w_face[use] * (ma > 200)
        if view == 'front':
            em = bilinear(emblem_mask(m), px, py) * wf
            k = em > 0.02
            out[uy[k], ux[k]] = (out[uy[k], ux[k]] * (1 - em[k, None])
                                 + (mcol[k] + 0.5 * hp[uy[k], ux[k]]) * em[k, None])
            report[f'emblem_texels_{view}'] = int(k.sum())
        if True:
            hp_ = hsv(img[uy, ux][None])[0]
            red_paint = ((hp_[:, 0] * 360 <= 15) | (hp_[:, 0] * 360 >= 340)) & (hp_[:, 1] > 0.45)
            hm = hsv(mcol[None])[0]
            red_master = ((hm[:, 0] * 360 <= 18) | (hm[:, 0] * 360 >= 335)) & (hm[:, 1] > 0.35)
            side = view in ('left', 'right')
            if side:
                # the side masters show the hanging arm and fist over the torso: only the tunic's own cloth there
                cloth_m = (hm[:, 1] < 0.2) if TIER == 'a' else ((hm[:, 0] * 360 >= 200) & (hm[:, 0] * 360 <= 265)
                                                                 & (hm[:, 1] > 0.4))
                wf = wf * cloth_m * (P[use, 1] > 0.8)
            bad = np.zeros(cov.shape, bool)
            bad[uy[red_paint & ~red_master & (wf > 0)], ux[red_paint & ~red_master & (wf > 0)]] = True
            bad = ndimage.binary_dilation(bad, iterations=2)
            okm = np.zeros(cov.shape, bool); okm[uy[~red_master & (wf > 0)], ux[~red_master & (wf > 0)]] = True
            bad &= okm
            sel = bad[uy, ux]
            w = wf[sel][:, None]
            out[uy[sel], ux[sel]] = out[uy[sel], ux[sel]] * (1 - w) + mcol[sel] * w
            report[f'smear_texels_{view}'] = int(sel.sum())
            # the sash where the master has it and the paint does not (Meshy drew A's front sash broken)
            fill = red_master & ~red_paint & (wf > 0) & (not side)
            fm = np.zeros(cov.shape, np.float32); fm[uy[fill], ux[fill]] = 1
            fm = np.clip(ndimage.gaussian_filter(fm, 1.0) * 1.5, 0, 1)
            wfl = (fm[uy, ux] * wf * red_master)[:, None]
            out[uy, ux] = out[uy, ux] * (1 - wfl) + (mcol + 0.5 * hp[uy, ux]) * wfl
            report[f'sash_fill_texels_{view}'] = int(fill.sum())
            # the dark smudge on the quilted skirt (Meshy's shadow): below the sash, paint much darker than the master
            lum_p = out[uy, ux].mean(1); lum_m = mcol.mean(1)
            dk = (P[use, 1] < SKIRT_TOP) & (lum_p < 0.6 * lum_m) & (wf > 0) & ~red_master & (not side)
            dkm = np.zeros(cov.shape, np.float32); dkm[uy[dk], ux[dk]] = 1
            dkm = np.clip(ndimage.gaussian_filter(dkm, 3) * 2, 0, 1)
            wd = (dkm[uy, ux] * wf)[:, None]
            out[uy, ux] = out[uy, ux] * (1 - wd) + (mcol + hp[uy, ux]) * wd
            report[f'skirt_smudge_texels_{view}'] = int(dk.sum())
    Image.fromarray(np.clip(np.round(out), 0, 255).astype(np.uint8)).save(OUT / 'texture_urls_0_base_color.png')
    print('DECAL', TIER, report)


main()
