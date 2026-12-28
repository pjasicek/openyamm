"""dbg_seat.py <out.jpg>: crotch and seat with one map at a time taken away: finished | without normal map | flat colour, normals kept | flat colour and no normal map (mesh normals only) | baked occlusion | paint before the grade"""
import sys
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parent)); from stop_b import *
V = [('Standing', 0, 'B_Pelvis', (0, -.06, 0), 0, 2, .5), ('Standing', 0, 'B_Pelvis', (0, -.06, 0), 180, 2, .5), ('Standing', 0, 'B_Pelvis', (0, -.06, 0), -150, 2, .5)]
def row(kind):
    g = Tex(GLB, 'm214_b')
    for m in g.b.mats:
        n = 'Head' if m['c'].shape[0] <= 1024 else 'Body'
        if kind in ('flat', 'mesh'): m['c'] = np.full_like(m['c'], .12)
        if kind in ('nonormal', 'mesh'): m['n'] = None
        if kind == 'ao': a = np.clip(np.load(P / f'work/pt/bake_{n}.npz')['ao'], 0, 1); m['c'] = np.stack([a] * 3, -1).astype('f4') * .5; m['n'] = None; m['o'] = None
        if kind == 'paint': m['c'] = s2l(np.clip(np.load(P / f'work/pt/paint_{n}.npz')['col'], 0, 1)).astype('f4'); m['n'] = None; m['o'] = None
    return [label(at_(g, *v, s=(420, 420)), kind) for v in V]
if __name__ == '__main__': r = [row(k) for k in ('final', 'nonormal', 'flat', 'mesh', 'ao', 'paint')]; sheet([sum(r[:3], []), sum(r[3:], [])], sys.argv[1])
