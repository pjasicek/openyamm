"""Merge npz meshes (co, tri, lab) for review renders, optionally keeping only some labels per file.
Args: <out npz> <in npz>[:lab,lab...] ..."""
import sys
import numpy as np
cos, tris, labs, base = [], [], [], 0
for a in sys.argv[2:]:
    p, _, keep = a.partition(':')
    D = np.load(p); co, tri, lab = D['co'], D['tri'], D['lab']
    if keep:
        tri = tri[np.isin(lab[tri[:, 0]], [int(k) for k in keep.split(',')])]
    cos.append(co); tris.append(tri + base); labs.append(lab); base += len(co)
np.savez(sys.argv[1], co=np.vstack(cos), tri=np.vstack(tris), lab=np.concatenate(labs))
