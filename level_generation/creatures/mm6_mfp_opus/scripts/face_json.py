"""This character's face numbers, read off references_head/front.png and left.png -> face.json. Starts from m464's generic face.json and work/from.json (face_from.py)."""
import json, math
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; G = json.loads((P / '../mm8_m464_opus/scripts/face.json').resolve().read_text()); fr = json.loads((P / 'work/from.json').read_text()); S = G; SH = 5.8          # pixels: the nose tip of the base lies 5.8 lower in the frame than the master's
S['z0'] = round(fr['z0'] + SH * S['k'], 5)
TO = {'upper lid': [[487, 443.5], [492.5, 438.5], [500, 433.5], [510, 429], [522, 426.3], [535, 426], [548, 428.3], [560, 434.5], [571, 444.5], [582, 455]],
 'lower lid': [[487.5, 446], [494, 450.5], [503, 455], [514, 458.6], [527, 460.6], [541, 460.4], [556, 458.8], [570, 457.4], [581.5, 457.2]],
 'crease': [[474, 434.5], [485, 425], [499, 416.5], [514, 412.4], [530, 411], [546, 412.6], [561, 418], [575, 429], [587, 443]],
 'brow': [[446, 395], [492, 377], [560, 384], [606, 398]],
 'mouth top': [[561, 663], [573, 655.5], [588, 645.5], [603, 636], [615, 630.6], [624, 629.4], [640, 634.5]],
 'stomion': [[562, 663.8], [574, 663.2], [588, 662], [603, 660.6], [616, 660], [628, 661.2], [640, 662.6]],
 'mouth low': [[563, 665], [574, 674], [588, 686], [603, 694.5], [619, 700], [640, 701.8]]}
W = []
for n, c in enumerate(G['wrap']):
    f = fr['frm'][str(n)]
    if any(not math.isfinite(x) for p in f for x in p): continue
    f = [[x, round(y + SH, 1)] for x, y in f]; c = dict(c); t = TO.get(c.get('name'))
    if c.get('name') == 'under lid': t = [[498, 474], [538, 481], [579, 471]]
    c['from'], c['to'] = f, t or f; W.append(c)
POINT = {(588.5, 570.7): (587.5, 570), (605.5, 590.8): (606, 588), (640, 600.3): (640, 592.5), (640, 567.6): (640, 560)}
for c in W:
    if len(c['from']) == 1:
        x, y = c['from'][0]
        for a, b in POINT.items():
            if abs(x - a[0]) + abs(y - a[1]) < .6: c['to'] = [list(b)]
S['wrap'] = W; S['eye']['move'] = [2.0, 0, 0]; S['eye']['r'] = 1.05
S['globe'] = {'hw': 105, 'py': 443, 'front': 28.6, 'r': [15.6, 14.0, 14.0], 'iris': [107.5, 442, 20.0, 8.0]}
S['lidfold'] = [[[478, 436], [489, 427.5], [502, 420.5], [516, 416.6], [530, 415.4], [545, 417], [559, 422], [572, 432]], 27.2]
S['profile'] = [[380, 17.0], [402, 18.0], [424, 19.4], [442, 19.0], [460, 16.9], [480, 13.4], [500, 10], [520, 6.3], [540, 1.5], [556, 0], [567, .6], [576, 2.2], [585, 6.4], [594, 12.0], [603, 12.9], [612, 12.5], [621, 11.4], [630, 9.8], [638, 9.5], [647, 10.2], [656, 12.2], [662, 13.6], [674, 11.9], [683, 11.6], [692, 12.4], [701, 15.4], [710, 17.9], [719, 19.0], [732, 18.6], [746, 17.4], [760, 17.4], [772, 18.6], [781, 20.2], [790, 23]]
up = lambda y: y - 12 * float(np.interp(y, [470, 556], [1, 0])); dd = lambda y: float(np.interp(y, [470, 540, 610, 720], [2.6, 1.7, 1.2, 1.6]))
S['socket'] = [[a, round(up(b), 1), round(c + 1.2 - (.03 * (b - 390) if a <= 70 and b > 390 else 0), 1)] for a, b, c in G['socket']]
S['depth'] = [[a, round(up(b), 1), round(c + dd(b), 1)] for a, b, c in G['depth']]; S['hold'] = [[a, b - 12 if b < 470 else b] for a, b in G['hold']]
S['lips'] = [[round(a * 78 / 76, 1), round(b - 5, 1), round(c + (0 if a < 20 else .9 if a < 40 else 1.8 if a < 60 else 2.6), 1)] for a, b, c in G['lips']]
S['soften'] = [[105, 235, 670, 785, 55, 150, 70], [150, 188, 406, 458, 20, 60, 30], [0, 110, 318, 378, 0, 60, 60], [0, 40, 372, 412, 0, 40, 20], [50, 155, 468, 505, 14, 50, 25], [40, 240, 790, 860, 30, 150, 60]]
S['push'] = [[545, 396, [16, 14, 6], .8], [640, 465, [5, 9, 14], .8], [640, 556, [9, 10, 8], .8, [0, -.5, -1]], [470, 535, [18, 20, 10], 2.6], [500, 628, [22, 20, 18], -.7]]      # full brow, straight nose, high cheekbones, the hollow under them
S['push2'] = [[612, 550, [6, 9, 9], -.8, [1, 0, 0]], [592, 576, [6, 9, 6], -.5, [1, 0, 0]]]
S['crease'] = [G['crease'][0], G['crease'][1], {'pts': [[572, 654], [587, 644], [603, 634.5], [615, 628.5], [625, 628], [640, 632.5]], 'w': 2.0, 'depth': -.42}, {'pts': [[580, 681], [600, 695], [620, 702], [640, 704]], 'w': 2.6, 'depth': -.36}]
S['jaw'] = [[560, 0], [600, .015], [640, .035], [680, .06], [710, .075], [735, .10], [760, .13], [785, .16], [805, .16], [840, .06], [870, 0]]          # a longer oval than the master's
S['ear'] = {'rot': 4, 'wide': .95, 'tall': 1.0, 'shift': [-3, 0, 0], 'out': .8}; S['nail'] = 1.2; S['fringe'] = []; S['skull'] = [.005, .075, 1.10, .002]
(P / 'scripts/face.json').write_text(json.dumps(S, separators=(',', ':')).replace('},{', '},\n{'))
