"""Limb centrelines by plane sections (no Blender): from a seed inside a limb, step along the limb; at each step the
mesh is cut by the plane through the current point perpendicular to the current direction, the closed loop nearest
the point gives the next centre, and the direction follows the centres (smoothed). Used by rider_joints.py and as an
exploration tool: python3 rider_trace.py <pieces> <seed x,y,z> <dir x,y,z> [step] [max steps]"""
import sys

import numpy as np

import rider_geom as G


def trace(V, T, seed, d0, step=0.03, nmax=60, smooth=0.5, jump=1.7, rmax=None):
    """Both directions from the seed. Returns a list of (centre, radius, closed) ordered from the -d0 end to the
    +d0 end."""
    out = {}
    for sgn in (1, -1):
        q = np.asarray(seed, float)
        d = G.unit(d0) * sgn
        prev_r = None
        prev_c = None
        pts = []
        for k in range(nmax):
            loops = [l for l in G.section(V, T, q, d) if l['closed']]
            if not loops:
                break
            lp = min(loops, key=lambda l: np.linalg.norm(l['centroid'] - q))
            c, r = lp['centroid'], lp['radius']
            if np.linalg.norm(c - q) > (prev_r or r) * 1.2:
                break
            if prev_r is not None and (r > jump * prev_r or r < prev_r / jump):
                pts.append((c, r, 'jump'))
                break
            if rmax is not None and r > rmax:
                break
            if prev_c is not None:
                nd = G.unit(c - prev_c)
                d = G.unit(d * smooth + nd * (1 - smooth))
            pts.append((c, r, 'ok'))
            prev_c, prev_r = c, r
            q = c + d * step
        out[sgn] = pts
    back = list(reversed(out[-1]))
    fwd = out[1]
    # the seed's own section appears in both: drop one
    return back[:-1] + fwd if back else fwd


if __name__ == '__main__':
    D = G.load_dump()
    co, tris, piece, group = D['co'], D['tris'], D['piece'], D['group']
    pcs = [int(x) for x in sys.argv[1].split(',')]
    keepv = np.isin(piece, pcs) & (group == 3)
    T = tris[keepv[tris].all(1)]
    seed = np.array([float(v) for v in sys.argv[2].split(',')])
    d0 = np.array([float(v) for v in sys.argv[3].split(',')])
    step = float(sys.argv[4]) if len(sys.argv) > 4 else 0.03
    nmax = int(sys.argv[5]) if len(sys.argv) > 5 else 60
    for c, r, f in trace(co, T, seed, d0, step, nmax):
        print(f'TRACE {c[0]:+.3f} {c[1]:+.3f} {c[2]:+.3f}  r {r:.3f} {f}')
