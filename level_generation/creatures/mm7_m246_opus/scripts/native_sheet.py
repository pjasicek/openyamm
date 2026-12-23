"""Native m246 sprites on grey: standing views, tiers, and the action frames (front and side)."""
from pathlib import Path
from PIL import Image
import numpy as np
P = Path(__file__).resolve().parents[1]; N = P.parent / 'mm7_m246/native'; (P / 'review/inputs').mkdir(parents=True, exist_ok=True)
def spr(n):
    im = Image.open(N / f'{n}.png'); print(im.mode, end=' ') if n.endswith('sa0') else None
    a = np.array(im.convert('RGBA')); m = a[..., 3] > 0
    if m.all(): m = np.any(a[..., :3] != a[0, 0, :3], axis=-1)
    ys, xs = np.where(m); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; m = m[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    return Image.fromarray(np.where(m[..., None], a[..., :3], (90, 94, 100)).astype('u1'))
def sheet(tag, names, k, cols):
    im = [spr(n) for n in names]; im = [x.resize((x.width * k, x.height * k), Image.LANCZOS) for x in im]; W = max(x.width for x in im) + 8; H = max(x.height for x in im) + 8
    o = Image.new('RGB', (W * cols, H * ((len(im) + cols - 1) // cols)), (90, 94, 100))
    for i, x in enumerate(im): o.paste(x, ((i % cols) * W + (W - x.width) // 2, (i // cols) * H + H - x.height))
    o.save(P / f'review/inputs/native_{tag}.png'); print(tag, o.size)
al = sorted(p.stem for p in N.glob('*.png'))
sheet('stand', [f'm246aa{v}' for v in range(5)] , 4, 5)
sheet('attack0', [n for n in al if n[4] in 'as' and n.endswith('0')], 3, 5)
sheet('attack2', [n for n in al if n[4] in 'af' and n.endswith('2')], 3, 7)
sheet('rest0', [n for n in al if n[4] in 'dfwnx' and n.endswith('0')], 2, 9)
