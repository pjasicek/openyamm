"""STOP A2 sheets from the pictures of stop_pics2.sh: native stand, game mesh and detailed mesh; heads of master, detailed mesh and game mesh; the walk beside the native frames; look limits."""
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; R, T, I = P / 'review', P / 'work/tmp', P / 'review/inputs'
def o(p): return Image.open(p).convert('RGB')
def row(im, w): return im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
def stack(ims, out):
    s = Image.new('RGB', (max(i.width for i in ims), sum(i.height for i in ims) + 8 * (len(ims) - 1)), (19, 22, 26)); y = 0
    for i in ims: s.paste(i, ((s.width - i.width) // 2, y)); y += i.height + 8
    s.save(R / out); print(R / out, s.size)
stack([row(o(I / 'stand.png'), 2600), row(o(T / 'native.png'), 2600), row(o(T / 'high.png'), 2600)], 'stopA2_native_vs_model.png')
stack([row(o(x), 2800) for x in (I / 'masters_head.png', T / 'head_high.png', T / 'head_low.png')], 'stopA2_heads.png'); w = o(T / 'walk.png'); q = [w.crop((0, round(i * w.height / 5), w.width, round((i + 1) * w.height / 5))) for i in range(5)]
stack([row(im, 2600) for i in (2, 4) for im in (o(I / f'walk{i}.png'), q[i])], 'stopA2_walk_side_back.png'); stack([row(im, 2600) for i in (0, 1, 3) for im in (o(I / f'walk{i}.png'), q[i])], 'stopA2_walk_other.png')
stack([row(o(T / 'look1.png'), 3000), row(o(T / 'look2.png'), 3000)], 'stopA2_look_limits.png')
