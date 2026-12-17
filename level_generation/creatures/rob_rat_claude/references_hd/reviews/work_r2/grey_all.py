import numpy as np
from PIL import Image

C = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/'
FAMS = {
    'rat': ('rob_rat_claude', 'mm6_rat_claude', 'xm1187', 'xm1189'),
    'bat': ('rob_bat_claude', 'mm6_bat_claude', 'xm1007', 'xm1009'),
    'serpentfly': ('rob_serpentfly_claude', 'mm9_dfly_claude', 'xm1028', 'xm1030'),
}
VIEWS = ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']


def comp(p, bg=(150, 150, 150)):
    a = np.array(Image.open(p).convert('RGBA')).astype(float)
    al = a[..., 3:4] / 255.0
    return Image.fromarray((a[..., :3] * al + np.array(bg) * (1 - al)).astype(np.uint8))


for fam, (proj, base, sa, sc) in FAMS.items():
    work = C + proj + '/references_hd/reviews/work_r2/'
    for tier, sub in (('A', ''), ('C', 'tier_c/')):
        for v in VIEWS:
            comp(C + proj + '/references_hd/' + sub + v + '.png').save(work + 'g_%s_%s.png' % (tier, v))
    for v in VIEWS:
        comp(C + base + '/references_hd/' + v + '.png').save(work + 'g_base_%s.png' % v)
    # Maestro sheets upscaled x3 nearest, on grey
    for tier, s in (('A', sa), ('C', sc)):
        for n in ('standing_views', 'attack_front'):
            im = comp(C + 'rise_of_baa/native/' + s + '/' + n + '.png')
            im = im.resize((im.width * 3, im.height * 3), Image.NEAREST)
            im.save(work + 'maestro_%s_%s.png' % (tier, n))
