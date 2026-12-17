"""Preserve the visible heel normal at LOD1 across Blender's reduction.

The two overlapping layers meet at the downward-facing lip of the inside
surface. Blender recalculates a near-vertical normal there when it collapses
the surrounding triangles. Keep the LOD0 shading on the three UV splits.
"""
from pathlib import Path
import sys
import numpy as np
from shrink_shadow_lods import read_glb, view, write_glb


def main(src, dst):
    doc, binary = read_glb(src)
    marker = np.array([.164, .056, -.482])
    count = 0
    for name in ['Bear', 'Bear_LOD1']:
        mesh = next(m for m in doc['meshes'] if m['name'] == name)
        attrs = mesh['primitives'][0]['attributes']
        pos = view(doc, binary, attrs['POSITION'])[0]
        normal = view(doc, binary, attrs['NORMAL'])[0]
        selected = np.linalg.norm(pos - marker, axis=1) < .001
        if selected.sum() != 3:
            raise ValueError(f'Expected the three left heel UV splits on {name}')
        if name == 'Bear':
            reference = normal[selected].copy()
            np.testing.assert_allclose(reference, np.tile(reference[0], (3, 1)))
        else:
            normal[selected] = reference[0]
            count = selected.sum()
    print('HEEL LOD1 retained the smooth normals on', count, 'vertices')
    write_glb(dst, doc, binary)


if __name__ == '__main__':
    main(*map(Path, sys.argv[1:]))

