"""Report pictures for STOP A: masters above, high clay and game mesh below. Writes review/stopA_*.png."""
from pathlib import Path
from PIL import Image
P = Path(__file__).resolve().parents[1]; R = P / 'review'; H = P / 'references_hd'
def row(ims, h): ims = [i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in ims]; return ims
def cells(f, n): i = Image.open(f).convert('RGB'); w = i.width // n; return [i.crop((k * w, 0, (k + 1) * w, i.height)) for k in range(n)]
def flat(f): i = Image.open(f).convert('RGBA'); b = Image.new('RGBA', i.size, (77, 82, 89, 255)); b.alpha_composite(i); return b.convert('RGB')
def sheet(rows, out):
    cols = max(map(len, rows)); w = max(i.width for r in rows for i in r); im = Image.new('RGB', (w * cols, sum(max(i.height for i in r) for r in rows)), (77, 82, 89)); y = 0
    for r in rows:
        for k, i in enumerate(r): im.paste(i, (k * w + (w - i.width) // 2, y))
        y += max(i.height for i in r)
    im.save(R / out); print(R / out, im.size)
def body(f): return [i.crop((round(i.width * .10), 0, round(i.width * .90), i.height)) for i in cells(f, 4)]
sheet([row([flat(H / f) for f in ('01_front.png', '03_left.png', '02_back.png', '00_three_quarter.png')], 900), row(body(R / 'high_body.png'), 900), row(cells(R / 'st_stand.png', 4), 900)], 'stopA_turnaround.png')
F = P / 'references_head'; sheet([row([flat(F / f) for f in ('00_front.png', '01_three_quarter_v2.png', '02_profile.png', '03_back.png')], 700), row(cells(R / 'high_head.png', 4), 700), row(cells(R / 'low_head.png', 4), 700)], 'stopA_head.png')
# round two: the game mesh in its stance under the native views, same size and directions (st_native.png: strip.py Standing:front,q1,right,q3,back:1 zoom=1.9,1.5,.92)
N_ = Image.open(R / 'inputs/native_zoom_a.png').convert('RGB'); G_ = Image.open(R / 'st_native.png').convert('RGB'); h_ = 982 / 1.76      # native pixels per metre: he stands 982 high there
s_ = h_ * 1.9 / G_.height; G_ = G_.resize((round(G_.width * s_), round(G_.height * s_)), Image.LANCZOS); cw = G_.width // 5; im = Image.new('RGB', (cw * 5, 1025 + G_.height), (77, 82, 89))
for k in range(5): im.paste(N_.crop((k * 650, 0, (k + 1) * 650, 1025)), (k * cw + (cw - 650) // 2, 0))
im.paste(G_, (0, 1025)); im.save(R / 'stopA2_native.png'); print(R / 'stopA2_native.png', im.size)
