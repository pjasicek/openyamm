import numpy as np
from PIL import Image
from scipy import ndimage

NEW = "/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_cerberus_claude/references_hd/"
for v in ["00_three_quarter", "01_front", "02_back", "03_left", "04_right"]:
    im = np.asarray(Image.open(NEW + v + ".png").convert("RGBA")).astype(np.float32)
    a = im[..., 3]
    body = ndimage.binary_dilation(a > 128, iterations=12)
    stray = (a > 8) & ~body
    lab, n = ndimage.label(a > 8)
    sizes = ndimage.sum(np.ones_like(a), lab, range(1, n + 1))
    rgb = im[..., :3][a > 128]
    lum = (0.299 * rgb[:, 0] + 0.587 * rgb[:, 1] + 0.114 * rgb[:, 2])
    print(v, "stray px", int(stray.sum()), "max stray alpha", int(a[stray].max()) if stray.any() else 0,
          "components", n, "small comps(<200px)", int((sizes < 200).sum()),
          "mean lum %.1f p90 %.1f" % (lum.mean(), np.percentile(lum, 90)),
          "mean rgb", rgb.mean(0).round(1))
