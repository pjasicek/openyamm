import numpy as np
from PIL import Image
from scipy import ndimage

ROOT = "/home/pjasicek/github/OpenYAMM/level_generation/creatures"
BASE = ROOT + "/mm6_gua_rebuild_claude/references_head"
HEAD = ROOT + "/rob_soldier_claude/references_hd/head"
OUT = HEAD + "/reviews/work_r2"
VIEWS = [("01_front", "00_front"), ("02_back", "03_back"), ("03_left", "02_left"), ("04_right", "04_right")]
TIERS = [("A", HEAD), ("B", HEAD + "/tier_b"), ("C", HEAD + "/tier_c")]


def alpha(p):
    return np.array(Image.open(p).convert("RGBA"))[..., 3]


for view, bview in VIEWS:
    bm = alpha(f"{BASE}/{bview}.png") > 127
    dist_out_base = ndimage.distance_transform_edt(~bm)
    dist_out_master = None
    for tier, folder in TIERS:
        a = alpha(f"{folder}/clean/{view}.png")
        mm = a > 127
        d_m = ndimage.distance_transform_edt(~mm)
        # how far master pixels stick out of base, how far base pixels are missing from master
        out = dist_out_base[mm]
        miss = d_m[bm]
        lab, n = ndimage.label(a > 0)
        sizes = ndimage.sum(np.ones_like(a), lab, range(1, n + 1))
        small = [(int(s), tuple(int(v) for v in ndimage.center_of_mass(lab == i + 1)))
                 for i, s in enumerate(sizes) if s < 5000]
        # rows-of-band: where missing > 6 px, which y range
        far = (d_m > 6) & bm
        ys, xs = np.nonzero(far)
        rng = f"y {ys.min()}-{ys.max()} x {xs.min()}-{xs.max()}" if len(ys) else "-"
        hist = np.histogram(a[mm], bins=[128, 240, 250, 254, 255, 256])[0]
        print(f"{tier} {view}: stick-out max {out.max():.0f}px p99 {np.percentile(out, 99.9):.0f}; "
              f"missing max {miss.max():.0f}px p99.9 {np.percentile(miss, 99.9):.0f}; missing>6px {far.sum()} ({rng}); "
              f"islands {n} small {small[:6]} opaque-alpha hist {hist.tolist()}")
