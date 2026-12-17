"""Lane L1, 2026-12-11 (item 22, elf tier B bust 01): paint the shell's placeholder-coloured pixels inside a box with
cloth sampled from the master's own shell paint elsewhere (a piece of the capelet Codex painted as something else).

Shell placeholder pixels: in the shell render, r > 120, g < 110, b < 110, r - g > 50 and |g - b| < 25 (the flat
red), or the flat green with --green. The source pool: master pixels in --pool (a box) where the render is
placeholder and the master is cloth (not gold: g - b < 40). The fill takes random pool pixels, darkened to the box's
own render shading (render luminance there over the pool's render luminance), then a 1 px blur. The previous file
goes to <dir>/raw/pre_piece/<name>.

    l1_shell_piece_fill.py <master.png> <shell render.png> --box x0,y0,x1,y1 --pool x0,y0,x1,y1 [--green]
"""
import argparse
import shutil
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage


def placeholder(r, g, b, green):
    if green:
        return (g > 100) & (r < 120) & (b < 120) & (g - r > 30) & (np.abs(r - b) < 30)
    return (r > 120) & (g < 110) & (b < 110) & (r - g > 50) & (np.abs(g - b) < 25)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("master")
    ap.add_argument("render")
    ap.add_argument("--box", required=True)
    ap.add_argument("--pool", required=True)
    ap.add_argument("--green", action="store_true")
    args = ap.parse_args()
    mp = Path(args.master)
    keep = mp.parent / "raw/pre_piece" / mp.name
    keep.parent.mkdir(parents=True, exist_ok=True)
    if not keep.exists():
        shutil.copy2(mp, keep)
    m = np.asarray(Image.open(keep).convert("RGBA")).astype(np.float32)
    s = np.asarray(Image.open(args.render).convert("RGBA")).astype(np.float32)
    r, g, b, a = s[..., 0], s[..., 1], s[..., 2], s[..., 3]
    ph = placeholder(r, g, b, args.green) & (a > 128)
    slum = s[..., :3].mean(axis=2)
    x0, y0, x1, y1 = (int(v) for v in args.box.split(","))
    px0, py0, px1, py1 = (int(v) for v in args.pool.split(","))
    box = np.zeros(ph.shape, bool)
    box[y0:y1, x0:x1] = True
    pool = np.zeros(ph.shape, bool)
    pool[py0:py1, px0:px1] = True
    target = ph & box & (m[..., 3] > 128)
    src = ph & pool & (m[..., 3] > 128) & ((m[..., 1] - m[..., 2]) < 40)
    # the master's own paint there must be the cloth too (not skin or hair painted over the piece)
    if args.green:
        src &= (m[..., 1] >= m[..., 0] + 4) & (m[..., 1] >= m[..., 2])
    else:
        src &= (m[..., 0] >= m[..., 1] + 30)
    if not target.any() or not src.any():
        print("nothing to fill", int(target.sum()), int(src.sum()))
        return
    rng = np.random.default_rng(7)
    ys, xs = np.nonzero(src)
    pick = rng.integers(0, len(ys), int(target.sum()))
    fill = m[ys[pick], xs[pick], :3]
    shade = slum[target] / max(1.0, float(slum[src].mean()))
    fill = fill * np.clip(shade, 0.3, 1.2)[:, None]
    out = m.copy()
    out[target, :3] = fill
    blurred = np.stack([ndimage.gaussian_filter(out[..., c], 1.0) for c in range(3)], -1)
    out[target, :3] = blurred[target]
    Image.fromarray(np.round(np.clip(out, 0, 255)).astype(np.uint8)).save(mp)
    print(f"{mp}: {int(target.sum())} px painted from {int(src.sum())} pool px (shade x{shade.mean():.2f})")


if __name__ == "__main__":
    main()
