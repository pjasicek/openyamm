"""STOP B2: boards_b2.py jobs -> work/tmp/b2.json (candidate) and b2old.json (same shots of the STOP B candidate in work/tmp/final) for close.sh; boards_b2.py join -> review/claude/stop_b2/*.png and review/claude/fixes/F40..F45"""
import json, sys
import numpy as np
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[2]; T = P / 'work/tmp'; O = P / 'review/claude/stop_b2'; X = P / 'review/claude/fixes'; O.mkdir(exist_ok=True); sys.path[:0] = [str(P / 'scripts')]; FT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 22)
AZ = (0, -45, -90, -135, 180); CL = (('Attack', .6), ('Death', .8), ('Dead', 0)); LOOK = (('L1', 90, 10), ('L2', 70, -45), ('R1', -90, 10), ('R2', -70, -45)); HAND = ((0, 5), (-50, 5), (90, 5), (180, 5))
def jobs(d, k):
    b = dict(glb=str(d / 'mm8_m632.glb'), attach=[[str(d / 'mm8_m632_crossbow_astra.glb'), 'Crossbow']]); o = lambda n: str(T / f'{k}_{n}.png')
    return [dict(b, clip='Standing', t=0, shots=[[o('face'), [0, -.06, 1.17], 0, 4, .42, 1., 1000]] + [[o(f'body{i}'), [0, 0, .70], az, 0, 1.6, 0, 1200] for i, az in enumerate(AZ)] + [[o(f'hand{i}'), 'B_L_Finger20', az, el, .26, 1., 640] for i, (az, el) in enumerate(HAND)] + [[o(f'skirt{i}'), [0, 0, .5], az, 0, .55, 0, 800] for i, az in enumerate((0, -45, 45))]),
            dict(b, clip='Standing', t=0, alpha=True, shots=[[o('lip'), [0, -.2, 1.03], 0, 0, .12, 1, 800], [o('lip1'), [0, -.2, 1.03], 10, 0, .12, 1, 800]]), dict(b, clip='Attack', t=.8, shots=[[o('aim0'), 'B_Head', 0, 5, .7, 1.2, 800], [o('aim1'), 'B_Head', -90, 20, .7, 1.2, 800], [o('aim2'), 'B_Head', 180, 20, .7, 1.2, 800]])] + [dict(b, clip=c, t=t, shots=[[o(f'sl_{c}_{n}'), f'B_{n[0]}_UpperArm', az, el, .5, 1.2, 640] for n, az, el in LOOK]) for c, t in CL]
if sys.argv[1] == 'jobs': json.dump(jobs(P / 'ready', 'b2'), open(T / 'b2.json', 'w')); json.dump(jobs(T / 'final/ready', 'b1'), open(T / 'b2old.json', 'w')); sys.exit()
import native
def im(n, h=None):
    x = Image.open(T / f'{n}.png'); x = Image.alpha_composite(Image.new('RGBA', x.size, (255, 0, 200, 255)), x) if x.mode == 'RGBA' else x; x = x.convert('RGB'); return x.resize((round(x.width * h / x.height), h), Image.LANCZOS) if h else x
def sp(key, z0, z1, h, tier=0, w=None, u=0): s = native.sprite(key, tier); K = 166 / 1.4006; b = Image.new('RGB', (400, 260), (110, 113, 116)); b.paste(s, (200 - s.width // 2, 240 - s.height), s); wd = (w or z1 - z0) * K; x = 200 + u * K; return b.crop((round(x - wd / 2), round(240 - z1 * K), round(x + wd / 2), round(240 - z0 * K))).resize((round(h * wd / ((z1 - z0) * K)), h), Image.NEAREST)
def board(f, rows, labels=(), d=O):
    W = max(sum(i.width + 4 for i in r) for r in rows); w = Image.new('RGB', (W, sum(max(i.height for i in r) + 4 for r in rows)), (25, 27, 29)); D = ImageDraw.Draw(w); y = 0
    for k, r in enumerate(rows):
        x = 0
        for i in r: w.paste(i, (x, y)); x += i.width + 4
        if k < len(labels) and labels[k]: D.rectangle((0, y, D.textlength(labels[k], font=FT) + 12, y + 30), fill=(0, 0, 0)); D.text((6, y + 3), labels[k], font=FT, fill=(255, 225, 120))
        y += max(i.height for i in r) + 4
    w.save(d / f); print(f, w.size)
board('face_front_1m.png', [[im('b2_face'), im('b2_lip', 1000)]], ['front from 1 m; right: the mouth, level, magenta behind it would show through any slit'])
ov = [Image.open(T / f'ov_{k}.png').convert('RGB') for k in ('sa', 'aa')]
board('body_five_views.png', [[sp(f'sa{i}', -.1, 1.5, 620) for i in range(5)], [im(f'b2_body{i}', 620) for i in range(5)]], ['native bitmap', 'candidate, same height']); board('trunk_overlay.png', [[o] for o in ov], ['standing: front, back, right side; yellow = trunk of the candidate, cyan = whole candidate, ticks 10 mm', 'first frame of the walk (aa0, aa4, aa2) under the same standing outline'])
board('three_looks.png', [[x for j, k in enumerate('abc') for x in (sp('sa0', -.05, 1.5, 640, tier=j), im(f'sb_look_{k}0', 640))], [x for j, k in enumerate('abc') for x in (sp('sa4', -.05, 1.5, 640, tier=j), im(f'sb_look_{k}1', 640))]], ['looks 175, 176, 177, each beside its own bitmap'])
board('sleeves.png', [[im(f'b2_sl_{c}_{n}', 480) for n, *_ in LOOK] for c, _ in CL], ['Attack 0.60 s: left from the side and from below, right from the side and from below', 'Death 0.80 s', 'corpse'])
board('left_hand.png', [[im(f'b2_hand{i}', 560) for i in range(4)], [sp('sa0', .42, .75, 560, u=.48), sp('sa1', .42, .75, 560, u=.44), sp('sa2', .42, .75, 560, u=.25), sp('sa4', .42, .75, 560, u=-.48)]], ['front, half right, from his left, back', 'native: front, half right, right side, back'])
board('skirt_front.png', [[sp('sa0', .27, .72, 760, u=.13), im('b2_skirt0', 760), sp('sa1', .27, .72, 760, u=.12), im('b2_skirt1', 760)]], ['native and candidate, front and half right'])
I = P / 'review/ingame'; g = lambda r: Image.open(I / r / '01-close.png').convert('RGB').crop((250, 200, 1400, 760)); board('game_day.png', [[g('sprite'), g('group')]], ['by day: original sprite, candidate'])
for f, n, h in (('F40_lip', ('lip', 'lip1'), 640), ('F41_sleeves', ('sl_Attack_L2', 'sl_Attack_R2', 'sl_Death_R1', 'sl_Dead_R1'), 480), ('F42_trunk', ('body0', 'body4'), 800), ('F43_skirt_point', ('skirt0', 'skirt1'), 640), ('F44_fist', ('hand0', 'hand1', 'hand2'), 520), ('F45_spikes', ('aim0', 'aim1', 'aim2'), 600)): board(f + '.png', [[im(f'b1_{x}', h) for x in n], [im(f'b2_{x}', h) for x in n]], ['before', 'after'], X)
