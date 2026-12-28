"""stopa2_pics.py [head hands figure close neck fixes]: pictures of STOP A2. Before = work/stopA_state (what the lead saw at STOP A), after = work/parts, export."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).parent)); WHAT = sys.argv[1:]; sys.argv = sys.argv[:1]
import json; import nb; from nb import *; import shot; from shot import view, small, hcat, vcat, save
from PIL import Image as I_
P2 = Path(__file__).resolve().parents[1]; O = P2 / 'review/claude/stopA2'; X_ = P2 / 'review/claude/fixes'; X_.mkdir(exist_ok=True); SA = P2 / 'work/stopA_state'
shot.COL |= {'Tunic': (.09, .21, .10), 'Gold': (.33, .17, .045), 'Lining': (.05, .08, .06), 'Blue': (.06, .10, .32), 'Nail': (.60, .36, .27), 'Skin': shot.COL['skin'], 'Wood': (.27, .11, .045), 'Belt': (.20, .20, .20)}
ON = ('Skin', 'Eye.L', 'Eye.R', 'Brows', 'Locks', 'Hair', 'Cap', 'Doublet', 'Robe', 'Collar', 'Binding', 'Belt', 'Loop', 'Buckle', 'Tail', 'Tab-1', 'Tab1', 'Purse', 'Flap', 'Latch', 'Stud', 'R_Boot', 'L_Boot', 'Club')
import re
def part_list(folder, low, names=ON):
    o = []
    for n in names:
        f = Path(folder) / f'{n}.npz'
        if not f.exists(): continue
        d = np.load(f, allow_pickle=True); k = 'l' if low and 'lv' in d.files and d['lv'].ndim == 2 and len(d['lv']) else ''; o.append((d[k + 'v'], d[k + 'f'], d[k + 'm']))
    return o
def hands_now(low, old=False):
    H = np.load(P2 / 'work/hands.npz'); o = []
    if old: S = np.load(P2 / 'work/astra_last/sculpt.npz'); return [(S[s + '_Palm_v'] * .001, S[s + '_Palm_f'], 'skin') for s in 'RL']
    return [(H[s + ('_lv' if low else '_v')] * .001, H[s + ('_lf' if low else '_f')], H[s + ('_lm' if low else '_m')]) for s in 'RL']
def body(old=False, low=False): return part_list(SA / 'parts' if old else P2 / 'work/parts', low, [n for n in ON if n != 'Club']) + hands_now(low, old)
def jpg(n, t, a): I_.fromarray(a).save(X_ / f'F{n}_{t}.jpg', quality=84); print(X_ / f'F{n}_{t}.jpg', a.shape[:2])
def pair(n, dirs, c, w, low=False, h=1200, k=2):
    for t, old in (('before', True), ('after', False)): ms = body(old, low); jpg(n, t, hcat([small(view(ms, d, center=c, wide=w, h=h, ao=8), k) for d in dirs]))
V5 = [(0, -1, .0), (-.7, -.72, .0), (-1, 0, 0), (-.7, .72, 0), (0, 1, 0)]
if 'figure' in WHAT:
    for low, nm in ((0, 'figure_five_views_detailed.png'), (1, 'figure_five_views_game_mesh.png')): ms = body(False, low); save(hcat([small(view(ms, d, box=(-.52, .52, -.02, 1.78), h=2000, ao=9)) for d in V5]), O / nm)
if 'close' in WHAT:
    R = []
    for low in (0, 1):
        ms = body(False, low); R.append(hcat([small(view(ms, d, center=c, wide=w, h=1300, ao=9)) for d, c, w in (((-.45, -1, .12), (-.10, -.12, .87), .52), ((-1, -.12, .08), (-.2, -.05, .87), .52), ((.8, -.8, .1), (.1, -.1, .9), .52), ((.15, 1, .1), (0, .05, .92), .60))]))
    save(vcat(R), O / 'belt_purse_loop_close.png'); R = []
    for low in (0, 1):
        ms = body(False, low); R.append(hcat([small(view(ms, d, center=(0, -.02, 1.46), wide=.44, h=1300, ao=9)) for d in ((0, -1, .12), (-.75, -.7, .2), (-1, 0, .15), (.1, 1, .25))]))
    save(vcat(R), O / 'neckline_close.png')
if 'hands' in WHAT:
    import motion; from motion import pos, I, X; import parts as pt
    H = np.load(P2 / 'work/hands.npz'); club0 = pt.B @ X(90).T + [42.5, 0, -55.22]
    def pose(s, low, grip, op):
        b = s + '_'; bk = H[b + 'b'].tolist(); k = 'l' if low else ''; v, w = H[b + k + 'v'], H[b + k + 'w']; jt = {j: (pos[j] - pos[b + 'Hand'], I) for j in [b + 'Hand', b + 'ForearmTwist', b + 'ForearmMid', b + 'ForearmRoll']}; motion.fingers(jt, b, grip, op)
        if s == 'L' and grip:                              # no clip grips with the left hand and the solved thumb is the right one's: take that pose mirrored
            S = np.diag([-1., 1, 1]); mir = max(np.abs(S @ pos[j] - pos['R_' + j[2:]]).max() for j in jt); print('left joints against mirrored right, mm', round(float(mir), 2))
            jr = {j: (pos[j] - pos['R_Hand'], I) for j in ['R_Hand', 'R_ForearmTwist', 'R_ForearmMid', 'R_ForearmRoll']}; motion.fingers(jr, 'R_', grip, op); jt = {'L_' + j[2:]: (S @ q, S @ m @ S) for j, (q, m) in jr.items()}
        M = np.array([np.column_stack([jt[j][1], jt[j][0] - jt[j][1] @ pos[j]]) for j in bk]); return np.einsum('vk,kab,vb->va', w, M, np.c_[v, np.ones(len(v))]) * .001, H[b + k + 'f'], H[b + k + 'm']
    from posedpics import NEW; mS = NEW.M('Standing')[0]; ib = NEW.g.acc(NEW.g.j['skins'][0]['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).copy(); from motion import C as Cx; ib[:, :3, 3] = ib[:, :3, 3] @ Cx.T * 1000; ib[:, :3, :3] = Cx @ ib[:, :3, :3] @ Cx.T; TS = mS @ ib
    def opened(s, low):                                    # the hand as he stands, seen in the wrist's own axes
        b = s + '_'; bk = H[b + 'b'].tolist(); k = 'l' if low else ''; v, w = H[b + k + 'v'], H[b + k + 'w']; M = np.array([TS[NEW.ids.index('B_' + j)][:3] for j in bk]); q = np.einsum('vk,kab,vb->va', w, M, np.c_[v, np.ones(len(v))]); h = mS[NEW.ids.index('B_' + b + 'Hand')]; return (q - h[:3, 3]) @ h[:3, :3] * .001, H[b + k + 'f'], H[b + k + 'm']
    R = []
    for s in 'RL':
        m_ = np.array([1, 1, 1] if s == 'R' else [-1, 1, 1])
        for grip, op in ((0, 1), (1, 0)):
            for low in (0, 1):
                hd = pose(s, low, 1, 0) if grip else opened(s, low); ms = [hd] + ([(club0 * m_ * .001, pt.D if s == 'R' else pt.D[:, ::-1], 'Wood')] if grip else []); R.append(hcat([small(view(ms, np.array(d) * m_, center=np.array((.012, 0, -.05)) * m_, wide=.25, h=900, ao=9)) for d in ((1, 0, .05), (.7, -.7, .2), (.6, .6, .3), (-1, 0, .05), (0, 1, .1))]))
    save(vcat(R[:4]), O / 'hand_right_open_and_grip.png'); save(vcat(R[4:]), O / 'hand_left_open_and_grip.png')
    S = np.load(P2 / 'work/astra_last/sculpt.npz')
if 'fixes' in WHAT:
    pair(23, [(0, -1, .02), (-.6, -.8, .02)], (0, -.10, 1.585), .22, h=1100); pair(34, [(-.25, -1, .05)], (0, -.13, 1.557), .10, h=1200)
print('pics done')
