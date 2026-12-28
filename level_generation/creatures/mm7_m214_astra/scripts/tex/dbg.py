"""dbg.py <out.jpg> : close crops of doubtful places, above the finished texture, below how well a picture saw it (red none, green well)"""
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent)); from stop_b import *
def best(g):
    for i, (m, w) in enumerate(zip(g.b.mats, ('?',) * 9)):
        n = 'Head' if m['c'].shape[0] <= 1024 else 'Body'; b = np.load(P / f'work/pt/paint_{n}.npz')['best']; b = np.clip(b, 0, 1); m['c'] = np.stack([1 - b, b, b * 0], -1).astype('f4') * .6; m['n'] = None; m['o'] = None
    return g
V = [('B_Neck', (0, -.02, .05), 0, 10, .34), ('B_Neck', (0, -.02, .05), -40, 5, .34), ('B_Neck', (0, 0, -.05), 180, 25, .34), ('B_L_UpperArm', (0, 0, 0), 20, 10, .36), ('B_Spine1', (.05, .05, .1), -45, 0, .30)]
def crops(g): M = g.at('Standing', 0); return [label(g.shot('Standing', 0, cam(a, e, M[b][:3, 3] + np.array(o), H, 1.), (500, 500), ss=1), f'{b} {a}/{e}') for b, o, a, e, H in V]
if __name__ == '__main__': r = [crops(Tex(GLB, 'm214_b'))]; sheet(r + ([] if len(sys.argv) > 2 else [crops(best(Tex(GLB, 'm214_b')))]), sys.argv[1])
