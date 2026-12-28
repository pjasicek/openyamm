"""UVs for reduced meshes only. Keep the shared near materials intact."""
from pathlib import Path
import numpy as np
import xatlas,sys
L=Path(__file__).resolve().parents[1]/'work/lod'
PADDING=3
def unwrap(positions, faces, size):
    """Per triangle corner UVs (0..1) of one primitive."""
    _, point = np.unique(positions.astype(np.float32), axis=0, return_inverse=True)
    point = point.reshape(-1)
    points = np.zeros((point.max() + 1, 3), np.float32)
    points[point] = positions
    atlas = xatlas.Atlas()
    atlas.add_mesh(points, point[faces].astype(np.uint32))
    pack = xatlas.PackOptions()
    pack.resolution = size
    pack.padding = PADDING
    pack.bilinear = True
    pack.rotate_charts = True
    atlas.generate(pack_options=pack)
    _, indices, uvs = atlas[0]
    if len(indices) != len(faces):
        raise ValueError(f'xatlas returned {len(indices)} of {len(faces)} triangles')
    corner_uv = uvs[indices.reshape(-1, 3)]
    if not np.isfinite(corner_uv).all():
        raise ValueError('xatlas returned non-finite UVs')
    return corner_uv



for model in ['body','blade','shield']:
    if len(sys.argv)>1 and model not in sys.argv:continue
    for level in range(1,4):
        path=L/f'{model}_{level}.npz'
        q=dict(np.load(path))
        size=([2048,1024,512] if model=='body' else [1024,512,256] if model=='shield' else [512,256,128])[level-1]
        uv=unwrap(q['v'],q['f'],size)
        np.savez(path,**q,size=size,uv=uv)
        print(model,level,uv.min(),uv.max(),flush=True)
