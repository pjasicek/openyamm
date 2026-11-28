"""Split the longest curved hardware UV island at two cross-sections and repack at a single density."""

from collections import Counter
import subprocess
import sys

import numpy as np
import tp_common as C
import texture_quality

source, dest = (C.PROJECT / 'work' / (key + '.npz') for key in sys.argv[1:3])
if dest.exists():
    raise SystemExit(f'{dest.name} is locked')
layout = dict(np.load(source))
uv = layout['uv']
_, labels = np.unique(texture_quality.islands(uv, layout['xyz']), return_inverse=True)
lengths = [
    np.linalg.norm(np.ptp(uv[labels == label].reshape(-1, 2), axis=0)) for label in range(labels.max() + 1)
]
long_part = labels == np.argmax(lengths)
points = uv[long_part].reshape(-1, 2)
direction = np.linalg.eigh(np.cov(points.T))[1][:, -1]
projection = uv[long_part].mean(axis=1) @ direction
bands = np.digitize(projection, np.quantile(projection, [1 / 3, 2 / 3]))
indices = np.nonzero(long_part)[0]
for band in (0, 1, 2):
    section = indices[bands == band]
    _, pieces = np.unique(texture_quality.islands(uv[section], layout['xyz'][section]), return_inverse=True)
    labels[section] = labels.max() + 1 + pieces
# The two sides of an asymmetric branch can straddle a section. Rejoin a small fragment to its
# physically adjacent section before packing so a narrow sliver never becomes its own chart.
edges = {}
for face in indices:
    for i in range(3):
        edge = tuple(sorted((tuple(np.round(uv[face, i], 7)), tuple(np.round(uv[face, (i + 1) % 3], 7)))))
        edges.setdefault(edge, []).append(face)
for label in np.unique(labels[indices]):
    members = indices[labels[indices] == label]
    if len(members) >= 8:
        continue
    adjoining = Counter()
    for pair in edges.values():
        if len(pair) != 2:
            continue
        a, b = labels[pair]
        if a != b and label in (a, b):
            adjoining[b if a == label else a] += 1
    if adjoining:
        labels[members] = adjoining.most_common(1)[0][0]
_, labels = np.unique(labels, return_inverse=True)
src = dest.with_name(dest.stem + '_charts.npz')
packed = dest.with_name(dest.stem + '_packed.npz')
np.savez(src, uv=uv, island=labels)
kit = C.CREATURES / 'claude_shared'
subprocess.run(
    [
        kit / 'sparrow_venv/py/bin/python',
        '-I',
        kit / 'sparrow_pack.py',
        src,
        packed,
        '--size',
        '1024',
        '--seconds',
        '30',
        '--runs',
        '5',
        '--fill',
        '0.70',
    ],
    check=True,
)
result = np.load(packed)['uv']
lo, hi = result.min(axis=(0, 1)), result.max(axis=(0, 1))
# Preserve the square atlas gutters; a sub-five-percent affine correction uses spare strip width.
factor = np.minimum((1 - 4 / 1024) / (hi - lo), 1.05)
layout['uv'] = (result - lo) * factor + 2 / 1024
np.savez_compressed(dest, **layout)
subprocess.run(
    [
        sys.executable,
        C.KIT / 'tp_upload.py',
        dest,
        C.PROJECT / 'texturing' / (dest.stem + '_body_upload.glb'),
    ],
    check=True,
)
