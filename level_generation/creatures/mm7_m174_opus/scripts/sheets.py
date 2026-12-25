"""STOP A sheets: raw sprite, painted master and our clay side by side. sheets.py turn|head|attack|cast (needs the pictures review.sh writes first)."""
import sys; from pathlib import Path; from PIL import Image, ImageDraw
P = Path(__file__).resolve().parents[1]; N = P.parent / 'mm7_m174/native'; M = P.parent / 'mm7_m174_claude/references_hd'; T = P / 'work/tmp'; R = P / 'review'; BG = (78, 86, 94)
def nat(n, s, w, h, foot=None, mirror=False, crop=None):
    i = Image.open(N / f'm174{n}.png').convert('RGBA'); i = i.crop(i.getbbox()); i = i.transpose(Image.FLIP_LEFT_RIGHT) if mirror else i; i = i.crop((max(0, top(i) - 34), 0, min(i.width, top(i) + 34), crop)) if crop else i; i = i.resize((round(i.width * s), round(i.height * s)), 0); o = Image.new('RGBA', (w, h), (*BG, 255)); o.alpha_composite(i.crop((max(0, (i.width - w) // 2), 0, min(i.width, (i.width + w) // 2), i.height)), (max(0, (w - i.width) // 2), max(0, (foot or h) - i.height))); return o.convert('RGB').point(lambda v: round(255 * (v / 255) ** .8))
def top(i): a = i.getchannel('A'); return [x for x in range(i.width) if a.getpixel((x, 0)) > 0][0]      # the middle ray marks the head
def fit(im, w, h): im = im.convert('RGB'); s = min(w / im.width, h / im.height); im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS); o = Image.new('RGB', (w, h), BG); o.paste(im, ((w - im.width) // 2, h - im.height)); return o
def sheet(rows, names, out):
    W = max(sum(i.width for i in r) for r in rows); o = Image.new('RGB', (W, sum(r[0].height + 24 for r in rows)), (38, 42, 48)); D = ImageDraw.Draw(o); y = 0
    for r, n in zip(rows, names):
        D.text((8, y + 6), n, fill=(255, 255, 255)); x = 0
        for i in r: o.paste(i, (x, y + 24)); x += i.width
        y += r[0].height + 24
    o.save(out); print('PICTURE', out, o.size)
cut = lambda f, w: (lambda im: [im.crop((k * w, 0, (k + 1) * w, im.height)) for k in range(im.width // w)])(Image.open(f).convert('RGB')); k = sys.argv[1]
if k == 'turn': s = 720 / 2.2 * .0101; sheet([[nat(n, s, 720, 720, 672) for n in ('sa0', 'sa1', 'sa2', 'sa3', 'sa4')], cut(T / 'turn.png', 720), [fit(Image.open(M / f'{n}.png'), 720, 720) for n in ('01_front', '00_three_quarter', '04_right', '02_back')]], ['raw sprite, same scale: front, three-quarter, side, three-quarter back, back', 'our game mesh in the standing pose, plain clay colours (no texture yet), same order', 'painted masters (their belt buckle, long hair and closed hard rim are not on the sprite)'], R / 'a_turnaround.png')
if k == 'head': im = Image.open(T / 'head4.png').convert('RGB'); s = 640 / .62 * .0101; sheet([[nat(n, s, 640, 640, crop=60) for n in ('sa0', 'sa1', 'sa2', 'sa4')], [im.crop((0, 0, im.width, 640))], [im.crop((0, 640, im.width, 1280))]], ['raw sprite heads: front, three-quarter, side, back', 'ours: front, three-quarter, side, back', 'ours close: front, three-quarter, side, from the eye of a victim (12 degrees from below)'], R / 'a_head.png')
if k in ('attack', 'cast'):
    L = 'abcdefg' if k == 'attack' else 'abcd'; p = 'a' if k == 'attack' else 'f'; s = 300 / 2.1 * .0101; im = Image.open(T / ('att.png' if k == 'attack' else 'cast.png')).convert('RGB'); rows = [[nat(f'{p}{c}0', s, 300, 300, 286) for c in L]]; nm = [f'raw sprite, {k}, front']
    if k == 'attack': rows.append([nat(f'{p}{c}2', s, 300, 300, 286) for c in L]); nm.append('raw sprite, side')
    for r in range(im.height // 300): rows.append([im.crop((0, r * 300, im.width, (r + 1) * 300))]); nm.append('ours, ' + (('front', 'his right side') if k == 'attack' else ('front', 'his left side', 'back'))[r] + (': the light leaves the palm at frame 18, 0.60 s' if k == 'attack' else ': the spell leaves at frame 24, 0.80 s'))
    if k == 'attack': t = Image.open(R / 'a_attack_today.png').convert('RGB'); rows.append([t]); nm.append('the clip in the game today, front and his right side')
    sheet(rows, nm, R / f'a_{k}.png')
