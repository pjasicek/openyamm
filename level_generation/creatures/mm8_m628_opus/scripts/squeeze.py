"""Packs this project's big .npz files without loss (same arrays, read back and compared before the file is replaced): squeeze.py"""
import os
from pathlib import Path
import numpy as np
W=Path(__file__).resolve().parents[1]/'work'; a=b=0
for f in [*W.glob('raster_*.npz'),*W.glob('repaint/paint_*.npz'),*W.glob('repaint/proj_*.npz'),W/'s_poseH.npz',W/'aud.npz',W/'final_all.npz']:
    if not f.exists() or f.is_symlink() or f.stat().st_nlink>1 or f.stat().st_size<5e6: continue
    d=np.load(f,allow_pickle=True); q={k:d[k] for k in d.files}; t=f.with_name(f.stem+'_packing.npz'); s=f.stat(); np.savez_compressed(t,**q); e=np.load(t,allow_pickle=True)
    assert e.files==d.files and all(e[k].dtype==q[k].dtype and e[k].shape==q[k].shape and e[k].tobytes()==q[k].tobytes() for k in q if q[k].dtype!=object),f
    a+=s.st_size; b+=t.stat().st_size; os.utime(t,(s.st_atime,s.st_mtime)); os.replace(t,f)
print('packed',a//10**6,'MB ->',b//10**6,'MB')
