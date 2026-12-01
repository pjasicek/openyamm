#!/usr/bin/env python3
"""A copy of a body GLB whose colour LOD chain stops at LOD1 (mesh extras openyamm_lods = [LOD1]): input for
reduction_uv_audit.py, which stops with a KeyError on far LODs that use their own images (Dwarf_A_LOD2/3), since
those images are not in LOD0. The cape primitives changed only at LOD0/LOD1; LOD2/3 are the source's bytes.
    lod01_copy.py <in.glb> <out.glb>"""
import sys
import cape_lib  # noqa: F401
from xeen_tiers import read, write
doc, b = read(sys.argv[1])
bi = next(i for i, n in enumerate(doc['nodes']) if 'mesh' in n and 'skin' in n)
ex = doc['meshes'][doc['nodes'][bi]['mesh']]['extras']
ex['openyamm_lods'] = ex['openyamm_lods'][:1]
write(sys.argv[2], doc, b)
