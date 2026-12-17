"""The sword hand's frame in the source clip (anim_library humanoid_set 1Hand.glb, B_R_*, turned Q = 180 deg about Y as
retarget_sword.py does) against the retargeted clip on the plate woman (Bip01 L = her right): per sampled time the
angle between the forearm directions, the fingers' directions h (wrist -> MCP centroid) and the knuckle lines a
(little -> index MCP), each in world. A roll error of the retarget shows as a near h with a far a.
Args: <target glb> <target clip> <source clip> [n samples]"""
import sys
sys.path.insert(0, '/home/pjasicek/github/OpenYAMM/level_generation/creatures/claude_shared/floor')
import numpy as np
from glb_pose import Glb, Model

unit = lambda v: v / np.linalg.norm(v)  # noqa: E731
ang = lambda u, v: np.degrees(np.arccos(np.clip(unit(u) @ unit(v), -1, 1)))  # noqa: E731
Q = np.diag([-1.0, 1.0, -1.0])


def frame(W, ni, fore, hand, idx, lit):
    wr = W[ni[hand]][:3, 3]; el = W[ni[fore]][:3, 3]
    i, l = W[ni[idx]][:3, 3], W[ni[lit]][:3, 3]; kn = (i + l) / 2
    h = unit(kn - wr); a = i - l; a = unit(a - h * (a @ h))
    return unit(wr - el), h, a


tg = Glb(sys.argv[1]); tm = Model(tg); tn = {x.get('name'): k for k, x in enumerate(tg.json['nodes'])}
sg = Glb('/home/pjasicek/github/OpenYAMM/anim_library/humanoid_set/1Hand.glb'); sm = Model(sg)
sn = {x.get('name'): k for k, x in enumerate(sg.json['nodes'])}
tc, sc = sys.argv[2], sys.argv[3]; N = int(sys.argv[4]) if len(sys.argv) > 4 else 9
T1, S1 = tm.clip_times(tc)[-1], sm.clip_times(sc)[-1]
for u in np.linspace(0, 1, N):
    Wt = tm.world(tm.sample(tc, u * T1)); Ws = sm.world(sm.sample(sc, u * S1))
    ft, ht, at = frame(Wt, tn, 'Bip01 L Forearm', 'Bip01 L Hand', 'Bip01 L Index1', 'Bip01 L Pinky1')
    fs, hs, as_ = frame(Ws, sn, 'B_R_Forearm', 'B_R_Hand', 'B_R_Finger1', 'B_R_Finger4')
    fs, hs, as_ = Q @ fs, Q @ hs, Q @ as_
    print(f'u {u:.2f}  forearm {ang(ft, fs):5.1f}  fingers h {ang(ht, hs):5.1f}  knuckles a {ang(at, as_):5.1f}  '
          f'(target a {np.round(at, 2)}, source a {np.round(as_, 2)})')
