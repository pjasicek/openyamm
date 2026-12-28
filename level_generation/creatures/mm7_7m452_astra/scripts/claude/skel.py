"""The rest skeleton: names, parents and axes of the first rig, with the shoulders 36 mm higher (sprite: the fleece reaches the height of the chin) and the finger
joints of the anatomical hand (hand.py). Everything in Blender axes and metres, he faces -Y."""
import numpy as np
from pathlib import Path
P = Path(__file__).resolve().parents[2]; g = np.load(P / 'work/claude/rig0.npz'); NAMES = [str(x) for x in g['names']]; PAR = g['parent'].astype(int); B0 = g['pos'].astype(float); R0 = g['R'].astype(float); IX = {n: i for i, n in enumerate(NAMES)}
A = np.array; un = lambda a: A(a, float) / (np.linalg.norm(a) + 1e-20)
UP, LO = .272, .222                                                              # sprite, walk phase with the hanging arm (wc2) and standing from behind (sa4): elbow 60, wrist 81, finger tips 97 cm below the crown; the first rig had .295 + .273
def rest():
    B = B0.copy()
    for s, k in (('L', 1), ('R', -1)):
        n = f'B_{s}_'; sh, el, wr = (B0[IX[n + b]] for b in ('UpperArm', 'Forearm', 'Hand')); S = A([.203 * k, -.012, 1.378]); E = S + UP * un(el - sh); H = E + LO * un(wr - el); B[IX[n + 'Clavicle']] = [.045 * k, -.012, 1.386]
        B[IX[n + 'UpperArm']] = S
        for b in ('Forearm', 'ForearmHinge', 'ForearmTwist'): B[IX[n + b]] = E
        for i, m in enumerate(NAMES):
            if m.startswith((n + 'Hand', n + 'Finger')): B[i] = B0[i] + H - wr
    for m, q in (('Front', (0, -.122, .940)), ('SkirtBack', (0, .120, .940))): B[IX[m]] = q
    for s, k in (('L', 1), ('R', -1)):                                                 # the panels of the skirt turn about the lower rim of the belt, not about the middle of the hip
        for m, q in (('Apron', (.095, -.108, .940)), ('Skirt', (.158, -.018, .940)), ('Vent', (.118, .088, .940))): B[IX[m + s]] = [q[0] * k, q[1], q[2]]
    B[IX['B_Neck']] = [0, -.008, 1.442]; B[IX['HairRoot']] = [0, .014, 1.728]; B[IX['HairTip']] = [0, .058, 1.790]; f = P / 'work/claude/fingers.npz'
    if f.exists():
        q = np.load(f)
        for m in q.files: B[IX[m]] = q[m]
    return B
hf = P / 'work/claude/handR.npz'
if hf.exists():                                                                # the hands of the anatomical body have their own axes: X along the wood to the hook, Y to the knuckles, Z = X x Y
    _h = np.load(hf); OLD = R0.copy(); R0 = R0.copy()
    for _i, _n in enumerate(NAMES):
        if _n[2:7] in ('L_Han', 'R_Han', 'L_Fin', 'R_Fin'): R0[_i] = _h[_n[2]]
