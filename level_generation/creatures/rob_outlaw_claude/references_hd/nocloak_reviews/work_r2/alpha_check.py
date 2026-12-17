import numpy as np
from PIL import Image

HD = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_outlaw_claude/references_hd/'
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']

for v in VIEWS:
    base = np.array(Image.open(HD + 'nocloak_base/' + v + '.png').convert('RGBA'))
    ba = base[..., 3]
    for t in ('nocloak_a', 'nocloak_b'):
        m = np.array(Image.open(HD + t + '/' + v + '.png').convert('RGBA'))
        a = m[..., 3]
        bm = ba > 127
        mm = a > 127
        inter = (bm & mm).sum()
        union = (bm | mm).sum()
        partial = ((a > 0) & (a < 255)).sum()
        partial_base = ((ba > 0) & (ba < 255)).sum()
        diff = np.abs(a.astype(int) - ba.astype(int))
        # semi transparent edge pixels brightness (halo check)
        edge = (a > 0) & (a < 200)
        rgb = m[..., :3].astype(int)
        lum = rgb.mean(axis=2)
        edge_lum = lum[edge].mean() if edge.any() else -1
        bright_edge = ((lum > 200) & edge).sum()
        # opaque near-white pixels
        white_opaque = ((lum > 235) & (a > 200)).sum()
        # border rows/cols touching
        ys, xs = np.nonzero(a > 0)
        print(f'{t} {v}: IoU {inter / union:.4f} alpha max diff {diff.max()} mean diff {diff.mean():.3f} '
              f'partial {partial} (base {partial_base}) edge_lum {edge_lum:.1f} bright_edge {bright_edge} '
              f'white_opaque {white_opaque} bbox x{xs.min()}-{xs.max()} y{ys.min()}-{ys.max()} '
              f'unique_alpha {len(np.unique(a))}')
