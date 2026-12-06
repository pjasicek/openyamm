"""Which pixels change between the poses: tells where the arms must be cut."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

src = Path(sys.argv[1])
out = Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)


def load(folder, stem):
    for p in (src / folder).iterdir():
        if p.stem.lower() == stem:
            return np.array(Image.open(p).convert('RGBA')).astype(int)
    raise FileNotFoundError(stem)


for folder in ['lizman 1', 'lizman 2', 'lizwoman 1', 'lizwoman 2']:
    a, b, c, d, t = (load(folder, s) for s in ['posea', 'poseb', 'posec', 'posed', 'tail'])
    tag = folder.replace(' ', '')

    def changed(x, y):
        return (np.abs(x - y).max(axis=2) > 12)

    ab, bc, cd = changed(a, b), changed(b, c), changed(c, d)
    tail_vis = t[:, :, 3] > 20
    # does D == C with the tail drawn over/under?
    print(f'{tag}: A!=B {ab.sum()} px  B!=C {bc.sum()} px  C!=D {cd.sum()} px  tail opaque {tail_vis.sum()} px  '
          f'C!=D inside tail {(cd & tail_vis).sum()}')
    ys, xs = np.nonzero(ab)
    print(f'   A/B change bbox x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}')
    ys, xs = np.nonzero(bc)
    if len(xs):
        print(f'   B/C change bbox x {xs.min()}-{xs.max()} y {ys.min()}-{ys.max()}')
    # colour map crop
    x0, y0, x1, y1 = 1500, 150, 2048, 1220
    rgb = (np.array(Image.fromarray(a.astype(np.uint8)).convert('L'))[:, :, None] * 0.35).repeat(3, 2)
    rgb[ab] = (255, 60, 60)
    rgb[bc & ~ab] = (60, 200, 255)
    rgb[cd & ~ab & ~bc] = (255, 220, 40)
    Image.fromarray(rgb[y0:y1, x0:x1].astype(np.uint8)).save(out / f'{tag}_diff.png')
