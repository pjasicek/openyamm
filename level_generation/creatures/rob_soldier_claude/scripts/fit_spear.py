"""Tier A spear: the installed Xeen orc spear (assets_source/worlds/xeen/models/xeen_orc_spear.glb, its own GLB copied,
never edited) placed in the frame of the base's fitted halberd (mm6_gua_halberd.glb on Xbase), so the guard's solved
grip holds it unchanged.

Frame: the halberd's shaft axis is the principal axis of its vertices that lie within 2 cm of the best line through
the shaft (the head is excluded by its distance); its head end is the end where the wide blade vertices are. The spear
is turned so its shaft axis lies on the halberd's, its tip on the halberd's head side, its butt at the halberd's butt
(the spear is 1.85 m, the halberd 1.64 m: the extra reach goes forward past the head), and rolled so its leaf blade
lies in the halberd blade's plane. Every LOD mesh gets the same rigid transform (positions and normals); materials,
images and variants are carried over.

Usage: fit_spear.py <halberd.glb> <spear.glb> <out.glb> [--report out.json]"""
import json
import sys

import numpy as np

from glb import Glb


def mesh_points(g, mesh=0):
    pts = []
    for pr in g.doc['meshes'][mesh]['primitives']:
        pts.append(g.accessor(pr['attributes']['POSITION']).astype(np.float64))
    return np.concatenate(pts)


def node_matrix(n):
    if 'matrix' in n:
        return np.array(n['matrix'], np.float64).reshape(4, 4).T
    t = np.array(n.get('translation', [0, 0, 0]), np.float64)
    q = np.array(n.get('rotation', [0, 0, 0, 1]), np.float64)
    s = np.array(n.get('scale', [1, 1, 1]), np.float64)
    x, y, z, w = q
    r = np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                  [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                  [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])
    m = np.eye(4)
    m[:3, :3] = r * s
    m[:3, 3] = t
    return m


def shaft_frame(p):
    """centre, unit axis (towards the head), head-end and butt-end positions along the axis, blade-plane normal."""
    c = p.mean(0)
    _, _, vt = np.linalg.svd(p - c, full_matrices=False)
    axis = vt[0]
    for _ in range(4):        # refit on the thin shaft points only
        t = (p - c) @ axis
        radial = np.linalg.norm((p - c) - np.outer(t, axis), axis=1)
        thin = radial < max(np.percentile(radial, 40), 0.004) * 2.5
        c = p[thin].mean(0)
        _, _, vt = np.linalg.svd(p[thin] - c, full_matrices=False)
        axis = vt[0] if vt[0] @ axis > 0 else -vt[0]
    t = (p - c) @ axis
    radial_vec = (p - c) - np.outer(t, axis)
    radial = np.linalg.norm(radial_vec, axis=1)
    wide = radial > np.percentile(radial, 90)
    if t[wide].mean() < 0:    # head (wide part) towards +axis
        axis = -axis
        t = -t
    # blade plane: principal direction of the wide part's radial offsets
    _, _, vt2 = np.linalg.svd(radial_vec[wide], full_matrices=False)
    blade_dir = vt2[0] - (vt2[0] @ axis) * axis
    blade_dir /= np.linalg.norm(blade_dir)
    shaft_r = float(np.median(radial[radial < np.percentile(radial, 50)]))
    return dict(centre=c, axis=axis, head=float(t.max()), butt=float(t.min()), blade=blade_dir, shaft_radius=shaft_r)


def basis(axis, blade):
    third = np.cross(axis, blade)
    return np.stack([axis, blade, third], 1)       # columns


def main():
    hal_path, spear_path, out_path = sys.argv[1:4]
    report_path = sys.argv[sys.argv.index('--report') + 1] if '--report' in sys.argv else None
    hal, sp = Glb(hal_path), Glb(spear_path)
    for g, name in ((hal, 'halberd'), (sp, 'spear')):
        roots = g.doc['scenes'][0]['nodes']
        assert len(roots) == 1 and np.allclose(node_matrix(g.doc['nodes'][roots[0]]), np.eye(4)), \
            f'{name}: expected one root node with an identity transform'
    H = shaft_frame(mesh_points(hal))
    S = shaft_frame(mesh_points(sp))
    R = basis(H['axis'], H['blade']) @ basis(S['axis'], S['blade']).T
    if np.linalg.det(R) < 0:
        raise SystemExit('reflection')
    butt_h = H['centre'] + H['axis'] * H['butt']
    butt_s = S['centre'] + S['axis'] * S['butt']
    T = butt_h - R @ butt_s
    for m in sp.doc['meshes']:
        for pr in m['primitives']:
            at = pr['attributes']
            pos = sp.accessor(at['POSITION']).astype(np.float64)
            sp.set_accessor(at['POSITION'], (pos @ R.T + T).astype(np.float32))
            if 'NORMAL' in at:
                nrm = sp.accessor(at['NORMAL']).astype(np.float64) @ R.T
                sp.set_accessor(at['NORMAL'], nrm.astype(np.float32))
            assert 'TANGENT' not in at, 'tangents would need turning too'
    sp.save(out_path)
    check = shaft_frame(mesh_points(Glb(out_path)))
    rep = dict(halberd=dict(length=H['head'] - H['butt'], shaft_radius=H['shaft_radius'], butt=butt_h.tolist(),
                            axis=H['axis'].tolist()),
               spear=dict(length=S['head'] - S['butt'], shaft_radius=S['shaft_radius']),
               placed=dict(axis_dot=float(check['axis'] @ H['axis']),
                           butt_offset_mm=float(np.linalg.norm(check['centre'] + check['axis'] * check['butt'] - butt_h)) * 1000),
               rotation=R.tolist(), translation=T.tolist())
    print(json.dumps(rep, indent=1))
    if report_path:
        json.dump(rep, open(report_path, 'w'), indent=1)


if __name__ == '__main__':
    main()
