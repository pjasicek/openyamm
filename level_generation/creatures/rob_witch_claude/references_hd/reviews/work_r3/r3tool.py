"""Reviewer 3 helper: alpha stats, native upscale, flattened views, outline overlays.

Usage:
  r3tool.py stats <png>...
  r3tool.py native <in.png> <out.png> <scale>
  r3tool.py flat <in.png> <out.png> [bg r,g,b]
  r3tool.py overlay <base.png> <new.png> <out.png>   (base outline red, new outline green, new-only pixels magenta)
  r3tool.py crop <in.png> <out.png> x0 y0 x1 y1 [scale]
"""
import sys
import numpy as np
from PIL import Image


def load(p):
    return Image.open(p).convert('RGBA')


def stats(paths):
    for p in paths:
        im = load(p)
        a = np.array(im)[:, :, 3]
        h, w = a.shape
        ys, xs = np.nonzero(a > 16)
        part = np.count_nonzero((a > 0) & (a < 255))
        opaque = np.count_nonzero(a == 255)
        zero = np.count_nonzero(a == 0)
        rgb = np.array(im)[:, :, :3].astype(int)
        # halo check: semi-transparent pixels that are bright
        semi = (a > 0) & (a < 200)
        bright = np.count_nonzero(semi & (rgb.mean(axis=2) > 200))
        # corner check
        corners = [a[0, 0], a[0, -1], a[-1, 0], a[-1, -1]]
        if len(xs):
            bb = (xs.min(), ys.min(), xs.max(), ys.max())
            marg = (bb[0], bb[1], w - 1 - bb[2], h - 1 - bb[3])
        else:
            bb = marg = None
        # stray islands far from main body: count opaque px in border band 10px
        band = np.zeros_like(a, bool)
        band[:10, :] = band[-10:, :] = True
        band[:, :10] = band[:, -10:] = True
        edge = np.count_nonzero(band & (a > 16))
        print(f"{p}: {w}x{h} mode={Image.open(p).mode} opaque={opaque} zero={zero} partial={part} "
              f"bright_semi={bright} corners={corners} bbox={bb} margins(l,t,r,b)={marg} edge_px={edge}")


def native(src, dst, scale):
    im = load(src)
    im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    bg = Image.new('RGBA', im.size, (70, 70, 80, 255))
    bg.alpha_composite(im)
    bg.convert('RGB').save(dst)


def flat(src, dst, bgc=(128, 128, 128)):
    im = load(src)
    bg = Image.new('RGBA', im.size, bgc + (255,))
    bg.alpha_composite(im)
    bg.convert('RGB').save(dst)


def edge_of(mask):
    m = mask
    e = m.copy()
    e[1:, :] &= m[:-1, :]
    e[:-1, :] &= m[1:, :]
    e[:, 1:] &= m[:, :-1]
    e[:, :-1] &= m[:, 1:]
    return m & ~e


def overlay(base, new, dst):
    b = np.array(load(base))
    n = np.array(load(new))
    mb = b[:, :, 3] > 128
    mn = n[:, :, 3] > 128
    out = np.full(b.shape[:2] + (3,), 255, np.uint8)
    gray = (n[:, :, :3].astype(int).mean(axis=2) * 0.5 + 100).astype(np.uint8)
    out[mn] = np.stack([gray] * 3, axis=2)[mn]
    out[mn & ~mb] = (255, 0, 255)
    out[mb & ~mn] = (0, 200, 255)
    out[edge_of(mb)] = (255, 0, 0)
    Image.fromarray(out).save(dst)
    newonly = np.count_nonzero(mn & ~mb)
    baseonly = np.count_nonzero(mb & ~mn)
    # max distance of new-only pixels from base mask, per row extents
    print(f"{dst}: new_only={newonly} base_only={baseonly} base={np.count_nonzero(mb)} new={np.count_nonzero(mn)}")
    try:
        from scipy import ndimage
        d = ndimage.distance_transform_edt(~mb)
        dn = d[mn & ~mb]
        if dn.size:
            print(f"  new-outside-base distance: max={dn.max():.1f} p99={np.percentile(dn, 99):.1f} "
                  f">10px={np.count_nonzero(dn > 10)} >20px={np.count_nonzero(dn > 20)}")
            ys, xs = np.nonzero((d > 10) & mn)
            if xs.size:
                print(f"  >10px region bbox x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}")
        d2 = ndimage.distance_transform_edt(~mn)
        db = d2[mb & ~mn]
        if db.size:
            print(f"  base-outside-new distance: max={db.max():.1f} >10px={np.count_nonzero(db > 10)}")
            ys, xs = np.nonzero((d2 > 10) & mb)
            if xs.size:
                print(f"  base>10px region bbox x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}")
    except ImportError:
        pass


def crop(src, dst, x0, y0, x1, y1, scale=1):
    im = load(src).crop((x0, y0, x1, y1))
    bg = Image.new('RGBA', im.size, (128, 128, 128, 255))
    bg.alpha_composite(im)
    if scale != 1:
        bg = bg.resize((bg.width * scale, bg.height * scale), Image.LANCZOS)
    bg.convert('RGB').save(dst)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'stats':
        stats(sys.argv[2:])
    elif cmd == 'native':
        native(sys.argv[2], sys.argv[3], int(sys.argv[4]))
    elif cmd == 'flat':
        bgc = tuple(int(v) for v in sys.argv[4].split(',')) if len(sys.argv) > 4 else (128, 128, 128)
        flat(sys.argv[2], sys.argv[3], bgc)
    elif cmd == 'overlay':
        overlay(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == 'crop':
        a = [int(v) for v in sys.argv[4:9]] if len(sys.argv) > 8 else [int(v) for v in sys.argv[4:8]] + [1]
        crop(sys.argv[2], sys.argv[3], *a)
