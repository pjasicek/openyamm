import numpy as np
from PIL import Image
from pathlib import Path

N = Path("/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native")
W = Path(__file__).resolve().parent
for t, xm in (("A", "xm1052"), ("B", "xm1053"), ("C", "xm1054")):
    for name in ("standing_views.png", "attack_front.png"):
        im = Image.open(N / xm / name).convert("RGBA")
        a = np.array(im)
        bg = np.full(a.shape[:2] + (3,), 120, np.uint8)
        al = a[..., 3:4] / 255
        out = Image.fromarray((a[..., :3] * al + bg * (1 - al)).astype(np.uint8))
        f = 3 if name.startswith("standing") else 3
        out = out.resize((out.width * f, out.height * f), Image.NEAREST)
        out.save(W / f"maestro_{t}_{name}")
        print(t, name, out.size)
