"""Native m218 sprites enlarged: stand per view, then every action frame per view. python3 native_sheet.py"""
from pathlib import Path
from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]
N = P.parent/'mm7_m218/native'
BG = (92, 98, 106)


def sheet(names, out, k, cols, box=None):
    ims = []
    for n in names:
        im = Image.open(N/f'm218{n}.png').convert('RGBA')
        b = box or im.getbbox()
        c = im.crop(b)
        c = c.resize((c.width*k, c.height*k), Image.LANCZOS)
        o = Image.new('RGB', c.size, BG); o.paste(c, (0, 0), c)
        ImageDraw.Draw(o).text((4, 4), n, fill=(255, 255, 0)); ims.append(o)
    w = max(i.width for i in ims); h = max(i.height for i in ims); r = (len(ims)+cols-1)//cols
    s = Image.new('RGB', (cols*w, r*h), BG)
    for i, im in enumerate(ims):
        s.paste(im, (i % cols*w+(w-im.width)//2, i//cols*h+h-im.height))
    s.save(P/f'review/inputs/{out}.png'); print(out, s.size)


sheet([f'sa{v}' for v in range(5)], 'native_stand', 5, 5)
for v in (0, 1, 2, 4):
    sheet([f'a{f}{v}' for f in 'abcdefg'], f'native_attack{v}', 3, 4)
sheet([f'w{f}2' for f in 'abcdefgh'], 'native_walk2', 3, 4)
sheet([f'w{f}0' for f in 'abcdefgh'], 'native_walk0', 3, 4)
sheet(['fa0', 'fb0', 'fc0', 'fd0'], 'native_fidget', 4, 4)
sheet([f'n{f}0' for f in 'abcdef']+['da0', 'db0', 'dc0', 'dd0', 'xa0'], 'native_death', 3, 4)
sheet([f'n{f}2' for f in 'abcdef'], 'native_hit2', 3, 3)
for v in (0, 2, 4):
    im = Image.open(N/f'm218sa{v}.png'); b = im.getbbox()
    sheet([f'sa{v}'], f'native_head{v}', 14, 1, (b[0]-2, b[1], b[2]+2, b[1]+70))
