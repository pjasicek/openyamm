#!/bin/bash
# Textured four-view strips of set-piece GLBs (tools/look.py in lane P's heavy gate), stitched outside Blender:
#   tools/look.sh <glb> [<glb> ...]   ->  output/kore/P/previews/look_<name>.png
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
out=/home/pjasicek/github/OpenYAMM/output/kore/P/previews
"$here/tools/p_heavy.sh" 4 /snap/bin/blender -b --factory-startup --python "$here/tools/look.py" -- "$@" 2>&1 | grep -E "^LOOK|Error|Traceback" || true
python3 - "$out" "$@" <<'PY'
import os, sys
from PIL import Image
out = sys.argv[1]
for p in sys.argv[2:]:
    name = os.path.splitext(os.path.basename(p))[0]
    frames = [os.path.join(out, f'_look_{name}_{t}.png') for t in ('front_l', 'front_r', 'side', 'back')]
    frames = [f for f in frames if os.path.exists(f)]
    if not frames:
        continue
    ims = [Image.open(f).convert('RGB') for f in frames]
    strip = Image.new('RGB', (sum(i.width for i in ims), ims[0].height))
    x = 0
    for im in ims:
        strip.paste(im, (x, 0)); x += im.width
    strip.save(os.path.join(out, f'look_{name}.png'))
    for f in frames:
        os.remove(f)
    print('strip', os.path.join(out, f'look_{name}.png'))
PY
