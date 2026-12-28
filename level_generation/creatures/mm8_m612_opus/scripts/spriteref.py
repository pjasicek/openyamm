"""work/repaint/sprite_body.png and sprite_head.png: the raw bitmaps, enlarged, for the painter"""
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; R = P / 'review/lead_native/raw'
def load(v): im = Image.open(R / f'm612sa{v}_a.png').convert('RGBA'); b = Image.new('RGBA', im.size, (45, 48, 54, 255)); b.alpha_composite(im); return b.convert('RGB').crop(im.getbbox())
def sheet(ims, h, f):
    ims = [i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in ims]; o = Image.new('RGB', (sum(i.width + 20 for i in ims), h), (45, 48, 54)); x = 0
    for i in ims: o.paste(i, (x, 0)); x += i.width + 20
    o.save(P / 'work/repaint' / f); print(f, o.size)
B = [load(v) for v in (0, 1, 2, 4)]; sheet(B, 900, 'sprite_body.png'); sheet([b.crop((int(b.width * a), 0, int(b.width * c), int(b.height * .36))) for b, a, c in zip(B, (.20, .15, .30, .20), (.80, .95, 1., .85))], 800, 'sprite_head.png')
