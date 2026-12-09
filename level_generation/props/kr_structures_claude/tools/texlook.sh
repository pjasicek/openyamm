#!/bin/bash
# Textured four-view strip of structure GLBs in one scene (tools/texlook.py in lane P's heavy gate):
#   tools/texlook.sh <glb> [<glb> ...] [--below]  ->  output/kore/P/previews/texlook_<first name>.png
set -euo pipefail
here="$(cd "$(dirname "$0")/.." && pwd)"
out=/home/pjasicek/github/OpenYAMM/output/kore/P/previews
"$here/tools/p_heavy.sh" 4 /snap/bin/blender -b --factory-startup --python "$here/tools/texlook.py" -- "$@" 2>&1 | grep -E "^TEXLOOK|Error|Traceback|line [0-9]" || true
first=""
for a in "$@"; do [[ "$a" == *.glb ]] && { first=$(basename "$a" .glb); break; }; done
python3 - "$out" "$first" <<'PY'
import os, sys, glob
from PIL import Image
out, name = sys.argv[1], sys.argv[2]
frames = [os.path.join(out, f'_tl_{name}_{t}.png') for t in ('front_l', 'front_r', 'side', 'back', 'below')]
frames = [f for f in frames if os.path.exists(f)]
ims = [Image.open(f).convert('RGB') for f in frames]
strip = Image.new('RGB', (sum(i.width for i in ims), ims[0].height))
x = 0
for im in ims:
    strip.paste(im, (x, 0)); x += im.width
strip.save(os.path.join(out, f'texlook_{name}.png'))
for f in frames:
    os.remove(f)
print('strip', os.path.join(out, f'texlook_{name}.png'))
PY
