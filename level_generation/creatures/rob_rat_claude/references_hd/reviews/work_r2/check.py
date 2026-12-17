import sys
import json
import numpy as np
from PIL import Image

C = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
FAMS = {
    'rat': ('rob_rat_claude', 'mm6_rat_claude', 'xm1187', 'xm1189'),
    'bat': ('rob_bat_claude', 'mm6_bat_claude', 'xm1007', 'xm1009'),
    'serpentfly': ('rob_serpentfly_claude', 'mm9_dfly_claude', 'xm1028', 'xm1030'),
}
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def load(p):
    return np.array(Image.open(p).convert('RGBA'))


def bbox(m):
    ys, xs = np.nonzero(m)
    return (int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())) if len(xs) else None


for fam, (proj, base, sa, sc) in FAMS.items():
    work = C + proj + '/references_hd/reviews/work_r2/'
    for tier, sub in (('A', ''), ('C', 'tier_c/')):
        rows = []
        for v in VIEWS:
            b = load(C + base + '/references_hd/' + v + '.png')
            m = load(C + proj + '/references_hd/' + sub + v + '.png')
            ba = b[..., 3] > 127
            ma = m[..., 3] > 127
            inter = (ba & ma).sum()
            uni = (ba | ma).sum()
            iou = inter / uni
            semi = ((m[..., 3] > 0) & (m[..., 3] < 255)).sum()
            # rgb under alpha 0
            zero = m[..., 3] == 0
            rgb0 = int((m[zero][:, :3].max(axis=1) > 0).sum())
            # light pixels near the edge (white halo): opaque pixels whose neighbour is transparent and that are very bright
            edge = ma & ~np.roll(ma, 1, 0) | ma & ~np.roll(ma, -1, 0) | ma & ~np.roll(ma, 1, 1) | ma & ~np.roll(ma, -1, 1)
            lum = m[..., :3].mean(axis=2)
            bright_edge = int(((lum > 220) & edge).sum())
            # colour diff inside
            both = ba & ma
            dmean = float(np.abs(b[..., :3].astype(int) - m[..., :3].astype(int))[both].mean())
            rows.append((v, m.shape[1], m.shape[0], round(float(iou), 4), int(semi), rgb0, bright_edge, int(edge.sum()),
                         round(dmean, 1), bbox(ma), bbox(ba)))
            # side-by-side base | master | mask diff
            h, w = b.shape[:2]
            diff = np.zeros((h, w, 4), np.uint8)
            diff[..., 3] = 255
            diff[ba & ~ma] = (255, 0, 0, 255)
            diff[ma & ~ba] = (0, 255, 0, 255)
            diff[ba & ma] = (60, 60, 60, 255)
            def flat(a):
                bg = np.full((h, w, 3), 128, np.uint8)
                al = a[..., 3:4] / 255.0
                return (a[..., :3] * al + bg * (1 - al)).astype(np.uint8)
            sheet = np.concatenate([flat(b), flat(m), diff[..., :3]], axis=1)
            Image.fromarray(sheet).resize((w * 3 // 2, h // 2)).save(work + 'cmp_%s_%s.png' % (tier, v))
        print(fam, tier)
        for r in rows:
            print('  ', r)
