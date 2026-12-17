"""Lane L1, 2026-12-11 (item 22, Corrupted Elf tier A head masters, review fix 1; reviews r1-r3 in
heads/masters/a/reviews/). Deterministic edits from the masters before the fix (head/raw/before_fix1/), keeping the
hair, braids and crown:

  01_front  face put back on the base face (thin-plate landmark warp, pairs measured on the base); ears pushed out
            to the base's rims (horizontal stretch of the side band, rows 380-620); his right ear given its upper part
            in front of the hair (mirrored from his left ear); the hair fill above his left ear tip repainted as the
            braid end (mirrored from his right side); the collar smear under his right lock tip repainted as the
            lock; brows lightened.
  02_back   outline = front outline mirrored (as before); ears lowered to the side views' height and pushed out to
            the new outline; the smoothed fill bands down both sides repainted with hair from further in.
  03_left / 04_right  face profile, nose and jaw underside put on the base (alpha from the base there, paint warped
            onto it); his left lock (03) brought over the collar (mirrored from 04, where it lies over it); brows.
  00        the stray alpha specks removed; brows.

    l1_elf_a_fix1.py <view> [...]      (views: 01_front 02_back 03_left 04_right 00_three_quarter)

Writes head/raw/fix1_work/<view>_fix1.png; --install copies the results over head/<view>.png.
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

sys.path.insert(0, str(Path(__file__).parent))
from l1_tps_warp import parse_pairs, poly_mask, pts, warp  # noqa: E402

A = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads/"
         "masters/a")
BEFORE = A / "head/raw/before_fix1"
BASE = A / "base"
WORK = A / "head/raw/fix1_work"
W = 1254


def load(p):
    return np.asarray(Image.open(p).convert("RGBA")).astype(np.float32)


def save(p, im):
    out = np.round(np.clip(im, 0, 255)).astype(np.uint8)
    out[out[..., 3] == 0] = 0
    Image.fromarray(out).save(p)
    print(f"   wrote {p}")


def mirror(im):
    return im[:, ::-1].copy()


def edges(alpha, y, side):
    xs = np.nonzero(alpha[y] >= 128)[0]
    if not len(xs):
        return None
    return float(xs.min()) if side == "left" else float(xs.max())


def hstretch(im, target_alpha, y0, y1, side, span=70, fade=25, label=""):
    """Push the master's side outline out to target_alpha's, rows y0-y1 (faded over `fade` rows at both ends): a
    horizontal remap of the band between the edge and an anchor `span` px inside the master edge. Alpha moves too."""
    H = im.shape[0]
    d = np.zeros(H)
    em = np.zeros(H)
    for y in range(y0 - fade, y1 + fade):
        e_m = edges(im[..., 3], y, side)
        e_b = edges(target_alpha, y, side)
        if e_m is None or e_b is None:
            continue
        em[y] = e_m
        delta = (e_m - e_b) if side == "left" else (e_b - e_m)
        w = min(1.0, (y - (y0 - fade)) / fade, ((y1 + fade) - y) / fade)
        d[y] = max(0.0, delta) * max(0.0, w)
    d = ndimage.gaussian_filter1d(d, 3)
    dx = np.zeros(im.shape[:2], np.float32)
    xx = np.arange(W, dtype=np.float32)
    for y in range(y0 - fade, y1 + fade):
        if d[y] <= 0.05:
            continue
        if side == "left":
            anchor = em[y] + span
            eb = em[y] - d[y]
            src = np.where(xx < eb, xx + d[y], anchor - (anchor - xx) * (anchor - em[y]) / (anchor - eb))
            src = np.where(xx > anchor, xx, src)
        else:
            anchor = em[y] - span
            eb = em[y] + d[y]
            src = np.where(xx > eb, xx - d[y], anchor + (xx - anchor) * (em[y] - anchor) / (eb - anchor))
            src = np.where(xx < anchor, xx, src)
        dx[y] = src - xx
    pm = im.copy()
    pm[..., :3] *= pm[..., 3:4] / 255.0
    yy, xg = np.mgrid[0:H, 0:W].astype(np.float32)
    out = np.stack([ndimage.map_coordinates(pm[..., c], [yy, xg + dx], order=1, mode="nearest") for c in range(4)],
                   -1)
    a = out[..., 3:4]
    rgb = np.where(a > 0.5, out[..., :3] * 255.0 / np.maximum(a, 1e-3), im[..., :3])
    print(f"   stretch {label} {side} rows {y0}-{y1}: max {d.max():.1f} px")
    return np.concatenate([rgb, a], -1)


def blend(dst, src, mask, feather=2.0, rgb_only=True):
    m = ndimage.gaussian_filter(mask.astype(np.float32), feather) if feather else mask.astype(np.float32)
    m = np.clip(m, 0, 1)[..., None]
    out = dst.copy()
    if rgb_only:
        out[..., :3] = dst[..., :3] * (1 - m) + src[..., :3] * m
    else:
        out = dst * (1 - m) + src * m
    return out


def shifted(im, dx, dy):
    """im shifted so that out[y, x] = im[y + dy, x + dx]."""
    return ndimage.shift(im, (-dy, -dx, 0), order=1, mode="nearest")


def patch_copy(im, poly, dx, dy, feather=2.5, label=""):
    mask = poly_mask(im.shape, poly) & (im[..., 3] > 0)
    src = shifted(im, dx, dy)
    mask &= src[..., 3] > 200
    print(f"   patch {label}: {int(mask.sum())} px from offset ({dx}, {dy})")
    return blend(im, src, mask, feather)


def nearest_fill(im, painted):
    """RGB of opaque pixels that are not `painted` from the nearest painted pixel."""
    need = (im[..., 3] > 0) & ~painted
    if not need.any():
        return im
    _, (iy, ix) = ndimage.distance_transform_edt(~painted, return_indices=True)
    out = im.copy()
    out[need, :3] = im[iy[need], ix[need], :3]
    print(f"   nearest fill {int(need.sum())} px")
    return out


def lighten_brows(im, box, strength=0.9, label=""):
    """Brows toward Maestro's faint blond: within box, the pixels darker than the skin around them are pulled toward
    a warm blond a little darker than the skin (the brow's own hair strokes kept as a faint high-pass detail)."""
    x0, y0, x1, y1 = box
    sub = im[y0:y1, x0:x1, :3]
    lum = sub @ np.array([0.299, 0.587, 0.114], np.float32)
    opaque = im[y0:y1, x0:x1, 3] > 200
    skin_l = np.percentile(lum[opaque], 80)
    skin = np.median(sub[opaque & (lum > skin_l - 12)], axis=0)
    dark = np.clip((skin_l - 12 - lum) / 45.0, 0, 1) * opaque * (lum < 140)
    dark = np.clip(ndimage.gaussian_filter(dark, 0.8) * 1.15, 0, 1)
    # fade out over the last 9 rows of the box (the box's bottom sits on the upper lashes), and over 6 px at the
    # other edges (no hard box edge where a lock or the outline crosses it)
    dark *= np.clip((y1 - np.arange(y0, y1)) / 9.0, 0, 1)[:, None]
    dark *= np.clip((np.arange(y0, y1) - y0) / 6.0, 0, 1)[:, None]
    xs = np.arange(x0, x1)
    dark *= np.clip(np.minimum(xs - x0, x1 - xs) / 6.0, 0, 1)[None, :]
    blond = 0.5 * skin + 0.5 * np.array([176, 136, 88], np.float32)
    # the brow's own strokes kept: each pixel's brightness relative to the brow's mean carried onto the blond
    core = dark > 0.5
    brow_l = float(lum[core].mean()) if core.any() else 90.0
    rel = np.clip(lum / brow_l, 0.78, 1.1) ** 0.6
    fine = lum - ndimage.gaussian_filter(lum, 1.5)
    target = blond[None, None, :] * rel[..., None] + 0.35 * fine[..., None]
    w = (strength * dark)[..., None]
    out = im.copy()
    out[y0:y1, x0:x1, :3] = sub * (1 - w) + target * w
    print(f"   brows {label}: {int((dark > 0.3).sum())} px lightened (skin L {skin_l:.0f})")
    return out


def remove_islands(im):
    lab, n = ndimage.label(im[..., 3] > 0)
    if n <= 1:
        return im
    sizes = ndimage.sum(np.ones(im.shape[:2]), lab, range(1, n + 1))
    keep = int(np.argmax(sizes)) + 1
    out = im.copy()
    out[(lab != keep) & (lab > 0)] = 0
    print(f"   removed {n - 1} alpha islands ({int(sizes.sum() - sizes.max())} px)")
    return out


# ---------------------------------------------------------------------------------------------------------- views
FRONT_PAIRS = ("551,524>565,526;756,525>782,527;628,665>642,677;689,664>706,677;566,750>575,768;746,750>775,768;"
               "656,749>675,770;658,889>674,905;600,878>592,897;725,878>758,897;548,470>563,474;760,470>786,474")
FRONT_ANCHORS = ("550,450;550,550;550,650;550,750;550,850;550,950;830,450;830,550;830,650;830,750;830,850;830,950;"
                 "600,425;674,415;750,425;580,945;674,1000;770,945")
FRONT_REGION = "553,440;827,440;827,950;700,995;650,995;553,950"


def fix_front():
    im = load(BEFORE / "01_front.png")
    base = load(BASE / "01_front.png")
    im = warp(im, parse_pairs(FRONT_PAIRS), pts(FRONT_ANCHORS), pts(FRONT_REGION), 20, "keep", report=True)
    im = hstretch(im, base[..., 3], 385, 615, "left", label="ear")
    im = hstretch(im, base[..., 3], 385, 615, "right", label="ear")
    save(WORK / "01_front_stage1.png", im)
    # the hair fill above his left ear tip (image right, x 936-975, y 335-364): the braid end, mirrored from his
    # right side (the braids cross the outline there on both sides)
    mir = np.roll(im[:, ::-1], int(round(2 * 673.5 - (W - 1))), axis=1)   # mirrored about the face axis x 673.5
    poly = pts("934,333;978,333;978,358;964,364;952,358;944,368;934,370")
    mask = poly_mask(im.shape, poly) & (im[..., 3] > 0) & (mir[..., 3] > 128)
    im = blend(im, mir, mask, 1.5)
    print(f"   braid end mirrored over {int(mask.sum())} px above his left ear tip")
    # the collar smear under his right lock tip (x 365-430, y 1035-1090): the lock carried down
    im = patch_copy(im, pts("376,1036;432,1036;430,1066;412,1092;392,1092;372,1066"), 0, -46, 2.0, "lock tip")
    im = lighten_brows(im, (466, 436, 856, 517), label="front")
    return im


def fix_back(front):
    im = load(BEFORE / "02_back.png")
    target = mirror(front)[..., 3]
    # ears: the ear layer (skin) is lifted off, the hair behind it filled from further in, and the ear put back
    # lower and longer: tip 342 -> 392, bottom 510 -> 602 (the side views' and the front's ear height)
    rgb = im[..., :3]
    skin = (rgb[..., 0] - rgb[..., 1] > 44) & (im[..., 3] > 128)
    out = im.copy()
    for side, (x0, x1), dx in (("left", (262, 352), 42), ("right", (808, 898), -42)):
        box = np.zeros(skin.shape, bool)
        box[330:530, x0:x1] = True
        ear = ndimage.binary_fill_holes(ndimage.binary_closing(skin & box, iterations=3))
        lab, n = ndimage.label(ear)
        if n > 1:
            sizes = ndimage.sum(np.ones(ear.shape), lab, range(1, n + 1))
            ear = lab == (int(np.argmax(sizes)) + 1)
        ys, xs = np.nonzero(ear)
        print(f"   back ear {side}: {len(ys)} px, x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}")
        layer = np.zeros_like(im)
        layer[ear] = im[ear]
        # remove: hair from further in, over the ear's own pixels (inside the old outline)
        hole = ndimage.binary_dilation(ear, iterations=2)
        out = blend(out, shifted(out, dx, 0), hole, 1.5, rgb_only=True)
        out[hole & (im[..., 3] > 0), 3] = im[hole & (im[..., 3] > 0), 3]
        # the ear itself, scaled about its tip, put back lower
        top, bot = ys.min(), ys.max()
        sy = (602 - 392) / float(bot - top)
        H = im.shape[0]
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        src_y = top + (yy - 392) / sy
        pm = layer.copy()
        pm[..., :3] *= pm[..., 3:4] / 255.0
        moved = np.stack([ndimage.map_coordinates(pm[..., c], [src_y, xx], order=1, mode="constant")
                          for c in range(4)], -1)
        ma = moved[..., 3:4]
        moved_rgb = np.where(ma > 0.5, moved[..., :3] * 255.0 / np.maximum(ma, 1e-3), 0)
        w = np.clip(ma / 255.0, 0, 1)
        out[..., :3] = out[..., :3] * (1 - w) + moved_rgb * w
        out[..., 3:4] = np.maximum(out[..., 3:4], ma)
    save(WORK / "02_back_stage1.png", out)
    # outline = the front's, mirrored (the ears pushed out to the base rims there)
    out = hstretch(out, target, 385, 615, "left", label="ear")
    out = hstretch(out, target, 385, 615, "right", label="ear")
    painted = out[..., 3] >= 128
    out[..., 3] = target
    out = nearest_fill(out, painted & (target > 0))
    # the smoothed fill bands down both sides of the hair: hair from further in
    out = patch_copy(out, pts("240,575;298,575;296,700;292,800;240,800"), 40, 0, 2.5, "left band")
    out = patch_copy(out, pts("858,575;920,575;920,800;868,800;864,700"), -40, 0, 2.5, "right band")
    return out


def fix_side(view):
    """03_left / 04_right: profile and jaw underside from the base, paint warped onto it."""
    im = load(BEFORE / f"{view}.png")
    base = load(BASE / f"{view}.png")
    flip = view == "03_left"

    def fx(x):
        return (W - 1 - x) if flip else x

    def P(text):
        return [(fx(x), y) for x, y in pts(text)]

    if view == "04_right":
        # measured with l1_face_landmarks.py on the masters before the fix: eye (1036,524) vs base (1033,533),
        # nostril (1082,674) vs (1075,693), mouth line 763 vs 768, jaw underside 906 vs 922; the nose's profile
        # (alpha rows) ~10 px above the base's
        pairs = [((1036, 524), (1033, 533)), ((1082, 674), (1075, 693)), ((1095, 690), (1098, 700)),
                 ((1126, 655), (1124, 665)), ((1040, 763), (1040, 768)), ((990, 906), (990, 922)),
                 ((930, 906), (930, 922)), ((1030, 897), (1032, 913))]
    else:
        # 03: eye (235,534) vs base (223,524), nostril (178,675) vs (171,677), jaw underside 906 vs 922
        pairs = [((235, 534), (223, 524)), ((178, 675), (171, 677)),
                 (((W - 1 - 990), 906), ((W - 1 - 990), 922)), (((W - 1 - 930), 906), ((W - 1 - 930), 922)),
                 (((W - 1 - 1030), 897), ((W - 1 - 1032), 913))]
    anchors = P("860,450;860,600;860,750;860,880;1000,440;1075,600;880,950;960,960;1060,960;1000,820;"
                "1070,800;1080,740")
    region = P("870,460;1065,460;1140,640;1140,800;1070,880;1040,935;880,935")
    im = warp(im, pairs, anchors, region, 20, "keep", report=True)
    # alpha from the base over the face profile and the jaw underside
    prof = poly_mask(im.shape, P("1000,560;1150,560;1150,830;1000,830")) | \
        poly_mask(im.shape, P("850,870;1060,870;1060,940;850,940"))
    painted = im[..., 3] >= 128
    old = im[..., 3].copy()
    im[prof, 3] = base[prof, 3]
    print(f"   profile alpha from the base: {int(((old >= 128) != (im[..., 3] >= 128))[prof].sum())} px changed")
    im = nearest_fill(im, painted & (im[..., 3] > 0))
    if view == "03_left":
        # his left lock over the collar, mirrored from 04 (where it lies over the collar)
        r = load(BEFORE / "04_right.png")[:, ::-1]
        rgb = r[..., :3]
        hair = (rgb[..., 0] - rgb[..., 1] < 46) & (rgb[..., 0] - rgb[..., 1] > 8) & \
            (rgb @ np.array([0.299, 0.587, 0.114]) > 105) & (r[..., 3] > 128)
        box = poly_mask(im.shape, pts("360,975;500,975;500,1110;360,1110"))
        mask = ndimage.binary_opening(hair & box & (im[..., 3] > 0), iterations=1)
        ramp = np.clip((np.arange(im.shape[0]) - 980) / 18.0, 0, 1)[:, None]
        m = np.clip(ndimage.gaussian_filter(mask.astype(np.float32), 1.2), 0, 1) * ramp
        im[..., :3] = im[..., :3] * (1 - m[..., None]) + r[..., :3] * m[..., None]
        print(f"   lock over the collar from 04 mirrored: {int(mask.sum())} px")
        im = lighten_brows(im, (188, 452, 352, 510), label="03")
    else:
        # the smeared braid end at the back of the head, mirrored from 03's
        r = load(BEFORE / "03_left.png")[:, ::-1]
        poly = pts("322,352;378,352;378,446;322,446")
        mask = poly_mask(im.shape, poly) & (im[..., 3] > 128) & (r[..., 3] > 128)
        im = blend(im, r, mask, 2.0)
        print(f"   braid end from 03 mirrored: {int(mask.sum())} px")
        # his right ear's tip sat at (636, 404), 26 px under the base's (653, 378) and 15 px under 03's: raised to
        # 03's height, just under the braid
        im = warp(im, [((636, 404), (644, 392))],
                  pts("560,450;560,600;760,450;760,600;650,690;600,340;690,340;640,330"),
                  pts("585,372;722,372;742,660;585,660"), 16, "keep", report=True)
        im = lighten_brows(im, (901, 448, 1066, 510), label="04")
    return im


def fix_three_quarter():
    im = load(BEFORE / "00_three_quarter.png")
    im = remove_islands(im)
    im = lighten_brows(im, (255, 465, 585, 530), label="00")
    return im


def main():
    WORK.mkdir(parents=True, exist_ok=True)
    views = [v for v in sys.argv[1:] if not v.startswith("--")]
    results = {}
    if "01_front" in views or "02_back" in views:
        print("01_front")
        results["01_front"] = fix_front()
    if "02_back" in views:
        print("02_back")
        results["02_back"] = fix_back(results["01_front"])
    for v in ("03_left", "04_right"):
        if v in views:
            print(v)
            results[v] = fix_side(v)
    if "03_left" in results and "04_right" in results:
        # the base's own 03/04 alphas differ by a few edge pixels: 03's outline set to 04's mirrored exactly
        a3, a4m = results["03_left"][..., 3], results["04_right"][:, ::-1, 3]
        diff = (a3 >= 128) != (a4m >= 128)
        painted = a3 >= 128
        results["03_left"][..., 3] = np.where(diff, a4m, a3)
        results["03_left"] = nearest_fill(results["03_left"], painted & (results["03_left"][..., 3] > 0))
        print(f"   03 outline = 04 mirrored: {int(diff.sum())} px")
    if "00_three_quarter" in views:
        print("00_three_quarter")
        results["00_three_quarter"] = fix_three_quarter()
    for v, im in results.items():
        if v in views:
            # hard outline, as the masters had before the fix (no faint or half pixels from the stretch or the
            # base's anti-aliased edge)
            im = im.copy()
            im[..., 3] = np.where(im[..., 3] >= 128, 255.0, 0.0)
            save(WORK / f"{v}_fix1.png", im)
            if "--install" in sys.argv:
                shutil.copy2(WORK / f"{v}_fix1.png", A / "head" / f"{v}.png")
                print(f"   installed head/{v}.png")


if __name__ == "__main__":
    main()
