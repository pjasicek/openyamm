"""Boards of STOP B beside the native bitmaps: boards.py jobs -> work/tmp/a8.json for close.sh (the eight corrections of STOP A on the painted model, and the look into openings); boards.py join -> review/claude/stop_b/*.png from the pictures of stop_b_jobs.py, a8.json and the game runs."""
import json, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
P = Path(__file__).resolve().parents[2]; T = P / 'work/tmp'; O = P / 'review/claude/stop_b'; sys.path[:0] = [str(P / 'scripts')]
g = str(P / 'work/ready_b3/mm8_m632.glb'); B = [[str(P / 'work/ready_b3/mm8_m632_crossbow_astra.glb'), 'Crossbow']]; AZ = (0, -45, -90, -135, 180); o = lambda n: str(T / f'a8_{n}.png'); FT = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 20)
if sys.argv[1] == 'jobs':
    J = lambda clip, t, shots: dict(glb=g, attach=B, clip=clip, **({'times': t} if isinstance(t, list) else {'t': t}), shots=shots); s = 640
    json.dump([J('Standing', 0, [[o('1a'), [0, 0, 1.0], 0, 0, .75, 0, s], [o('1b'), [0, 0, 1.0], -45, 0, .75, 0, s], [o('1c'), [0, 0, 1.0], -90, 0, .75, 0, s], [o('1d'), [0, 0, 1.0], 180, 0, .75, 0, s], [o('2a'), [0, 0, .5], 0, 0, .62, 0, s], [o('2b'), [0, 0, .5], -45, 0, .62, 0, s], [o('2c'), [0, 0, .5], -90, 0, .62, 0, s], [o('2d'), [0, 0, .5], 180, 0, .62, 0, s],
                                   [o('3a'), [.08, -.2, .78], 20, 0, .22, .7, s], [o('3b'), [0, .2, .5], 180, 0, .22, .7, s], [o('3c'), [.17, -.1, .35], 20, 5, .22, .7, s], [o('4a'), [0, -.1, 1.05], 0, 0, .34, 1, s], [o('4b'), [0, -.1, 1.05], 0, -32, .34, 1, s], [o('4c'), [0, -.1, 1.05], 50, -20, .34, 1, s],
                                   [o('6a'), [0, 0, .2], 0, 0, .72, 0, s], [o('6b'), [0, 0, .2], -45, 0, .72, 0, s], [o('6c'), [0, 0, .2], -90, 0, .72, 0, s], [o('6d'), [0, 0, .2], 180, 0, .72, 0, s], [o('7a'), [-.28, 0, 1.05], -90, 5, .42, 1, s], [o('7a2'), [.28, 0, 1.05], 90, 5, .42, 1, s], [o('7b'), [-.3, -.1, .68], -40, 5, .3, 1, s],
                                   [o('8a'), [.28, 0, .92], 90, -35, .4, 1, s], [o('8b'), [-.28, 0, .92], -90, -35, .4, 1, s], [o('8c'), [0, 0, .5], 20, -60, .7, 1.2, s], [o('8d'), [0, 0, .5], 180, -45, .7, 1.2, s]]),
               J('Attack', [1.05, 1.067, 1.083, 1.1, 1.117, 1.133, 1.15, 1.2, 1.25, 1.3], [[o('5_#'), [0, 0, 1.0], 0, 0, .95, 3, 420]]), J('Attack', 1.083, [[o('7c1'), [-.0, -.45, 1.05], 60, 0, .5, 1, s], [o('7c2'), [-.0, -.45, 1.05], 0, 0, .5, 1, s]]),
               J('Attack', .9, [[o('8e'), 'B_L_UpperArm', 60, -30, .5, 1, s], [o('8f'), 'B_R_UpperArm', -70, -30, .5, 1, s]]), J('Running', .18, [[o('7d1'), 'B_L_UpperArm', 90, 0, .45, 1, s], [o('7d2'), 'B_L_UpperArm', 30, 10, .45, 1, s]]), J('Running', .52, [[o('7d3'), 'B_L_UpperArm', 90, 0, .45, 1, s], [o('7d4'), 'B_L_UpperArm', 140, 10, .45, 1, s]]),
               J('Dead', 0, [[o('7e1'), 'B_R_UpperArm', -90, 10, .5, 1, s], [o('7e2'), 'B_R_UpperArm', -50, 40, .5, 1, s], [o('9a'), [0, .5, .15], 90, 35, 2.0, 3, 900], [o('9b'), [0, .5, .15], -90, 20, 2.0, 3, 900], [o('9c'), [0, .5, .15], 0, 25, 2.0, 3, 900], [o('9d'), [0, .5, .15], 180, 40, 2.0, 3, 900]])], open(T / 'a8.json', 'w'))
    sys.exit()
import native
def sp(i, z0, z1, h, key='sa', tier=0, w=None, u=0):
    """native frame, heights z0..z1 metres over the floor, scaled to h pixels; u = middle of the crop, metres from the bitmap's middle"""
    s = native.sprite(f'{key}{i}', tier); K = 166 / 1.4006; b = Image.new('RGB', (400, 260), (110, 113, 116)); b.paste(s, (200 - s.width // 2, 240 - s.height), s); wd = (w or z1 - z0) * K; x = 200 + u * K; return b.crop((round(x - wd / 2), round(240 - z1 * K), round(x + wd / 2), round(240 - z0 * K))).resize((round(h * wd / ((z1 - z0) * K)), h), Image.NEAREST)
im = lambda n, h=None: (lambda x: x.resize((round(x.width * h / x.height), h), Image.LANCZOS) if h else x)(Image.open(T / f'{n}.png').convert('RGB'))
def board(name, rows, labels=()):
    W = max(sum(i.width + 4 for i in r) for r in rows); H = sum(max(i.height for i in r) + 4 for r in rows); w = Image.new('RGB', (W, H), (25, 27, 29)); D = ImageDraw.Draw(w); y = 0
    for k, r in enumerate(rows):
        x = 0
        for i in r: w.paste(i, (x, y)); x += i.width + 4
        if k < len(labels) and labels[k]: tw = D.textlength(labels[k], font=FT); D.rectangle((0, y, tw + 12, y + 28), fill=(0, 0, 0)); D.text((6, y + 3), labels[k], font=FT, fill=(255, 225, 120))
        y += max(i.height for i in r) + 4
    w.save(O / f'{name}.png'); print(name, w.size)
want = sys.argv[2:]; do = lambda n: not want or n in want; bw = 400
if do('heads'): board('head_eight_sides', [[im(f'sb_head{i}', 620) for i in range(4)], [im(f'sb_head{i}', 620) for i in range(4, 8)]], ['front, then 45 degrees further to his left each time'])
if do('five'):
    f = lambda n: [im(f'sb_{n}{i}', 620) for i in range(5)]; board('body_five_views', [[sp(i, -.1, 1.5, 620) for i in range(5)], f('body')], ['native bitmap', 'candidate, same height']); board('body_accepted_models', [f('body'), f('dwa1'), f('m406'), f('mfp')], ['candidate', 'accepted mm6_dwa1', 'accepted mm7_m406', 'accepted mm6_mfp'])
if do('materials'):
    m = ['skin', 'steel', 'hair', 'leather', 'hide', 'cloth', 'boot', 'bracer', 'mail', 'wood']; blank = Image.new('RGB', (480, 480), (60, 63, 66)); r = lambda q: im(('sb_m406_' if q == 'mail' else 'sb_dwa1_') + q, 480) if q != 'wood' else blank
    for k, part in enumerate((m[:5], m[5:])): board(f'materials_1m_{k + 1}', [[im(f'sb_m_{q}', 480) for q in part], [r(q) for q in part]], ['candidate from 1 m: ' + ', '.join(part), 'accepted mm6_dwa1, same place and lens' + (' (mail: mm7_m406; no wood on either)' if k else '')])
if do('looks'): board('three_looks', [[x for j, k in enumerate('abc') for x in (sp(0, -.05, 1.5, 700, tier=j), im(f'sb_look_{k}0', 700))], [x for j, k in enumerate('abc') for x in (sp(4, -.05, 1.5, 700, tier=j), im(f'sb_look_{k}1', 700))]], ['looks 175, 176, 177, each beside its own bitmap'])
if do('eight'):
    H = 520; a = lambda *n: [im(f'a8_{x}', H) for x in n]
    board('stop_a_points_1_4', [[sp(0, .625, 1.375, H), sp(1, .625, 1.375, H), sp(2, .625, 1.375, H)] + a('1a', '1b', '1c', '1d'), [sp(0, .19, .81, H, u=.05), sp(1, .19, .81, H, u=.05), sp(4, .19, .81, H)] + a('2a', '2b', '2c', '2d'), [sp(0, .60, .95, H, u=.15), sp(4, .3, .65, H), sp(0, .2, .4, H, u=-.03)] + a('3a', '3b', '3c'), [sp(0, .88, 1.22, H), sp(1, .88, 1.22, H, u=.1)] + a('4a', '4b', '4c')], ['1 shoulder plates', '2 front of the skirt', '3 mail and boot tops', '4 chin'])
    board('stop_a_points_5_7', [[im(f'a8_5_{i:03d}', 380) for i in range(10)], [sp(0, -.16, .56, H), sp(1, -.16, .56, H), sp(2, -.16, .56, H)] + a('6a', '6b', '6c', '6d'), a('7a', '7a2', '7b', '7c1', '7c2', '7d1', '7d2'), a('7d3', '7d4', '7e1', '7e2', '8a', '8b', '8c'), a('8d', '8e', '8f', '9a', '9b', '9c', '9d')], ["5 left hand after the shot, victim's eye, 1.05 to 1.30 s", '6 boots', '7 spikes, butt, fingers after the release, left sleeve in the run', 'left sleeve in the run, right sleeve of the corpse, openings from below', 'openings from below and in the aim; the corpse'])
if do('game'):
    I = P / 'review/ingame'; g_ = lambda r, f='01-close', c=None: (lambda x: x.crop(c) if c else x)(Image.open(I / r / f'{f}.png').convert('RGB')); c = (250, 200, 1400, 760)
    board('game_day_shade_dungeon', [[g_(r + s, c=c) for r in a_] for s, a_ in (('', ('sprite', 'group', 'old')), )] + [[g_(r, c=c) for r in ('sprite' + s, s, 'old' + s)] for s in ('shade', 'dungeon')], ['by day: original sprite, candidate, installed model', 'in the shade', 'in a dungeon'])
    board('game_dungeon_brightened', [[g_(r, c=c).point(lambda v: min(255, int(255 * (v / 255) ** .55))) for r in ('spritedungeon', 'dungeon', 'olddungeon')]], ['dungeon, brightened for the eye only: original sprite, candidate, installed model'])
    F_ = [*[f'shot_{i:02d}' for i in range(1, 9)], *[f'hit_{i:02d}' for i in range(1, 4)], *[f'death_{i:02d}' for i in range(1, 5)], 'corpse_01']; x = [g_('fight', f, (540, 270, 1140, 720)) for f in F_]; board('game_shot_hit_death', [x[i:i + 4] for i in range(0, 16, 4)], ['the shot from the player\'s eyes, then the hit, the death and the corpse'])
