"""Lowest point (mm) of each body region at chosen frames of a clip: rest.py <clip> <frames comma>."""
import sys, numpy as np
from final import *
c = np.load(P / f'work/fin_{sys.argv[1]}.npz'); fr = [int(x) for x in sys.argv[2].split(',')]; v = skin(c['R'][fr], c['p'][fr], c['s'][fr]); own = np.array([NM[j] for j in W.argmax(1)]); PN = [str(x) for x in G['parts']]; vp = np.full(len(V), PN.index('Lining.coat')); vp[F.reshape(-1)] = np.repeat(G['part'], 3); pn = np.array([PN[i].split('.')[0] for i in vp])
GR = dict(headmail=pn == 'Mail', skull=(pn == 'Skull') | (pn == 'Jaw'), shoulders=np.isin(own, ['B_L_Clavicle', 'B_R_Clavicle', 'B_Spine2']), coat=(pn == 'Coat') & (np.char.find(own, 'Skirt') < 0), skirt=np.char.find(own, 'Skirt') >= 0, thighL=own == 'B_L_Thigh', thighR=own == 'B_R_Thigh', footL=np.isin(own, ['B_L_Foot', 'B_L_Toe0']), footR=np.isin(own, ['B_R_Foot', 'B_R_Toe0']), handR=np.char.startswith(own, 'B_R_Hand') | np.char.startswith(own, 'B_R_Finger'), elbowR=own == 'B_R_Forearm', armL=np.isin(own, ['B_L_Forearm', 'B_L_ForeTwist', 'B_L_UpperArm']), handL=np.char.startswith(own, 'B_L_Hand') | np.char.startswith(own, 'B_L_Finger'), bow=pn == 'Bow')
print('frame', fr)
for k, m in GR.items(): print(f'{k:10}', (v[:, m, 2].min(1) * 1000).round().astype(int).tolist())
