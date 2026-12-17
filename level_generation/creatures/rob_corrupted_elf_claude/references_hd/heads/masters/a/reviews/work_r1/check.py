"""Review r1: alpha statistics, overlays of masters on the base views, face crops."""
import numpy as np
from PIL import Image, ImageChops, ImageDraw

ROOT = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_elf_claude/references_hd/heads/masters/a"
OUT = ROOT + "/reviews/work_r1"
VIEWS = ["00_three_quarter", "01_front", "02_back", "03_left", "04_right"]

for v in VIEWS:
    m = Image.open(f"{ROOT}/head/{v}.png")
    b = Image.open(f"{ROOT}/base/{v}.png")
    print(v, "master", m.size, m.mode, "base", b.size, b.mode)
    ma = np.array(m.convert("RGBA")).astype(int)
    ba = np.array(b.convert("RGBA")).astype(int)
    a = ma[..., 3]
    faint = ((a > 0) & (a < 16)).sum()
    semi = ((a >= 16) & (a < 240)).sum()
    rgb_under0 = (ma[a == 0][:, :3].max() if (a == 0).any() else 0)
    ys, xs = np.nonzero(a > 0)
    bbox = (xs.min(), ys.min(), xs.max(), ys.max())
    edge = (a[0, :].max(), a[-1, :].max(), a[:, 0].max(), a[:, -1].max())
    bys, bxs = np.nonzero(ba[..., 3] > 0)
    bb = (bxs.min(), bys.min(), bxs.max(), bys.max())
    print(f"  alpha faint1-15={faint} semi16-239={semi} maxRGBunder0={rgb_under0} bbox={bbox} edgeAlpha={edge}")
    print(f"  base bbox={bb}")
    # union/IoU of silhouettes
    mm = a > 127
    bm = ba[..., 3] > 127
    inter = (mm & bm).sum()
    union = (mm | bm).sum()
    print(f"  IoU vs base={inter / union:.3f} master-only px={(mm & ~bm).sum()} base-only px={(bm & ~mm).sum()}")

    # overlay: base in red channel-ish, master in cyan, 50/50 composite on grey
    grey = Image.new("RGBA", m.size, (128, 128, 128, 255))
    mc = grey.copy()
    mc.alpha_composite(m.convert("RGBA"))
    bc = grey.copy()
    bc.alpha_composite(b.convert("RGBA"))
    blend = Image.blend(mc, bc, 0.5)
    blend.convert("RGB").save(f"{OUT}/blend_{v}.png")
    # side by side with gridlines every 50 px
    sbs = Image.new("RGB", (m.width * 2, m.height), (0, 0, 0))
    sbs.paste(mc.convert("RGB"), (0, 0))
    sbs.paste(bc.convert("RGB"), (m.width, 0))
    d = ImageDraw.Draw(sbs)
    for y in range(0, m.height, 50):
        d.line([(0, y), (sbs.width, y)], fill=(255, 0, 0) if y % 250 == 0 else (60, 60, 60), width=1)
    sbs.save(f"{OUT}/sbs_{v}.png")
