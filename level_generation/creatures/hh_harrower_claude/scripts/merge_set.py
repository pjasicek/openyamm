"""One shared atlas over several GLB texture sets (held weapons, add-ons): merge or split their LOD0 dumps.

  merge_set.py merge <combined config>   reads each part config's work/lod0_before<tag>.npz (tp_dump.py), turns each
                                         part's principal axes to x/y/z and stacks the parts along y with a gap (so AO and the Meshy upload never see
                                         one part inside another) and writes the combined config's lod0 npz with
                                         prim = part * 100 + primitive and part ranges
  merge_set.py split <combined config> <combined layout npz> <out suffix>
                                         writes each part's own layout work/<out suffix>_<part tag>.npz (its triangles
                                         in its own order, its own rest positions) for tp_apply.py with that part's
                                         config"""
import json
import sys

import numpy as np

sys.path.insert(0, __file__.rsplit('/', 1)[0])
import tp_common as C  # noqa: E402

action, combined = sys.argv[1], sys.argv[2]
cfg = json.loads((C.PROJECT / combined).read_text())
parts = [json.loads((C.PROJECT / p).read_text()) for p in cfg['parts']]
out_path = C.PROJECT / 'work' / f"lod0_before{cfg['tag']}.npz"
if action == 'merge':
    keys = ('pos', 'nrm', 'uv', 'joints', 'weights', 'weld')
    cols = {k: [] for k in keys}
    tris, prims, ranges = [], [], []
    offset = weld_offset = tri_offset = 0
    x = 0.0
    for k, pc in enumerate(parts):
        d = np.load(C.lod0_path(pc))
        pos = d['pos'].copy()
        # principal axes: longest -> x, middle -> y, thinnest -> z (depth), right-handed; parts are stacked along y
        # so the front, back and side views of the upload never show one part behind another
        # a body-worn part ("upright": true in its config) keeps its rest pose and stands on the left; the
        # others are turned and stacked to its right
        if pc.get('upright'):
            nrm = d['nrm']
            lo, hi = pos.min(0), pos.max(0)
            pos = pos - [hi[0], lo[1], (lo[2] + hi[2]) / 2]
            upright_gap = 0.1
        else:
            centre = pos.mean(0)
            _, vec = np.linalg.eigh(np.cov((pos - centre).T))
            frame = vec[:, ::-1].copy()
            if np.linalg.det(frame) < 0:
                frame[:, 2] *= -1
            pos = (pos - centre) @ frame
            nrm = d['nrm'] @ frame
            lo, hi = pos.min(0), pos.max(0)
            left = upright_gap if 'upright_gap' in dir() else None
            shift_x = (lo[0] - left) if left is not None else (lo[0] + hi[0]) / 2
            pos -= [shift_x, lo[1] - x, (lo[2] + hi[2]) / 2]
            x += (hi[1] - lo[1]) + 0.08
        cols['pos'].append(pos)
        for key in keys[1:]:
            cols[key].append(nrm if key == 'nrm' else d[key] + (weld_offset if key == 'weld' else 0))
        tris.append(d['tri'] + offset)
        prims.append(k * 100 + d['prim'])
        ranges.append((tri_offset, tri_offset + len(d['tri'])))
        offset += len(d['pos'])
        weld_offset += int(d['weld'].max()) + 1
        tri_offset += len(d['tri'])
    data = {k: np.concatenate(v) for k, v in cols.items()}
    tri = np.concatenate(tris)
    np.savez(out_path, tri=tri, prim=np.concatenate(prims), head_face=np.zeros(len(tri), bool),
             ranges=np.array(ranges), offsets=np.array([0]), **data)
    print('MERGED', len(parts), 'parts', len(tri), 'triangles ->', out_path.name)
elif action == 'split':
    layout = np.load(C.PROJECT / sys.argv[3])
    combined_d = np.load(out_path)
    assert (layout['tri'] == combined_d['tri']).all()
    for (a, b), pc in zip(combined_d['ranges'], parts):
        d = np.load(C.lod0_path(pc))
        uv = layout['uv'][a:b]
        assert len(uv) == len(d['tri'])
        dst = C.PROJECT / 'work' / f"{sys.argv[4]}{pc['tag']}.npz"
        np.savez(dst, uv=uv, tri=d['tri'], xyz=d['pos'][d['tri']], prim=d['prim'])
        print('SPLIT', dst.name, len(uv))
