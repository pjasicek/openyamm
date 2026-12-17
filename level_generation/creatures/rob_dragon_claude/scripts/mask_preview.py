"""rob_dragon T2R (lane B3): channel shares and a side-by-side preview of carried region masks (RGBA: R ch0, G ch1,
B ch2, A ch3 shown as yellow) at 512 px. Usage: mask_preview.py <out png> <mask png> [...]"""
import sys

import numpy as np
from PIL import Image

tiles = []
for path in sys.argv[2:]:
    m = np.asarray(Image.open(path).convert('RGBA'), np.float32) / 255
    print(path.rsplit('/', 1)[-1], 'channel shares > 0.5:', [f'{(m[..., c] > 0.5).mean():.1%}' for c in range(4)])
    rgb = np.zeros(m.shape[:2] + (3,), np.float32)
    rgb[..., 0] = m[..., 0] * 0.5 + m[..., 3]
    rgb[..., 1] = m[..., 1] * 0.5 + m[..., 3]
    rgb[..., 2] = m[..., 2]
    tiles.append(Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8)).resize((512, 512), Image.LANCZOS))
sheet = Image.new('RGB', (512 * len(tiles), 512))
for i, t in enumerate(tiles):
    sheet.paste(t, (512 * i, 0))
sheet.save(sys.argv[1])
print('WROTE', sys.argv[1])
