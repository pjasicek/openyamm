import numpy as np
from PIL import Image

C = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
FAMS = {
    'rat': ('rob_rat_claude', 'mm6_rat_claude'),
    'bat': ('rob_bat_claude', 'mm6_bat_claude'),
    'serpentfly': ('rob_serpentfly_claude', 'mm9_dfly_claude'),
}
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']
for fam, (proj, base) in FAMS.items():
    for tier, sub in (('A', ''), ('C', 'tier_c/')):
        for v in VIEWS:
            b = np.array(Image.open(C + base + '/references_hd/' + v + '.png').convert('RGBA'))
            m = np.array(Image.open(C + proj + '/references_hd/' + sub + v + '.png').convert('RGBA'))
            same = int((b[..., 3] == m[..., 3]).all())
            low_m = int(((m[..., 3] > 0) & (m[..., 3] < 128)).sum())
            low_b = int(((b[..., 3] > 0) & (b[..., 3] < 128)).sum())
            # visible low-alpha specks: 8 < alpha < 128 and luminance*alpha notable
            lum = m[..., :3].mean(axis=2) * m[..., 3] / 255.0
            speck = int(((m[..., 3] > 8) & (m[..., 3] < 128)).sum())
            print(fam, tier, v, 'alpha==base', same, 'low_m', low_m, 'low_b', low_b, 'a8-128', speck,
                  'uniq', len(np.unique(m[..., 3])))
