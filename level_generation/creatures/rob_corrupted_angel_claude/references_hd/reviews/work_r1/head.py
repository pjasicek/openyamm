import numpy as np
from PIL import Image

P = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_angel_claude/references_hd/head/'
HB = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/work_l1/head_bases/mm7_m150_v2/'
W = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_angel_claude/references_hd/reviews/work_r1/'


def load(p):
    return np.array(Image.open(p).convert('RGBA')).astype(np.float32)


for d, tag in [(P, 'new'), (HB, 'base')]:
    a = load(d + '03_left.png')
    b = load(d + '04_right.png')
    bm = b[:, ::-1]
    print(tag, '03 vs mirrored 04 mean abs rgb diff %.2f, alpha diff %.2f' % (
        np.abs(a[..., :3] - bm[..., :3]).mean(), np.abs(a[..., 3] - bm[..., 3]).mean()))

# side-by-side and blink overlays for features
for v in ['01_front', '03_left', '04_right', '02_back']:
    n = load(P + v + '.png')
    b = load(HB + v + '.png')
    g = np.full(n.shape[:2] + (3,), 128, np.float32)

    def comp(x):
        f = x[..., 3:4] / 255.0
        return x[..., :3] * f + g * (1 - f)
    cn = comp(n)
    cb = comp(b)
    blend = 0.5 * cn + 0.5 * cb
    # edge overlay: base luminance edges in red over new
    lb = cb.mean(axis=2)
    gy, gx = np.gradient(lb)
    e = np.hypot(gx, gy) > 18
    ov = cn.copy()
    ov[e] = [255, 0, 0]
    out = np.concatenate([cb, cn, ov], axis=1)
    Image.fromarray(out.clip(0, 255).astype(np.uint8)).resize((1881, 627)).save(W + 'headcmp_' + v + '.png')
    # crop of face region in the overlay at full res
    Image.fromarray(ov.clip(0, 255).astype(np.uint8)).save(W + 'headov_' + v + '.png')
