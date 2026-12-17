"""Lane L1, 2026-12-11 (item 22, Corrupted Elf tier C body masters on L7's shell_views_v4/c/body, 2048x2048).

    l1_elf_c_body.py prep        the selected Codex returns (1254x1254, the generator's size for these canvases)
                                 kept in body/raw/codex_1254/ and scaled to 2048 (Lanczos) as body/<view>.png
    l1_elf_c_body.py composite   after the conform: the frozen bust masters' paint put over the hood, capelet and head
                                 (Codex left the render's dark hair cap in the hood opening). The bust render maps
                                 onto the body render by a scale and an offset (both orthographic, same direction),
                                 found by matching the two renders' alphas over the hood; the paint goes only where
                                 the body render shows the same surface as the bust render (colour match), so the
                                 quiver, arrows and bow in front of the hood keep the body paint. RGB only.
"""
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

H = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads")
M = H / "masters/c"
V = H / "shell_views_v4/c"
VIEWS = ["01_front", "02_back", "03_left", "04_right"]


def load(p):
    return np.asarray(Image.open(p).convert("RGBA")).astype(np.float32)


def prep():
    keep = M / "body/raw/codex_1254"
    keep.mkdir(parents=True, exist_ok=True)
    for v in VIEWS:
        src = M / "body" / f"{v}.png"
        k = keep / f"{v}.png"
        if not k.exists():
            shutil.copy2(src, k)
        im = Image.open(k).convert("RGBA")
        # premultiplied resize so the edge colours do not pick up the transparent black
        a = np.asarray(im).astype(np.float32)
        a[..., :3] *= a[..., 3:4] / 255.0
        big = np.stack([np.asarray(Image.fromarray(a[..., c]).resize((2048, 2048), Image.LANCZOS))
                        for c in range(4)], -1)
        big = np.clip(big, 0, 255)
        al = big[..., 3:4]
        big[..., :3] = np.where(al > 0.5, big[..., :3] * 255.0 / np.maximum(al, 1e-3), 0)
        out = np.round(np.clip(big, 0, 255)).astype(np.uint8)
        out[out[..., 3] == 0] = 0
        Image.fromarray(out).save(src)
        print(f"{v}: {k.name} 1254 -> body/{v}.png 2048")


def resample(img, s, tx, ty, shape):
    """out[y, x] = img[(y - ty) / s, (x - tx) / s]"""
    hh, ww = shape
    yy, xx = np.mgrid[0:hh, 0:ww].astype(np.float32)
    sy, sx = (yy - ty) / s, (xx - tx) / s
    if img.ndim == 2:
        return ndimage.map_coordinates(img, [sy, sx], order=1, mode="constant", cval=0)
    return np.stack([ndimage.map_coordinates(img[..., c], [sy, sx], order=1, mode="constant", cval=0)
                     for c in range(img.shape[2])], -1)


def fit(bust_a, body_a):
    """scale and offset mapping the bust render onto the body render: the head and hood (the bust's top 55 %)."""
    bys, bxs = np.nonzero(bust_a > 128)
    b_top, b_bot = bys.min(), bys.max()
    head_rows = b_top + 0.55 * (b_bot - b_top)
    Bys, Bxs = np.nonzero(body_a > 128)
    B_top = Bys.min()
    best = None
    for s in np.arange(0.30, 1.30, 0.004):
        ty = B_top - s * b_top
        # horizontal: the centre of the top 40 rows
        bc = bxs[bys < b_top + 40].mean()
        Bc = Bxs[Bys < B_top + 40 * s].mean()
        tx = Bc - s * bc
        y_lim = int(ty + s * head_rows)
        x0, x1 = int(tx + s * bxs.min()) - 5, int(tx + s * bxs.max()) + 5
        y0 = int(B_top) - 3
        if y_lim <= y0 + 10 or x1 <= x0:
            continue
        sub = (slice(max(0, y0), y_lim), slice(max(0, x0), min(body_a.shape[1], x1)))
        yy, xx = np.mgrid[sub]
        bb = ndimage.map_coordinates(bust_a, [(yy - ty) / s, (xx - tx) / s], order=1, mode="constant") > 128
        BB = body_a[sub] > 128
        iou = (bb & BB).sum() / max(1, (bb | BB).sum())
        if best is None or iou > best[0]:
            best = (iou, s, tx, ty)
    return best, head_rows


def composite():
    for v in VIEWS:
        bust_r = load(V / "bust" / f"{v}.png")
        body_r = load(V / "body" / f"{v}.png")
        bust_m = load(M / "bust" / f"{v}.png")
        body_m = load(M / "body" / f"{v}.png")
        (iou, s, tx, ty), head_rows = fit(bust_r[..., 3], body_r[..., 3])
        shape = body_r.shape[:2]
        br = resample(bust_r, s, tx, ty, shape)
        bm = resample(bust_m, s, tx, ty, shape)
        # the region: the bust's surface above its lower edge (the last 12 % of the bust faded out, where the body
        # carries on below the bust's cut)
        bys = np.nonzero(bust_r[..., 3] > 128)[0]
        cut = ty + s * (bys.min() + 0.88 * (bys.max() - bys.min()))
        fade_end = ty + s * bys.max()
        rows = np.arange(shape[0], dtype=np.float32)
        ramp = np.clip((fade_end - rows) / max(1.0, fade_end - cut), 0, 1)[:, None]
        same = np.abs(br[..., :3] - body_r[..., :3]).sum(-1) < 60
        mask = (br[..., 3] > 200) & (body_r[..., 3] > 200) & (bm[..., 3] > 200) & same
        mask = ndimage.binary_opening(mask, iterations=1)
        w = np.clip(ndimage.gaussian_filter(mask.astype(np.float32), 1.0), 0, 1) * ramp
        w *= (body_m[..., 3] > 0)
        out = body_m.copy()
        out[..., :3] = body_m[..., :3] * (1 - w[..., None]) + bm[..., :3] * w[..., None]
        keep = M / "body/raw/precomposite"
        keep.mkdir(parents=True, exist_ok=True)
        if not (keep / f"{v}.png").exists():
            shutil.copy2(M / "body" / f"{v}.png", keep / f"{v}.png")
        res = np.round(np.clip(out, 0, 255)).astype(np.uint8)
        res[res[..., 3] == 0] = 0
        Image.fromarray(res).save(M / "body" / f"{v}.png")
        occl = (br[..., 3] > 200) & (body_r[..., 3] > 200) & ~same & (rows[:, None] < cut)
        print(f"{v}: bust -> body scale {s:.3f} offset ({tx:.1f}, {ty:.1f}) IoU {iou:.3f}; "
              f"{int((w > 0.5).sum())} px from the bust masters; {int(occl.sum())} px kept (occluders/differences)")


if __name__ == "__main__":
    {"prep": prep, "composite": composite}[sys.argv[1]]()
