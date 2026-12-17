"""Stick figures of a source clip (humanoid set, turned to face +Z) beside the retargeted EBORA clip, front and side,
at evenly spaced times: the retarget check. Args: <source glb> <source clip> <target glb> <target clip> <out png>"""
import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import numpy as np
from PIL import Image, ImageDraw
from glb_pose import Glb, Model

SG, SC, TG, TC, OUT = sys.argv[1:6]
Q = np.array([[-1, 0, 0], [0, 1, 0], [0, 0, -1.]])
CH_S = [('B_Pelvis', 'B_Spine'), ('B_Spine', 'B_Spine1'), ('B_Spine1', 'B_Spine2'), ('B_Spine2', 'B_Neck'), ('B_Neck', 'B_Head')]
CH_T = [('Bip01 Pelvis', 'Bip01 Spine'), ('Bip01 Spine', 'Bip01 Spine1'), ('Bip01 Spine1', 'Bip01 Spine2'),
        ('Bip01 Spine2', 'Bip01 Spine3'), ('Bip01 Spine3', 'Bip01 Neck'), ('Bip01 Neck', 'Bip01 Head')]
for s, t in (('R', 'L'), ('L', 'R')):
    col = 'red' if s == 'R' else 'blue'
    CH_S += [(f'B_{s}_Clavicle', f'B_{s}_UpperArm', col), (f'B_{s}_UpperArm', f'B_{s}_Forearm', col),
             (f'B_{s}_Forearm', f'B_{s}_Hand', col), (f'B_{s}_Hand', f'B_{s}_Finger2', col),
             (f'B_Pelvis', f'B_{s}_Thigh'), (f'B_{s}_Thigh', f'B_{s}_Calf', col), (f'B_{s}_Calf', f'B_{s}_Foot', col),
             (f'B_{s}_Foot', f'B_{s}_Toe0', col)]
    CH_T += [(f'Bip01 {t} Clavicle', f'Bip01 {t} UpperArm', col), (f'Bip01 {t} UpperArm', f'Bip01 {t} Forearm', col),
             (f'Bip01 {t} Forearm', f'Bip01 {t} Hand', col), (f'Bip01 {t} Hand', f'Bip01 {t} Finger2', col),
             ('Bip01 Pelvis', f'Bip01 {t} Thigh'), (f'Bip01 {t} Thigh', f'Bip01 {t} Calf', col),
             (f'Bip01 {t} Calf', f'Bip01 {t} Foot', col), (f'Bip01 {t} Foot', f'Bip01 {t} Toe0', col)]


def frames(path, clip, chains, turn):
    g = Glb(path); m = Model(g); N = {n.get('name'): i for i, n in enumerate(g.json['nodes'])}
    ts = m.clip_times(clip); out = []
    for t in np.linspace(ts[0], ts[-1], 8):
        W = m.world(m.sample(clip, t)); segs = []
        for c in chains:
            a, b = c[0], c[1]
            if a not in N or b not in N: continue
            pa, pb = W[N[a]][:3, 3], W[N[b]][:3, 3]
            if turn: pa, pb = Q @ pa, Q @ pb
            segs.append((pa, pb, c[2] if len(c) > 2 else 'black'))
        out.append(segs)
    allp = np.array([p for f in out for s in f for p in s[:2]])
    lo = allp[:, 1].min(); hi = allp[:, 1].max()
    return out, lo, hi


S, slo, shi = frames(SG, SC, CH_S, True)
T, tlo, thi = frames(TG, TC, CH_T, False)
cell = 180; img = Image.new('RGB', (cell * 8, cell * 4), 'white'); d = ImageDraw.Draw(img)
for row, (F, lo, hi) in enumerate(((S, slo, shi), (T, tlo, thi))):
    k = cell * 0.85 / (hi - lo)
    for view in (0, 1):                       # 0 front (x right... camera at +Z looking -Z: x to the left), 1 side
        for i, segs in enumerate(F):
            ox = i * cell + cell / 2; oy = (row * 2 + view) * cell + cell * 0.93
            for pa, pb, col in segs:
                h = (lambda p: (ox - p[0] * k, oy - (p[1] - lo) * k)) if view == 0 else (lambda p: (ox + p[2] * k, oy - (p[1] - lo) * k))
                d.line([h(pa), h(pb)], fill=col, width=2)
d.text((4, 4), f'source {SC} (front, side)', fill='black'); d.text((4, cell * 2 + 4), f'EBORA {TC}', fill='black')
img.save(OUT)
