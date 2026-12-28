"""stopa.py: puts the STOP A sheets together from work/film, work/native and review/lead_native -> review/stopA/."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[1]; F, N, L, O = P / 'work/film', P / 'work/native', P / 'review/lead_native', P / 'review/stopA'; O.mkdir(parents=True, exist_ok=True); ft = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22); BG = (60, 63, 68)
op = lambda f: Image.open(f).convert('RGB')
def sheet(name, rows, w=None):
    w = w or max(i.width for _, i in rows); rows = [(t, i if i.width <= w else i.resize((w, round(i.height * w / i.width)), Image.LANCZOS)) for t, i in rows]; h = sum(i.height + 34 for _, i in rows); im = Image.new('RGB', (w, h), BG); d = ImageDraw.Draw(im); y = 0
    for t, i in rows: d.text((8, y + 4), t, fill=(255, 255, 255), font=ft); im.paste(i, (0, y + 34)); y += i.height + 34
    im.save(O / name); print(O / name, im.size)
def row(ims, h=None):
    ims = [i if h is None else i.resize((round(i.width * h / i.height), h), Image.LANCZOS) for i in ims]; r = Image.new('RGB', (sum(i.width for i in ims) + 6 * (len(ims) - 1), max(i.height for i in ims)), BG); x = 0
    for i in ims: r.paste(i, (x, 0)); x += i.width + 6
    return r
def sprites(frames, cw, ch, k, ground):
    r = Image.new('RGB', (cw * len(frames), ch), (110, 110, 110))
    for j, f in enumerate(frames): i = Image.open(N / f'{f}.png').convert('RGBA'); i = i.resize((round(i.width * k), round(i.height * k)), Image.NEAREST); r.paste(i, (j * cw + (cw - i.width) // 2, ch - ground - i.height), i)
    return r
lo = op(F / 'sa_lo.png'); cw, ch = lo.width // 5, lo.height; k = ch / 1.9 * .00955
sheet('1_body.png', [('native sprite, equal scale', sprites(['sa0', 'sa1', 'sa2', 'sa3', 'sa4'], cw, ch, k, round(.09 / 1.9 * ch))), ('game mesh, 11,806 triangles, Standing', lo), ('installed model', op(F / 'sa_old.png')), ('detailed mesh, rest pose', op(F / 'sa_hi.png'))])
sheet('2_head.png', [('game mesh at 1 m: front, three-quarter, right, left, back, above', op(F / 'sa_head.png')), ('installed model, same camera', op(F / 'sa_head_old.png')), ('native', op(L / 'head.png')), ('masters', op(L / 'masters.png'))], 1920)
sheet('3_hands_feet.png', [('grip from four sides, free hand from four sides', op(F / 'sa_grip.png')), ('boots, elbow, knees', op(F / 'sa_feet.png'))])
sheet('4_blow_victim.png', [('from the eyes of the victim, frames 0 6 10 13 15 17 18 19 / 20 21 22 23 (hit) 24 25 27 32', op(F / 'sa_blow.png')), ('installed model', op(F / 'sa_blow_old.png'))])
for n, vs in (('Attack', '0 40 270'), ('Death', '0 35 270'), ('Walking', '270 0'), ('Running', '270 0'), ('Sprint', '270 0'), ('Hit', '35 270'), ('Fidget', '0 35'), ('Standing', '0 270')): sheet(f'4_{n}.png', [(f'{n}, view {v}', op(F / f'{n}_{v}.png')) for v in vs.split()])
sheet('5_stand_vs_sprite.png', [('sprite, game mesh, outline of the sprite over the mesh', op(P / 'review/inputs/stand_cmp.png')), ])
sheet('5_look.png', [('look: 0,0  45,0  -45,0  45,-12  -45,-12 / 45,25  -45,25  0,25  0,-12  45,-16', op(F / 'look.png'))])
