"""Brood Mother egg-sac gate (H-62): the attachment posed on Socket_Sac at every key of every clip, against the body's
LOD0 (glb_pose: hierarchy, samplers, skinning, as the engine). Per clip: the sac's lowest point (glTF y, model metres;
living clips must stay above the floor, Dead must rest on it: lowest point within TOL of 0, Death never under it),
leg and scythe vertices inside the sac (ray parity against the sac's LOD0 triangles) and their least clearance to
the sac's vertices. Optional profile sheet (side + front point plots at chosen clip times).
Usage: sac_check.py <body.glb> <sac.glb> [--json out.json] [--sheet out.png Clip:t ...]"""
import argparse, json, sys
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
P = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(P.parent / 'claude_shared' / 'floor'))
from glb_pose import Glb, Model  # noqa: E402
TOL = 0.006            # model metres (about 2 units at the Mother's scale 300)
LIVING = ('Standing', 'Walking', 'Running', 'Attack', 'Spit', 'Hit', 'Fidget')


def hits(points, tris, d):
    """Per point: does the ray from it along direction d hit any triangle of `tris` (n, 3, 3)?"""
    a, b, c = tris[:, 0], tris[:, 1], tris[:, 2]
    e1, e2 = b - a, c - a
    h = np.cross(d, e2); det = np.einsum('ij,ij->i', e1, h)
    ok = np.abs(det) > 1e-12
    a, e1, e2, h, inv = a[ok], e1[ok], e2[ok], h[ok], 1.0 / det[ok]
    result = np.zeros(len(points), bool)
    for start in range(0, len(points), 256):
        s = points[start:start + 256, None, :] - a[None]
        u = np.einsum('pti,ti->pt', s, h) * inv
        q = np.cross(s, e1[None])
        v = (q @ d) * inv
        t = np.einsum('pti,ti->pt', q, e2) * inv
        result[start:start + 256] = ((u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)).any(1)
    return result


def inside(points, tris):
    """Points enclosed by the sac: rays along all six axis directions hit it (the sac is a blob with a double
    membrane, so ray parity does not work)."""
    result = np.ones(len(points), bool)
    for d in np.vstack([np.eye(3), -np.eye(3)]):
        if result.any():
            result[result] = hits(points[result], tris, d)
    return result if len(points) else np.zeros(0, bool)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('body'); ap.add_argument('sac')
    ap.add_argument('--json'); ap.add_argument('--sheet', nargs='+')
    args = ap.parse_args()
    g = Glb(args.body); m = Model(g)
    names = [n.get('name') for n in g.json['nodes']]
    socket = names.index('Socket_Sac')
    s = Glb(args.sac)
    prim = s.json['meshes'][0]['primitives'][0]
    sp = s.accessor(prim['attributes']['POSITION']).astype(np.float64)
    st = s.accessor(prim['indices']).astype(np.int64).reshape(-1, 3)
    body = m.primitives[0]
    dominant = body['joints'][np.arange(len(body['joints'])), body['weights'].argmax(1)]
    jname = np.array([names[m.joints[j]] for j in dominant])
    groups = {'legs': np.char.startswith(jname, 'Thigh') | np.char.startswith(jname, 'Shin')
              | np.char.startswith(jname, 'Foot'),
              'scythes': np.char.startswith(jname, 'Shoulder') | np.char.startswith(jname, 'Forearm')
              | np.char.startswith(jname, 'Blade')}
    report, ok = {}, True
    for clip in sorted(m.clips):
        row = {'sac_low': 9.0, 'legs_inside': 0, 'scythes_inside': 0, 'legs_clear': 9.0, 'scythes_clear': 9.0}
        for t in m.clip_times(clip):
            w = m.world(m.sample(clip, t))
            pts = m.skinned_positions(w)[0][0]
            sac = (np.c_[sp, np.ones(len(sp))] @ w[socket].T)[:, :3]
            row['sac_low'] = min(row['sac_low'], float(sac[:, 1].min()))
            tree = cKDTree(sac); lo, hi = sac.min(0), sac.max(0)
            for key, mask in groups.items():
                gp = pts[mask]
                near = np.all((gp > lo - .01) & (gp < hi + .01), 1)
                n_in = int(inside(gp[near], sac[st]).sum()) if near.any() else 0
                row[f'{key}_inside'] = max(row[f'{key}_inside'], n_in)
                row[f'{key}_clear'] = min(row[f'{key}_clear'], float(tree.query(gp)[0].min()))
        if clip == 'Dead':
            end = m.clip_times(clip)[-1]
            w = m.world(m.sample(clip, end))
            row['dead_low'] = float(((np.c_[sp, np.ones(len(sp))] @ w[socket].T)[:, 1]).min())
        good = row['legs_inside'] == 0 and row['scythes_inside'] == 0
        if clip in LIVING:
            good &= row['sac_low'] > 0
        elif clip == 'Death':
            good &= row['sac_low'] > -TOL
        elif clip == 'Dead':
            good &= abs(row['dead_low']) <= TOL and row['sac_low'] > -TOL
        row['ok'] = bool(good); ok &= good
        report[clip] = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in row.items()}
        print('SAC', clip, report[clip])
    print('SAC_CHECK', 'PASS' if ok else 'FAIL')
    if args.json:
        Path(args.json).write_text(json.dumps(report, indent=1) + '\n')
    if args.sheet:
        from PIL import Image, ImageDraw
        out, shots = args.sheet[0], args.sheet[1:] or ['Standing:0']
        S = 160; W = int(4.2 * S); H = int(2.6 * S)
        img = Image.new('RGB', (W * 2, H * len(shots)), 'white'); d = ImageDraw.Draw(img)
        for r, ct in enumerate(shots):
            c, t = ct.split(':'); w = m.world(m.sample(c, float(t)))
            pts = m.skinned_positions(w)[0][0]
            sac = (np.c_[sp, np.ones(len(sp))] @ w[socket].T)[:, :3]
            for col, axis in enumerate((2, 0)):
                ox = col * W + W // 2; oy = r * H + H - int(.3 * S)
                d.line([(col * W, oy), (col * W + W, oy)], fill=(0, 150, 0))
                for p, colour in ((pts, (0, 0, 0)), (sac, (220, 0, 0))):
                    for x, y in zip(p[:, axis], p[:, 1]):
                        d.point((ox + int(x * S), oy - int(y * S)), fill=colour)
                d.text((col * W + 5, r * H + 5), f'{ct} {"side, front to the right" if col == 0 else "front"}; '
                       f'sac y {sac[:, 1].min():.3f}..{sac[:, 1].max():.2f}', fill=(0, 0, 255))
        img.save(out)
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
