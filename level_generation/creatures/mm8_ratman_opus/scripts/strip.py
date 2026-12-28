"""Quick clay strips of a clip from work/clips.npz: strip.py <clip> out=<png> [frames=0,5,..] [views=0,-90,35] [h=360] [cols=8] [no=..] ; view angle: 0 = the victim's eyes, -90 = his right side, 90 his left, 180 back. eye=1: seen from the victim's head (perspective is flat, from slightly above)."""
import sys
from posed import *
C = np.load(P / 'work/clips.npz')
def cell(R, p, a, box, h, el=0., ao=6): d = np.array(around(a)); d = d * math.cos(math.radians(el)) + np.array([0, 0, math.sin(math.radians(el))]); return shot.small(shot.view(meshes(R, p), d, box=box, h=2 * h, ao=ao))
if __name__ == '__main__':
    from multiprocessing import Pool
    kw = dict(a.split('=') for a in sys.argv[1:] if '=' in a); nm = [a for a in sys.argv[1:] if '=' not in a]; h = int(kw.get('h', 360)); rows = []; jobs = []; b = tuple(map(float, kw.get('box', '-1.15,1.15,-.05,2.0').split(',')))
    for k in nm:
        n = len(C[k + '|R']); fs = [int(x) for x in kw['frames'].split(',')] if 'frames' in kw else np.linspace(0, n - 1, int(kw.get('n', 8))).round().astype(int).tolist()
        for a in kw.get('views', '0,-90').split(','): jobs += [(C[k + '|R'][f], C[k + '|p'][f], float(a), b, h, float(kw.get('el', 0))) for f in fs]
    cols = int(kw.get('cols', 8))
    with Pool(6) as q: im = q.starmap(cell, jobs)
    shot.save(shot.vcat([shot.hcat(im[i:i + cols], 4) for i in range(0, len(im), cols)]), kw.get('out', str(P / 'work/tmp/strip.png')))
