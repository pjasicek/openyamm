"""last_path.py [clips.npz]: way of the barb, the shaft's butt and the grips in the attack: per frame barb x (his left +), forward, height, speed; danger = in the box in front (|x| < .20, .70 to 1.60 m high, 1.10 to 1.60 m ahead) after the hit"""
import sys
from solve import *
from kit import Rig, clips
def main(path, quiet=False):
    w = Rig(P / 'work/claude/bill.npz'); r, p = clips(path)['Attack']; j = IX['Sword']; bl = np.unique(w.f[w.tag == 'Blade']); v = w.v[bl]; v0 = w.v; butt = v0[:, 0].min(); V = np.einsum('nij,vj->nvi', r[:, j], v) + p[:, j][:, None]; barb = np.argmax(v[:, 0]); 
    tip = V[:, barb]; b2 = np.einsum('nij,j->ni', r[:, j], A([butt, 0, 0])) + p[:, j]; sp = np.r_[0, np.linalg.norm(np.diff(tip, axis=0), axis=1) * 30]; f0 = p[0, IX['B_Pelvis']] * [1, 0, 0]
    # finest: any blade point inside the box, 4 steps per frame
    bad = []
    for i in range(len(r)):
        q = V[i]; k = (np.abs(q[:, 0]) < .20) & (q[:, 2] > .70) & (q[:, 2] < 1.60) & (-q[:, 1] > 1.10) & (-q[:, 1] < 1.60); bad.append(int(k.sum()))
    if not quiet:
        for i in range(12, 49): print(f'{i:2d} t {i / 30:.2f} barb x {tip[i, 0]:+.2f} fwd {-tip[i, 1]:.2f} z {tip[i, 2]:.2f} speed {sp[i]:5.1f} | blade in box {bad[i]:3d} | shaft x {r[i, j][0, 0]:+.2f} fwd {-r[i, j][1, 0]:+.2f} up {r[i, j][2, 0]:+.2f} | left grip {p[i, j].round(2)} butt {b2[i].round(2)}')
    return tip, bad
if __name__ == '__main__': main(sys.argv[1] if len(sys.argv) > 1 else P / 'work/claude/clips.npz')
