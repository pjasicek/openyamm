#!/bin/bash
# fit_free.sh <character row> <free layer dir> <work dir> [--head-rows N]
# The free doll into the bench masks: conform.py fit, smooth-poses, the hands keep the free outline (min with it),
# the head keeps the free head's outline above --head-rows (default 112), elbow seam rounded (round_region.py).
set -e
ROW=$1; FREE=$2; W=$3; HEAD=${5:-112}
PY=${PY:-python}
"$PY" conform.py fit "$ROW" "$FREE" "$W/1_fit" > /dev/null
"$PY" conform.py smooth-poses "$ROW" "$W/1_fit" "$W/2_sm" > /dev/null
"$PY" - "$W" "$FREE" "$HEAD" <<'PYEOF'
import sys
from pathlib import Path
import numpy as np
from PIL import Image
w, free, head_rows = Path(sys.argv[1]), Path(sys.argv[2]), int(sys.argv[3])
out = w / '3_min'
out.mkdir(exist_ok=True)
for f in sorted((w / '2_sm').glob('*.png')):
    a = np.asarray(Image.open(f).convert('RGBA')).copy()
    fr = np.asarray(Image.open(free / f.name).convert('RGBA'))
    if fr.shape[0] == a.shape[0] + 24:
        fr = fr[24:]
    if not f.stem.endswith('bod'):
        al = np.minimum(a[..., 3], fr[..., 3])
    else:
        ease = np.clip((head_rows - np.arange(a.shape[0])) / 6, 0, 1)[:, None]
        al = np.minimum(a[..., 3], fr[..., 3] * ease + 255 * (1 - ease)).astype(np.uint8)
    a[..., 3] = al
    a[al == 0] = 0
    Image.fromarray(a, 'RGBA').save(out / f.name)
PYEOF
