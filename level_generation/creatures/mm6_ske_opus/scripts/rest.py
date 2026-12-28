"""The corpse's free hand: lowest point of every finger bone and the palm over the floor, elbow to ribs, per frame of Death from 26 (mm); rest.py"""
import numpy as np, export, clips
from rig import *
from bones import Bones
B = Bones(); q = clips.clips(['Death'])['Death']; R, p = export.full('Death', q); hand = [g for g in B.g if g.startswith('LeftHand')]
for i in range(26, 49, 2): B.pose(R[i], p[i]); print(i, 'fingertips', [round(float(B.x[f'LeftHand{f}3'][:, 2].min() * 1000)) for f in FN], 'palm', round(float(B.x['LeftHand'][:, 2].min() * 1000)), 'elbow to ribs', round(float(B.gap('LeftArm', 'Spine2') * 1000), 1), 'hand travel', round(float(np.linalg.norm(p[i, JI['LeftHand']] - p[i - 1, JI['LeftHand']]) * 1000)))
