"""dark_sheet.py <out.png> <rows: view,view;view> [height] [states]: states of dark_view side by side; states n,x,p,old and `d` = where the picture of x is below 32 (red) and below 16 (yellow)"""
import sys; import numpy as np; from PIL import Image, ImageDraw
sys.path.insert(0, __file__.rsplit('/', 1)[0]); import dark_view as D
N = dict(old='installed', n='before', x='after', p='parts', d='below 32 / 16')
B = dict(front=(720, 110, 1110, 760), quarter=(720, 110, 1110, 760), back=(720, 110, 1110, 760), side=(720, 110, 1110, 760), head=(640, 97, 1190, 700), headq=(640, 97, 1190, 700), heads=(640, 97, 1190, 700), feet=(600, 100, 1230, 765))
def cell(v, s, h):
    if v == 'd':
        i = np.asarray(D.im('x', s)).copy(); m = i.max(2); K, c, e = D.label(s.split('_')[0]); f = np.zeros(m.shape, bool); a = D.AREA; f[a[1]:a[3], a[0]:a[2]] = c >= 0; i[(m < 32) & f] = (255, 40, 40); i[(m < 16) & f] = (255, 255, 0); i = Image.fromarray(i)
    else: i = D.im(v, s)
    i = i.crop(B[s.split('_')[0]]); i = i.resize((round(i.width * h / i.height), h), Image.LANCZOS); ImageDraw.Draw(i).text((5, 4), N[v], fill=(255, 225, 120), font_size=18); return i
def sheet(out, rows, h=620, states='old,n,x'):
    R = []
    for r in rows.split(';'):
        c = [cell(v, s, h) for s in r.split(',') for v in states.split(',')]; o = Image.new('RGB', (sum(i.width + 4 for i in c), h)); x = 0
        for i in c: o.paste(i, (x, 0)); x += i.width + 4
        R.append(o)
    o = Image.new('RGB', (max(r.width for r in R), sum(r.height + 4 for r in R))); y = 0
    for r in R: o.paste(r, (0, y)); y += r.height + 4
    o.save(out); print(out, o.size)
if __name__ == '__main__': sheet(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 620, sys.argv[4] if len(sys.argv) > 4 else 'old,n,x')
