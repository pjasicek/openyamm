"""This character's face numbers, read off references_head/front.png and left.png -> face.json. Starts from m464's generic face.json and work/from.json (face_from.py)."""
import json, math
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; G = json.loads((P / '../mm8_m464_opus/scripts/face.json').resolve().read_text()); fr = json.loads((P / 'work/from.json').read_text()); S = G; SH = -9.          # pixels: the base's features lie 9 lower in the frame than the master's
S['z0'] = round(fr['z0'] + SH * .291e-3, 5)
S['k'] = .291e-3
TO = {'upper lid': [[485, 445], [492, 441.5], [500, 438], [510, 434.4], [522, 432.4], [535, 432.0], [548, 433.6], [560, 437.4], [571, 443.5], [583, 453.5]],
 'lower lid': [[486, 446.5], [495, 450.5], [504, 454], [515, 456.6], [528, 457.8], [541, 458], [556, 457.6], [570, 457], [582.5, 456]],
 'crease': [[475, 435], [485, 427], [499, 420], [514, 416.4], [530, 415.4], [546, 416.8], [561, 421.5], [575, 431], [588, 443.5]],
 'brow': [[449, 393], [495, 384], [560, 386], [603, 392]],
 'mouth top': [[561, 668.2], [573, 660.8], [588, 651.5], [603, 644.5], [615, 640.6], [625, 640], [640, 643]],
 'stomion': [[562, 669.0], [574, 666.2], [589, 663.6], [604, 661.8], [617, 661.4], [628, 662], [640, 663]],
 'mouth low': [[563, 670.6], [574, 676.5], [588, 683.5], [603, 690.5], [619, 694.5], [640, 695.5]]}
W = []
for n, c in enumerate(G['wrap']):
    f = fr['frm'][str(n)]
    if any(not math.isfinite(x) for p in f for x in p): continue
    f = [[x, round(y + SH, 1)] for x, y in f]; c = dict(c); t = TO.get(c.get('name'))
    if c.get('name') == 'under lid': t = [[498, 474], [538, 481], [579, 471]]
    c['from'], c['to'] = f, t or f; W.append(c)
POINT = {(588.2, 566.1): (587, 571), (605.6, 587): (606, 589), (640, 595.4): (640, 594), (640, 552.9): (640, 556)}
for c in W:
    if len(c['from']) == 1:
        x, y = c['from'][0]
        for a, b in POINT.items():
            if abs(x - a[0]) + abs(y - a[1]) < .6: c['to'] = [list(b)]
S['wrap'] = W; S['eye']['move'] = [2.0, 0, 0]; S['eye']['r'] = 1.05
S['globe'] = {'hw': 105, 'py': 443, 'front': 28.6, 'r': [15.6, 14.0, 14.0], 'iris': [105.5, 443, 20.0, 7.6]}
S['lidfold'] = [[[478, 437], [489, 430], [502, 424], [516, 420.4], [530, 419.4], [545, 420.8], [559, 425], [572, 433.5]], 27.2]
S['profile'] = [[367, 16.6], [385, 16.0], [402, 16.8], [420, 18.6], [440, 19.0], [460, 16.4], [480, 12.8], [500, 8.8], [520, 4.4], [540, -.2], [556, -2.2], [567, -1.2], [576, 1.6], [585, 7.2], [594, 13.4], [603, 15.2], [612, 15.6], [621, 15.4], [630, 14.8], [640, 14.3], [649, 14.7], [656, 15.7], [662, 16.8], [672, 15.8], [681, 15.4], [690, 15.8], [699, 17.2], [710, 19.0], [719, 20.0], [728, 19.8], [746, 18.0], [760, 17.4], [772, 18.2], [781, 20.0], [790, 23.0]]      # a stronger straight nose, flat closed lips behind the line from nose to chin
up = lambda y: y - 12 * float(np.interp(y, [470, 556], [1, 0])); dd = lambda y: float(np.interp(y, [470, 540, 610, 720], [2.6, 1.7, 1.2, 1.6]))
S['socket'] = [[a, round(up(b), 1), round(c + 1.2 - (.03 * (b - 390) if a <= 70 and b > 390 else 0), 1)] for a, b, c in G['socket']]
TURN = lambda a, b: float(np.interp(a, [60, 90, 120, 150, 180], [0, .3, -.6, .6, 2.0]) * np.interp(b, [470, 500, 560, 600], [0, 1, 1, .4]) + np.interp(a, [60, 90, 120, 150, 180], [.3, 1.2, 2.4, 3.0, 3.2]) * np.interp(b, [570, 620, 700], [0, 1, .8]))      # cheekbones forward, the cheeks below them turn back sooner
S['depth'] = [[a, round(up(b), 1), round(c + dd(b) + TURN(a, b), 1)] for a, b, c in G['depth']]; S['hold'] = [[a, b - 12 if b < 470 else b] for a, b in G['hold']]
_pr = np.array(S['profile']); _mid = lambda y: float(np.interp(y, [610, 631, 641, 650, 671, 681, 692, 709], [14.0, 9.1, 9.3, 10.5, 11.1, 10.8, 11.7, 16.0])); S['lips'] = [[round(a * 77 / 76, 1), round(b - 5, 1), round(c - _mid(b - 5) + float(np.interp(b - 5, *_pr.T)) + float(np.interp(a, [15, 40, 80], [0, .7, 1.4])), 1)] for a, b, c in G['lips']]      # set against the profile line, no groove in the middle
S['soften'] = [[105, 235, 670, 785, 55, 150, 70], [150, 188, 406, 458, 20, 60, 30], [0, 110, 318, 378, 0, 60, 60], [0, 40, 372, 412, 0, 40, 20], [50, 155, 468, 505, 14, 50, 25], [40, 240, 790, 860, 30, 150, 60]]
S['push'] = [[545, 396, [16, 14, 6], .8], [640, 465, [5, 9, 14], .8], [640, 556, [9, 10, 8], .8, [0, -.5, -1]], [486, 528, [18, 20, 11], 4.6]]      # full brow, straight nose, high cheekbones, the hollow under them
S['push2'] = [[612, 550, [6, 9, 9], -.8, [1, 0, 0]], [592, 576, [6, 9, 6], -.5, [1, 0, 0]]]
S['crease'] = [G['crease'][0], G['crease'][1], {'pts': [[572, 654], [587, 644], [603, 634.5], [615, 628.5], [625, 628], [640, 632.5]], 'w': 2.0, 'depth': -.12}, {'pts': [[580, 681], [600, 695], [620, 702], [640, 704]], 'w': 2.6, 'depth': -.36}]
S['jaw'] = [[540, 0], [600, .012], [640, .018], [680, .020], [710, .028], [735, .045], [760, .070], [785, .095], [805, .095], [840, .04], [870, 0]]          # a long oval
S['ear'] = {'rot': 4, 'wide': .95, 'tall': 1.0, 'shift': [-3, 0, 0], 'out': .8}; S['nail'] = 1.2; S['fringe'] = []; S['skull'] = [.005, .075, 1.10, .002]
(P / 'scripts/face.json').write_text(json.dumps(S, separators=(',', ':')).replace('},{', '},\n{'))
