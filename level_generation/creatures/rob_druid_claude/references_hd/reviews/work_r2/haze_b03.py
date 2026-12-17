import numpy as np
from PIL import Image
from pathlib import Path
from scipy import ndimage

W = Path(__file__).resolve().parent
img = np.array(Image.open("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_druid_claude/references_hd/"
                          "tier_b/03_left.png").convert("RGBA"))
a = img[..., 3].astype(int)
fig = a >= 128
near = ndimage.binary_dilation(fig, iterations=6)
far = (a >= 32) & ~near
lab, n = ndimage.label(ndimage.binary_dilation(far, iterations=3))
for i, sl in enumerate(ndimage.find_objects(lab)):
    sub = far[sl]
    print(i, sl[1].start, sl[0].start, sl[1].stop, sl[0].stop, int(sub.sum()), int(a[sl][sub].max()),
          img[sl][sub][:, :3].mean(axis=0).round())
# visual: alpha amplified, on black
vis = np.clip(a * 4, 0, 255).astype(np.uint8)
Image.fromarray(vis).save(W / "b03_alpha_x4.png")
