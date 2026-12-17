import numpy as np
from PIL import Image
from scipy import ndimage

PROJ = '/home/pjasicek/github/OpenYAMM/level_generation/creatures/rob_corrupted_angel_claude/references_hd'
for v in ['00_three_quarter.png', '01_front.png', '02_back.png', '03_left.png', '04_right.png']:
    a = np.array(Image.open(PROJ + '/' + v).convert('RGBA'))
    al = a[..., 3]
    body = al >= 128
    lab, n = ndimage.label(body)
    sizes = ndimage.sum(body, lab, range(1, n + 1))
    main = lab == (np.argmax(sizes) + 1)
    near = ndimage.binary_dilation(main, iterations=12)
    far = ~near & (al > 0)
    print(v, 'far px', int(far.sum()), 'far a>=16', int((far & (al >= 16)).sum()),
          'far a>=64', int((far & (al >= 64)).sum()), 'max far alpha', int(al[far].max()) if far.any() else 0,
          'mean far rgb', a[far][:, :3].mean(0).round(1) if far.any() else None)
