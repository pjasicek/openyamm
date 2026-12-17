"""Crossbowman. A simplified tunic triangle can have its centre closer to the quiver than to the shirt."""
import sys
from pathlib import Path

import numpy as np
from glb import Glb

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'rise_of_baa/scripts'))
from l6_head_split import dump_pieces


def complete_parts(pos, tri, hidden):
    _, weld = np.unique(pos.round(5), axis=0, return_inverse=True)
    part = dump_pieces({'weld': weld.ravel(), 'tri': tri})
    vote = np.bincount(part, weights=np.where(hidden, 1, -1))
    assert np.all(vote[part] != 0)
    return vote[part] > 0


if __name__ == '__main__':
    # Update the finished model without discarding its later hand and death edits.
    model = Glb(sys.argv[1])
    for mesh in model.doc['meshes']:
        if len(mesh['primitives']) < 2:
            continue
        a, b = mesh['primitives'][:2]
        if a['attributes'] != b['attributes']:
            continue
        assert any(model.doc['materials'][m['material']]['name'] == 'Crossbowman_Hidden'
                   for m in b['extensions']['KHR_materials_variants']['mappings'])
        pos = model.accessor(a['attributes']['POSITION'])
        body, quiver = [model.accessor(p['indices']).reshape(-1, 3) for p in (a, b)]
        tri = np.vstack((body, quiver))
        mask = complete_parts(pos, tri, np.arange(len(tri)) >= len(body))
        print(mesh['name'], 'restored', (~mask[len(body):]).sum(), 'hidden', mask[:len(body)].sum())
        assert not mask.all() and mask.any()
        for p, faces in [(a, tri[~mask]), (b, tri[mask])]:
            model.set_accessor(p['indices'], faces.ravel())
    model.save(sys.argv[2])
