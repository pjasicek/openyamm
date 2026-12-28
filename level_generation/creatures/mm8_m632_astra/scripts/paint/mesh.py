"""The game mesh for all paint steps: body and crossbow as one list of triangles in bind space, metres, z up, front = -y (the same turn as in the export). Sets Head, Body, Bow; material of every piece."""
import sys
from pathlib import Path
S = Path(__file__).resolve().parents[1]; sys.path[:0] = [str(S), str(S / 'claude')]
import numpy as np
from pose import V, F, N, bn, bow, bf, J, W, bind, par, pose, skin_pose, tr, lengths
P = S.parent; U = P / 'work/uv2'; M = np.array([.001, -.001, .001])
from rast import vnorm
v = np.vstack([V, bow]) * M; f = np.vstack([F, bf + len(V)])[:, ::-1]; name = np.r_[N, bn][f[:, 0]].astype(str); n = np.vstack([vnorm(V * M, F[:, ::-1]), vnorm(bow * M, bf[:, ::-1])])
HEAD = 'Nostril Skin Eye Iris Pupil BrowL BrowR MoustacheL MoustacheR Beard Strand Tip HairCap Plait Tie Tail Helm Rim Comb Guard Boss Socket Horn'.split(); BOW = 'Stock Butt Limb Nock Rail Ferrule'.split()
SET = np.where(np.isin(name, HEAD), 'Head', np.where(np.isin(name, BOW), 'Bow', 'Body')); assert set(HEAD + BOW) <= set(name)
MAT = {'Skin': 'skin', 'ArmR': 'skin', 'ArmL': 'skin', 'LegR': 'skin', 'LegL': 'skin', 'PalmR': 'skin', 'PalmL': 'skin', 'Eye': 'eye', 'Iris': 'iris', 'Pupil': 'pupil', 'Tie': 'gold', 'Helm': 'steel', 'Rim': 'steel', 'Comb': 'steel', 'Guard': 'steel', 'Boss': 'gold', 'Socket': 'steel', 'Horn': 'horn', 'Spike': 'horn', 'Bark': 'hide', 'Yoke': 'hide', 'Hauberk': 'mail', 'Scales': 'mail', 'MailCuff': 'mail',
       'Belt': 'leather', 'Pin': 'leather', 'Buckle': 'leather', 'Ring': 'ring', 'BeltStud': 'ring', 'Apron': 'linen', 'LiningL': 'linen', 'Mantle': 'violet', 'Sleeve': 'violet', 'LiningR': 'violet', 'BracerR': 'bracer', 'BracerL': 'bracer', 'RimR': 'silver', 'RimL': 'silver', 'StudR': 'iron', 'StudL': 'iron', 'BootR': 'boot', 'BootL': 'boot', 'String': 'cord', 'Quarrel': 'shaft', 'Point': 'iron', 'Flight': 'linen', 'Stock': 'wood', 'Butt': 'wood', 'Limb': 'yew', 'Nock': 'gold', 'Rail': 'gold', 'Ferrule': 'gold'}
for x in 'BrowL BrowR MoustacheL MoustacheR Beard Strand Tip HairCap Plait Tail'.split(): MAT[x] = 'hair'
MAT['Cap'] = 'violet'; MAT['Nostril'] = 'skin'
assert set(name) <= set(MAT), set(name) - set(MAT); mat = np.array([MAT[x] for x in name])
