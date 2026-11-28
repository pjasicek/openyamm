#!/usr/bin/env python3
"""H-66 (DECISIONS H-29): repack the Gloamer body's charts alone into the 2K square. The v1 layout (work/v1/uv3d.npz)
shared the 2K atlas with the elder's throat sac for the one Meshy paint; at runtime the sac reads its own 512 map, so
the body material used only 60.2 %. The charts keep their shapes and relative scales (head 1.8x, spread, fragments and
stretch unchanged); only one uniform scale, the positions and rotations change (sparrow, uv_atlas.py's settings).

Writes work/h66_charts.npz: island (per body triangle), A (island x 2 x 2) and t (island x 2) with
new_uv = A @ old_uv + t (Blender UV, v up; A = scale x rotation, checked: residual < 1e-5, det > 0), uv_new (M x 3 x 2),
uv_old, k. Run with any Python that has numpy (calls sparrow_pack.py in claude_shared/sparrow_venv).
Usage: h66_repack.py [--seconds 60] [--runs 5]"""
import argparse
import json
import subprocess
import tempfile
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
SHARED = ROOT.parent / 'claude_shared'


def islands(uv, xyz):
    """Rigid islands: triangles sharing a corner with the same 3D position and the same UV move together."""
    n = len(uv)
    parent = np.arange(n)

    def find(f):
        while parent[f] != f:
            parent[f] = parent[parent[f]]
            f = parent[f]
        return f
    seen = {}
    for f in range(n):
        for k in range(3):
            key = tuple(np.round(xyz[f, k], 5)) + tuple(np.round(uv[f, k], 6))
            if key in seen:
                a, b = find(f), find(seen[key])
                if a != b:
                    parent[a] = b
            else:
                seen[key] = f
    return np.unique([find(f) for f in range(n)], return_inverse=True)[1].ravel()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--seconds', type=int, default=60)
    ap.add_argument('--runs', type=int, default=5)
    a = ap.parse_args()
    d = np.load(ROOT / 'work/v1/uv3d.npz')
    body = d['mpart'] < 100
    uv = d['uv'][body].astype(np.float64)
    xyz = d['xyz'][body].astype(np.float64)
    isl = islands(uv, xyz)
    print('BODY tris', len(uv), 'islands', isl.max() + 1)
    with tempfile.TemporaryDirectory() as tmp:
        src, dst = Path(tmp) / 'in.npz', Path(tmp) / 'out.npz'
        np.savez(src, uv=uv, island=isl)
        out = subprocess.run([str(SHARED / 'sparrow_venv/py/bin/python'), '-I', str(SHARED / 'sparrow_pack.py'),
                              str(src), str(dst), '--size', '2048', '--height-share', '1.0', '--sep', '4',
                              '--seconds', str(a.seconds), '--runs', str(a.runs), '--fill', '0.66',
                              '--sparrow', str(SHARED / 'sparrow_venv/bin/sparrow')],
                             capture_output=True, text=True, cwd=tmp)
        print('\n'.join(l for l in out.stdout.splitlines() if l.startswith('SPARROW')))
        if out.returncode:
            raise SystemExit(out.stderr[-2000:])
        r = dict(np.load(dst))
    new = r['uv'].astype(np.float64)
    A = np.zeros((isl.max() + 1, 2, 2)); t = np.zeros((isl.max() + 1, 2))
    worst = 0.0
    for i in range(isl.max() + 1):
        p = uv[isl == i].reshape(-1, 2); q = new[isl == i].reshape(-1, 2)
        M = np.hstack([p, np.ones((len(p), 1))])
        sol, *_ = np.linalg.lstsq(M, q, rcond=None)
        A[i] = sol[:2].T; t[i] = sol[2]
        res = np.abs(M @ sol - q).max()
        worst = max(worst, res)
        assert np.linalg.det(A[i]) > 0, ('mirrored island', i)
    sc = np.sqrt(np.abs(np.linalg.det(A)))
    print('AFFINE worst residual %.2e, scale min %.4f max %.4f, k %.4f' % (worst, sc.min(), sc.max(), float(r['k'])))
    assert worst < 2e-5 and sc.max() / sc.min() < 1.001
    np.savez(ROOT / 'work/h66_charts.npz', island=isl, A=A, t=t, uv_new=new, uv_old=uv, k=float(r['k']),
             log=r.get('log', json.dumps({})))


if __name__ == '__main__':
    main()
