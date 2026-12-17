import numpy as np
from PIL import Image

R = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_monk_claude/references_hd/'
WORK = R + 'reviews/heads_20261212/work_r2/'
out = []
for tier, bdir, hdir in (('A', R, R + 'head/'), ('C', R + 'tier_c/', R + 'head/tier_c/')):
    body = Image.open(bdir + '01_front.png').convert('RGBA')
    print(tier, 'body size', body.size)
    w, h = body.size
    bg = Image.new('RGBA', body.size, (0, 0, 0, 255))
    bf = Image.alpha_composite(bg, body).convert('RGB')
    # hood region: find top rows with alpha
    a = np.array(body)[..., 3]
    ys = np.where(a.max(1) > 0)[0]
    top = ys.min()
    crop = bf.crop((w // 2 - 200, top, w // 2 + 200, top + 400))
    crop.save(WORK + f'bodyhood_{tier}.png')
    arr = np.array(body).astype(float)
    head = np.array(Image.open(hdir + '01_front.png').convert('RGBA')).astype(float)
    # sample hood colours by row band on the hood exterior: body = columns just outside the opening
    print(' body top y', top)
    for frac in (0.03, 0.08, 0.15, 0.22, 0.3):
        y = int(top + frac * 400 * 1.0)
        row = arr[y]
        m = row[:, 3] > 200
        rgb = row[m][:, :3]
        bright = rgb[rgb.sum(1) > 60]
        print(f'  body y={y} median', np.median(bright, 0).astype(int) if len(bright) else None)
    for y in (180, 300, 420, 550, 700, 850, 1000):
        row = head[y]
        m = row[:, 3] > 200
        xs = np.where(m)[0]
        sel = np.r_[xs[:25], xs[-25:]]
        print(f'  head y={y} edges median', np.median(row[sel, :3], 0).astype(int))
