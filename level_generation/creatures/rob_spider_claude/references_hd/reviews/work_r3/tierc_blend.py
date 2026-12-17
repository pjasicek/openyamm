from pathlib import Path

import numpy as np
from PIL import Image

HD = Path('/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_spider_claude/references_hd')
W = HD / 'reviews' / 'work_r3'
box = (480, 150, 900, 480)
a = Image.open(W / '00_three_quarter_magenta.png').crop(box)
c = Image.open(W / 'tierc00_magenta.png').crop(box)
blend = Image.blend(a, c, 0.5)
# alpha difference map over the full frame: red = only A, green = only C
aa = np.array(Image.open(HD / '00_three_quarter.png'))[..., 3] > 128
cc = np.array(Image.open(HD / 'tier_c' / '00_three_quarter.png'))[..., 3] > 128
diff = np.zeros(aa.shape + (3,), np.uint8)
diff[aa & cc] = (200, 200, 200)
diff[aa & ~cc] = (255, 0, 0)
diff[~aa & cc] = (0, 255, 0)
print('silhouette IoU %.3f' % ((aa & cc).sum() / (aa | cc).sum()))
d = Image.fromarray(diff)
sheet = Image.new('RGB', (box[2] - box[0], (box[3] - box[1]) * 4), (0, 0, 0))
sheet.paste(a, (0, 0))
sheet.paste(c, (0, box[3] - box[1]))
sheet.paste(blend, (0, 2 * (box[3] - box[1])))
sheet.paste(d.crop(box), (0, 3 * (box[3] - box[1])))
sheet.save(W / 'tierc_abdomen_sheet.png')
d.save(W / 'tierc_silhouette_diff.png')
