import sys
import numpy as np
from PIL import Image
# usage: mouth.py img... ; prints the dark rows (mouth opening or lip line) in the central mouth band x 600-700,
# y 700-860: per row, mean luminance of the band.
for p in sys.argv[1:]:
    a = np.array(Image.open(p).convert('RGB')).astype(np.float32).mean(axis=2)
    band = a[700:860, 610:690].mean(axis=1)
    print(p.split('creatures/')[-1])
    dark = [700 + i for i, v in enumerate(band) if v < 0.55 * np.median(band)]
    print('  min row', 700 + int(np.argmin(band)), 'value', int(band.min()), 'median', int(np.median(band)))
    if dark:
        print('  dark rows', dark[0], '-', dark[-1], 'centre', (dark[0] + dark[-1]) / 2, 'n', len(dark))
    print('  profile', ' '.join(f'{700 + i}:{int(v)}' for i, v in enumerate(band) if i % 5 == 0))
