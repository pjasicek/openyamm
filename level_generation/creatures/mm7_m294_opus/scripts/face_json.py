"""This character's face numbers, read off references_head/front.png and left.png -> face.json. Starts from the generic face.json and work/from.json (face_from.py)."""
import json, math
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; G = json.loads((P / '../mm8_m464_opus/scripts/face.json').resolve().read_text()); fr = json.loads((P / 'work/from.json').read_text()); S = G
S['z0'] = round(fr['z0'], 5); q = lambda *a: [[round(400 + x / 3, 1), round(280 + y / 3, 1)] for x, y in a]      # points measured on a crop at three times
TO = {'upper lid': q((285, 530), (298, 511), (322, 499), (362, 492), (410, 489), (455, 494), (493, 508), (528, 533), (560, 563)),
 'lower lid': q((286, 536), (305, 553), (340, 569), (385, 577), (430, 578), (478, 571), (520, 564), (558, 566)),
 'crease': q((246, 486), (292, 459), (352, 443), (415, 441), (470, 449), (515, 468), (548, 496), (577, 530)),
 'brow': [[464, 393], [503, 384], [562, 393], [607, 404]],
 'mouth top': [[573.5, 669.5], [583, 661.5], [598, 652.0], [614, 643.5], [625.5, 638.2], [632.5, 638.6], [640, 643.6]],      # a small mouth: narrower than the master's, corners level, a clear bow
 'stomion': [[574, 669.8], [586, 668.6], [602, 666.8], [618, 665.2], [630, 665.6], [640, 667.4]],
 'mouth low': [[575, 671.0], [586, 678.5], [602, 688.5], [618, 695.5], [630, 698.0], [640, 698.6]]}
FIX = {27: None}; W = []
for n, c in enumerate(G['wrap']):
    f = fr['frm'][str(n)] if str(n) in fr['frm'] else fr['frm'][n]
    if any(not math.isfinite(x) for p in f for x in p): continue
    c = dict(c); a, b = c['from'], c['to']; c['from'] = f; c['to'] = TO.get(c.get('name')) or [[round(x[0] + (z[0] - y[0]), 1), round(x[1] + (z[1] - y[1]), 1)] for x, y, z in zip(f, a, b)] if c.get('name') in TO or c.get('name') == 'under lid' else f; W.append(c)
NOSE = {(590, 572): (591, 578), (607, 592): (609, 589), (640, 600): (640, 596.5), (640, 556): (640, 556)}
for c, g in zip([c for c in W], [g for g in G['wrap'] if tuple(g['from'][0]) not in ((430, 600), (440, 660))]):
    t = NOSE.get(tuple(g['to'][0])) if len(g['from']) == 1 else None
for c in W:
    if len(c['from']) == 1:
        x, y = c['from'][0]
        for a, b in (((593.2, 572.9), (588, 577)), ((608.3, 594.1), (606, 591)), ((640, 601.8), (640, 597)), ((640, 554.6), (640, 556))):
            if abs(x - a[0]) + abs(y - a[1]) < .5: c['to'] = [list(b)]
S['wrap'] = W; S['eye']['move'] = [3., 0, 0]; S['eye']['r'] = 1.08
S['globe'] = {'hw': 99, 'py': 455, 'front': 27.6, 'r': [15.6, 14.0, 14.0], 'iris': [103, 453.5, 18.0, 6.6]}
S['lidfold'] = [q((248, 494), (292, 466), (352, 450), (415, 447), (470, 455), (513, 474), (545, 503)), 27.2]
S['profile'] = [[380, 12.6], [410, 13.2], [440, 15.4], [470, 14.6], [500, 10.6], [530, 4.8], [556, 0], [568, .4], [578, 2.4], [597, 11.2], [612, 12.1], [626, 11.3], [638, 9.9], [646, 9.8], [655, 10.8], [667, 13.4], [677, 11.6], [688, 11.2], [698, 12.6], [708, 15.2], [720, 16.6], [738, 16.8], [756, 15.6], [776, 16.6], [789, 19]]
yl = lambda y: float(np.interp(y, [600, 636.5, 665.5, 706, 730], [598, 643, 667, 701.5, 728])); S['lips'] = [[a, round(yl(b), 1), c] for a, b, c in G['lips']]
S['soften'] = S['soften'] + [[0, 110, 330, 392, 0, 60, 60], [0, 40, 385, 425, 0, 40, 25]]; S['nail'] = 1.5; S['fringe'] = []; S['ear'] = {'rot': 6, 'wide': .95, 'tall': 1.05, 'shift': [-3, 0, -2], 'out': .72}
S['jaw'] = [[600, 0], [640, .005], [680, .045], [710, .06], [735, .11], [760, .18], [785, .235], [805, .24], [840, .12], [870, 0]]          # high cheekbones, then narrow to a small chin
for a in S['socket']:                                            # the inner brow is not pulled down into a frown
    if a[0] == 50 and a[1] >= 390: a[2] = round(a[2] - (a[1] - 380) * .040, 1)
    if a[0] == 70 and a[1] >= 390: a[2] = round(a[2] - (a[1] - 380) * .038, 1)
S['push'] = [[478, 540, [18, 20, 10], 2.4] if q_[:2] == [478, 545] else q_ for q_ in S['push']] + [[505, 625, [16, 20, 13], -1.6]]      # cheekbone, and the hollow under it
S['crease'][2]['pts'] = [[582, 659], [597, 649.5], [613, 641], [625, 636], [632, 636.5], [640, 641]]; S['crease'][3]['pts'] = [[586, 681], [602, 691], [620, 698], [640, 701]]
for c in S['crease']: c['depth'] = round(c['depth'] * (.45 if c['w'] < 3 else 1), 2)
S['lips'] = [[round(640 - np.interp(640 - a, [563, 640], [573.5, 640]), 1) if b > 630 else a, b, c] for a, b, c in S['lips']]; S['globe']['iris'] = [102, 451, 18.0, 5.0]
(P / 'scripts/face.json').write_text(json.dumps(S, separators=(',', ':')).replace('},{', '},\n{'))
