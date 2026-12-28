"""dbg2.py <out.jpg>: armpits, inner arm, throat and shoulder in the clips: finished texture | how well a picture saw it | ambient occlusion | hollows | paint before the grade"""
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent)); from stop_b import *
V = [('Attack', 32, 'B_L_UpperArm', (0, -.08, 0), 30, -20, .36), ('Attack', 32, 'B_R_UpperArm', (0, -.08, 0), -60, -15, .36), ('Attack', 13, 'B_R_UpperArm', (0, -.08, 0), -40, -10, .36), ('Attack', 32, 'B_Head', (0, -.08, 0), 20, 5, .36), ('Dead', 0, 'B_Head', (0, -.05, 0), 60, 50, .36), ('Standing', 0, 'B_Head', (0, -.03, 0), 0, 0, .3), ('Standing', 0, 'B_Head', (0, -.05, 0), -40, -45, .3)]
def row(kind):
    g = Tex(GLB, 'm214_b')
    if kind != 'final':
        for m in g.b.mats:
            n = 'Head' if m['c'].shape[0] <= 1024 else 'Body'
            if kind == 'paint': c = np.load(P / f'work/pt/paint_{n}.npz')['col']; m['c'] = s2l(np.clip(c, 0, 1)).astype('f4')
            else:
                a = np.clip(np.load(P / f'work/pt/paint_{n}.npz')['best'] if kind == 'best' else np.load(P / f'work/pt/bake_{n}.npz')[kind], 0, 1); m['c'] = np.stack([1 - a, a, a * 0], -1).astype('f4') * .6
            m['n'] = None; m['o'] = None
    return [label(at_(g, *v, s=(420, 420)), kind) if 0 else at_(g, *v, s=(420, 420)) for v in V]
if __name__ == '__main__': sheet([row(k) for k in (sys.argv[2:] or ['final', 'best', 'ao', 'cav', 'paint'])], sys.argv[1])
