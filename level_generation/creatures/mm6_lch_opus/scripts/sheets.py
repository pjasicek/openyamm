"""Review sheets for STOP A from the sculpt (high) and the game mesh (low): sheets.py -> review/A_*.png"""
import sys, subprocess, math
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from concurrent.futures import ThreadPoolExecutor
P = Path(__file__).resolve().parents[1]; R = P / 'review'; W = P / 'work'; M = np.array([-1., 1, 1]); d = {}; ns = []
for s in 'LR':
    z = np.load(W / f'k_sleeve.{s}.npz')
    for n in map(str, z['names']): m = f'{n}.{"l" if s == "L" else "r"}'; ns.append(m); d[m + '_v'] = z[n + '_v'] * (1 if s == 'L' else M); d[m + '_f'] = z[n + '_f'] if s == 'L' else z[n + '_f'][:, ::-1]
g = np.load(W / 'rig.npz'); pn = [str(x) for x in g['parts']]
for s in 'LR': k = g['part'][g['f'][:, 0]] == pn.index('Eye.' + s); n = 'Eye.' + s.lower(); ns.append(n); d[n + '_v'] = g['v']; d[n + '_f'] = np.c_[g['f'][k], -np.ones(k.sum(), int)]
np.savez(W / 's_extra.npz', names=np.array(ns), **d); H = 's_arm.npz,s_leg.npz,s_hand.npz,s_neck.npz,s_skull.npz,s_crown.npz,s_cuirass.npz,s_wing.npz,s_bracer.npz,s_belt.npz,s_boot.npz,k_loin.npz,s_extra.npz'
lo = {}; ln = []                                          # the game mesh in its rest pose, both sides
for i, n in enumerate(pn): k = g['part'][g['f'][:, 0]] == i; m = n.replace('.L', '.l').replace('.R', '.r'); ln.append(m); lo[m + '_v'] = g['v']; lo[m + '_f'] = np.c_[g['f'][k], -np.ones(k.sum(), int)]
np.savez(W / 's_game.npz', names=np.array(ln), **lo)
def clay(out, files, *a): subprocess.run([sys.executable, str(P / 'scripts/clay.py'), str(R / out), files, *a], check=True, stdout=subprocess.DEVNULL)
J = [('A_high.png', H, 'views=front,left,back,tq', 'at=0,0,1.0', 'size=2.15', 'res=900'), ('A_game.png', 's_game.npz', 'views=front,left,back,tq', 'at=0,0,1.0', 'size=2.15', 'res=900'),
     ('A_head_high.png', H, 'views=front,tq,left', 'at=0,-.01,1.73', 'size=.46', 'res=900'), ('A_head_game.png', 's_game.npz', 'views=front,tq,left', 'at=0,-.01,1.73', 'size=.46', 'res=900'),
     ('A_hand_high.png', H, 'views=60/10,-70/10,0/60', 'at=.57,-.05,.92', 'size=.30', 'res=640'), ('A_hand_game.png', 's_game.npz', 'views=60/10,-70/10,0/60', 'at=.57,-.05,.92', 'size=.30', 'res=640'), ('A_handr_game.png', 's_game.npz', 'views=-60/10,70/10,0/60', 'at=-.57,-.05,.92', 'size=.30', 'res=640')]
with ThreadPoolExecutor(4) as ex: list(ex.map(lambda j: clay(*j), J))
ms = [Image.open(P / f'references_hd/{n}.png').convert('RGB') for n in ('01_front', '03_left', '02_back', '00_three_quarter')]; h = 900; row = []
for m in ms: a = np.array(m.resize((round(m.width * h / m.height), h))); w = a.shape[1]; a = a[:, max(0, (w - h) // 2):][:, :h]; row.append(np.pad(a, ((0, 0), ((h - a.shape[1]) // 2, h - a.shape[1] - (h - a.shape[1]) // 2), (0, 0)), mode='edge'))
Image.fromarray(np.concatenate([np.concatenate(row, 1), np.array(Image.open(R / 'A_high.png')), np.array(Image.open(R / 'A_game.png'))])).save(R / 'A_turnaround.png')
ms = [Image.open(P / f'references_hd/{n}.png').convert('RGB').resize((900, 900)) for n in ('06_head_front', '07_head_three_quarter', '08_head_left')]; Image.fromarray(np.concatenate([np.concatenate([np.array(m) for m in ms], 1), np.array(Image.open(R / 'A_head_high.png')), np.array(Image.open(R / 'A_head_game.png'))])).save(R / 'A_head.png')
Image.fromarray(np.concatenate([np.array(Image.open(R / f'A_{n}.png')) for n in ('hand_high', 'hand_game', 'handr_game')])).save(R / 'A_hands.png'); print('SHEETS ok')
