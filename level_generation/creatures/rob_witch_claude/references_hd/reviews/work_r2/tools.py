"""Reviewer 2 helpers: upscale native frames, inspect master alpha, overlay outlines."""
import sys
import numpy as np
from PIL import Image


def up(src, dst, scale=4, bg=(60, 60, 70)):
    im = Image.open(src).convert('RGBA')
    im = im.resize((im.width * scale, im.height * scale), Image.NEAREST)
    out = Image.new('RGBA', im.size, bg + (255,))
    out.alpha_composite(im)
    out.convert('RGB').save(dst)


def alpha(src):
    im = Image.open(src)
    a = np.array(im.convert('RGBA'))
    al = a[..., 3]
    ys, xs = np.nonzero(al > 16)
    hist = np.bincount(al.ravel(), minlength=256)
    partial = int(((al > 0) & (al < 255)).sum())
    print(f'{src.split("/")[-1]}: size={im.size} mode={im.mode} bbox x[{xs.min()},{xs.max()}] y[{ys.min()},{ys.max()}] '
          f'margins L{xs.min()} R{im.width-1-xs.max()} T{ys.min()} B{im.height-1-ys.max()} '
          f'opaque={int((al==255).sum())} zero={int(hist[0])} partial={partial} '
          f'corner_a={al[0,0]},{al[0,-1]},{al[-1,0]},{al[-1,-1]}')
    # light halo: partial alpha pixels with very bright rgb
    edge = (al > 0) & (al < 200)
    if edge.any():
        rgb = a[..., :3][edge].astype(int)
        print(f'   edge mean rgb={rgb.mean(0).round(1)} bright(>220)={int((rgb.min(1) > 220).sum())}')
    # isolated specks: count connected components roughly via scipy if present
    try:
        from scipy import ndimage
        lab, n = ndimage.label(al > 16)
        sizes = ndimage.sum(np.ones_like(al), lab, range(1, n + 1))
        small = [int(s) for s in sizes if s < 200]
        print(f'   components={n} small(<200px)={len(small)} sizes_top={sorted([int(s) for s in sizes])[-3:]}')
    except ImportError:
        pass


def on_bg(src, dst, bg=(60, 60, 70), scale=1.0):
    im = Image.open(src).convert('RGBA')
    if scale != 1.0:
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    out = Image.new('RGBA', im.size, bg + (255,))
    out.alpha_composite(im)
    out.convert('RGB').save(dst)


def overlay(base, new, dst):
    """Base outline red, new outline green, both: yellow-ish."""
    a = np.array(Image.open(base).convert('RGBA'))[..., 3] > 128
    b = np.array(Image.open(new).convert('RGBA'))[..., 3] > 128
    out = np.zeros(a.shape + (3,), np.uint8)
    out[a & b] = (90, 90, 90)
    out[a & ~b] = (255, 60, 60)
    out[~a & b] = (60, 255, 60)
    inter = (a & b).sum()
    uni = (a | b).sum()
    print(f'{dst.split("/")[-1]}: IoU={inter/uni:.4f} base_only={int((a&~b).sum())} new_only={int((~a&b).sum())}')
    Image.fromarray(out).save(dst)


def crop(src, dst, box, scale=1.0, bg=(60, 60, 70)):
    im = Image.open(src).convert('RGBA').crop(tuple(box))
    if scale != 1.0:
        im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    out = Image.new('RGBA', im.size, bg + (255,))
    out.alpha_composite(im)
    out.convert('RGB').save(dst)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'up':
        up(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 4)
    elif cmd == 'alpha':
        for p in sys.argv[2:]:
            alpha(p)
    elif cmd == 'bg':
        on_bg(sys.argv[2], sys.argv[3], scale=float(sys.argv[4]) if len(sys.argv) > 4 else 1.0)
    elif cmd == 'overlay':
        overlay(sys.argv[2], sys.argv[3], sys.argv[4])
    elif cmd == 'crop':
        crop(sys.argv[2], sys.argv[3], [int(v) for v in sys.argv[4].split(',')],
             float(sys.argv[5]) if len(sys.argv) > 5 else 1.0)
