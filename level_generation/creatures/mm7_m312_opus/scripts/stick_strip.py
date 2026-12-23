"""Stick figures of dumped clips: stick_strip.py <in.npz> <out.png> [frames=12]. One row front, one row side per clip, hand paths drawn; right arm red, left blue."""
import sys, re
import numpy as np
from PIL import Image, ImageDraw
d = np.load(sys.argv[1]); F = int(sys.argv[3]) if len(sys.argv) > 3 else 12; tags = sorted({k.split('|')[0] for k in d}); W, H = 170, 190; o = Image.new('RGB', (F * W + W, len(tags) * 2 * H), (28, 30, 34)); g = ImageDraw.Draw(o)
for t, tag in enumerate(tags):
    nm = [str(x) for x in d[tag + '|names']]; par = d[tag + '|parent']; p = d[tag + '|M'][..., :3, 3].copy(); hi = d[tag + '|rest'][:, 2, 3]; h = max(hi.max(), .1); p /= h
    find = lambda *k: next((i for i, n in enumerate(nm) if all(x in n for x in k)), None)
    RH = next(i for i, n in enumerate(nm) if re.search(r'(R[ _]?Hand|RightHand)$', n)); LH = next(i for i, n in enumerate(nm) if re.search(r'(L[ _]?Hand|LeftHand)$', n)); k = [i for i, n in enumerate(nm) if re.search(r'(R[ _]Foot|RightFoot|L[ _]Foot|LeftFoot)$', n)]
    toe = [i for i, n in enumerate(nm) if re.search(r'(Toe0|ToeBase)$', n)]; fw = (p[0, toe].mean(0) - p[0, k].mean(0))[:2]; fw /= np.linalg.norm(fw); lat = np.array([-fw[1], fw[0]]); c = p[0, k].mean(0)[:2]      # lat = her left
    sp = np.linalg.norm(np.diff(p[:, RH], axis=0), axis=1) * 30; sl = np.linalg.norm(np.diff(p[:, LH], axis=0), axis=1) * 30
    P2 = [np.stack([(p[..., :2] - c) @ lat, p[..., 2]], -1), np.stack([(p[..., :2] - c) @ fw, p[..., 2]], -1)]
    for r in range(2):
        y0 = (t * 2 + r + 1) * H - 12; q = P2[r]; X = lambda a, x0: (x0 + W / 2 + a[0] * H * .72, y0 - a[1] * H * .72)
        for c_ in range(F + 1):
            fr = round((c_) * (len(p) - 1) / (F - 1)) if c_ < F else None; x0 = c_ * W
            if fr is None:
                for H_, col in ((RH, (255, 90, 80)), (LH, (90, 150, 255))):
                    for i in range(len(p)): a = X(q[i, H_], x0); g.ellipse((a[0] - 2, a[1] - 2, a[0] + 2, a[1] + 2), fill=col)
                continue
            for i, pa in enumerate(par):
                if pa < 0 or 'Bone' in nm[i]: continue
                n = nm[i]; col = (255, 90, 80) if re.search(r'(R[ _](Upper|Fore|Hand|Clav|Finger)|Right(Arm|Fore|Hand|Sho))', n) else (90, 150, 255) if re.search(r'(L[ _](Upper|Fore|Hand|Clav|Finger)|Left(Arm|Fore|Hand|Sho))', n) else (200, 200, 190)
                g.line([X(q[fr, pa], x0), X(q[fr, i], x0)], fill=col, width=3)
            if r == 0: g.text((x0 + 4, y0 - H + 14), f'{tag[:22] if c_ == 0 else ""} f{fr}', fill=(255, 255, 255))
    print(tag, len(p), 'frames; R peak', sp.max().round(1), 'at', sp.argmax(), ' L peak', sl.max().round(1), 'at', sl.argmax())
o.save(sys.argv[2])
