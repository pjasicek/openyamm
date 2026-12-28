"""death_rest.py: heights (cm) of both ends of every loose bone per third frame of the simulation, to find bones that rear up or stop in the air."""
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[1]; g = np.load(P / 'work/rig.npz'); s = np.load(P / 'work/death_sim.npz'); N = [str(x) for x in g['names']]; ix = {n: i for i, n in enumerate(N)}; F0 = int(s['F0'])
for k, a, b in (('armR', 'B_R_UpperArm', 'B_R_Forearm'), ('armL', 'B_L_UpperArm', 'B_L_Forearm'), ('foreR', 'B_R_Forearm', 'B_R_Hand'), ('foreL', 'B_L_Forearm', 'B_L_Hand'), ('bootR', 'B_R_Calf', 'B_R_Foot'), ('bootL', 'B_L_Calf', 'B_L_Foot'), ('thighR', 'B_R_Thigh', 'B_R_Calf'), ('thighL', 'B_L_Thigh', 'B_L_Calf')):
    M = s[k]; A = M[:, :, 3]; B = A + np.einsum('nij,j->ni', M[:, :, :3], g['R'][ix[a]].T @ (g['pos'][ix[b]] - g['pos'][ix[a]])); i = np.arange(18 - F0, len(M), 3); print(k, 'near', (A[i, 2] * 100).round().astype(int), 'far', (B[i, 2] * 100).round().astype(int))
