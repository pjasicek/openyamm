import sys
from PIL import Image
import numpy as np
from scipy import ndimage

ROOT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_imp_claude/references_hd/'
WORK = ROOT + 'reviews/work_r2/'
NAT = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rise_of_baa/native/xm1076/'

for f in ['00_three_quarter', '01_front', '02_back', '03_left', '04_right']:
    im = Image.open(ROOT + f + '.png').convert('RGBA')
    a = np.array(im)[:, :, 3]
    lab, n = ndimage.label(a > 0)
    sizes = ndimage.sum(np.ones_like(a), lab, range(1, n + 1))
    main = int(np.argmax(sizes)) + 1
    stray = [int(s) for i, s in enumerate(sizes) if i + 1 != main]
    semi = int(((a > 0) & (a < 255)).sum())
    mb = ndimage.find_objects((lab == main).astype(int))[0]
    print(f, 'components', n, 'stray px', sum(stray), 'largest stray', max(stray) if stray else 0,
          'semi px', semi, 'main bbox y', mb[0].start, mb[0].stop, 'x', mb[1].start, mb[1].stop)
    # composite on grey and on white to check halos
    for bg, name in [((128, 128, 128, 255), 'grey'), ((255, 255, 255, 255), 'white')]:
        c = Image.new('RGBA', im.size, bg)
        c.alpha_composite(im)
        c.convert('RGB').save(WORK + f + '_' + name + '.png')

# upscale native sheet
nat = Image.open(NAT + 'standing_views.png').convert('RGBA')
c = Image.new('RGBA', nat.size, (128, 128, 128, 255))
c.alpha_composite(nat)
c = c.resize((nat.width * 3, nat.height * 3), Image.NEAREST)
c.convert('RGB').save(WORK + 'native_x3.png')
att = Image.open(NAT + 'attack_front.png').convert('RGBA')
c = Image.new('RGBA', att.size, (128, 128, 128, 255))
c.alpha_composite(att)
c.crop((0, 0, 800, att.height)).resize((2400, att.height * 3), Image.NEAREST).convert('RGB').save(WORK + 'attack_x3.png')
