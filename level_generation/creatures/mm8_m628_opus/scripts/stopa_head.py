"""review/stopA/2_head_1m.png: head in six views: sprite, masters, installed, detailed and game mesh. 1_small_150px.png: the figure 150 px high beside the sprite. 5_look_corners.png"""
from native_sheets import *
from PIL import ImageFont
A = P / 'review/stopA'; FT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20); W = 520; BG = (105, 107, 112); PXM = 1.2 / 140.87076500163997; k = PXM / .62 * W
S = Image.new('RGB', (6 * W, 5 * (W + 6)), (20, 20, 20)); d = ImageDraw.Draw(S)
for i, v in enumerate((0, 1, 2, None, 4, None)):               # sprite crop round the head: 0.62 m at 1.55 m height
    if v is None: continue
    a = load(f'm628sa{v}'); im = Image.fromarray(a); cx = {0: 131, 1: 131, 2: 131, 4: 134}[v]; h = 1.55 / PXM; r = .31 / PXM; c = im.crop((round(cx - r), round(256 - h - r), round(cx + r), round(256 - h + r))).resize((W, W), 0); S.paste(BG, (i * W, 0, (i + 1) * W, W)); S.paste(c, (i * W, 0), c)
M = P.parent / 'mm8_m628/references_head'
for i, n in enumerate(('01_front', '00_three_quarter', '04_right', '03_left', '02_back')):
    f = M / f'{n}.png'
    if f.exists(): im = Image.open(f).convert('RGB'); im.thumbnail((W, W)); S.paste(im, (i * W + (W - im.width) // 2, W + 6))
for r, n in ((2, 'h_o'), (3, 'h_h'), (4, 'h_l')): S.paste(Image.open(P / f'work/tmp/{n}.png').convert('RGB'), (0, r * (W + 6)))
for r, t in enumerate(('sprite', 'masters (they invent things)', 'installed model', 'new, detailed mesh', 'new, game mesh')): d.text((8, r * (W + 6) + 6), t, (255, 255, 0), font=FT)
S.save(A / '2_head_1m.png'); print(S.size)
G = Image.open(P / 'work/tmp/small.png').convert('RGB'); C = 640; z = 1.0; H = 200; out = Image.new('RGB', (4 * 190 * 2, H * 2 * 2), BG)      # hood top 1.70 m = 150 px: 1 m = 88 px
s = 150 / 1.70
for i, (row, v) in enumerate(((0, 0), (1, 1), (2, 2), (3, 4))):
    kk = s * PXM; im = Image.fromarray(load(f'm628sa{v}')); im = im.resize((round(256 * kk), round(256 * kk)), 1); out.paste(im, (i * 190 + 95 - im.width // 2, H - 8 - im.height), im)
    c = G.crop((0, row * C, C, (row + 1) * C)); q = s * 1.92 / C; c = c.resize((round(C * q), round(C * q)), 1); out.paste(c.crop((max(0, c.width // 2 - 92), 0, c.width // 2 + 92, c.height)), (i * 190 + 3, 2 * H - c.height - 2))
out = out.crop((0, 0, 760, 400)); D = ImageDraw.Draw(out); D.text((4, 2), 'sprite and new model, 150 px high (flat colours, no paint yet)', (255, 255, 0)); out.save(A / '1_small_150px.png'); print(out.size)
a = [Image.open(P / f'work/film/look/{n}.png').convert('RGB') for n in ('front/Look_0', 'quarter/Look_35')]; o = Image.new('RGB', (a[0].width, sum(x.height for x in a))); y = 0
for x in a: o.paste(x, (0, y)); y += x.height
o.save(A / '5_look_corners.png')
