"""Use the shared far bake with welded positions and protected grip and sole vertices."""
from pathlib import Path
import sys,ctypes
import numpy as np
from scipy.spatial import cKDTree
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
import build_lods as lod
from splice_lods import floats
doc,buf=lod.read_glb(Path(sys.argv[1]))
pr=doc['meshes'][0]['primitives'][0];a=pr['attributes']
xyz=floats(doc,buf,a['POSITION']);weights=floats(doc,buf,a['WEIGHTS_0'])
joints=lod.rows(doc,buf,a['JOINTS_0']).copy().view(np.uint16).reshape(len(xyz),4)
names=np.array([doc['nodes'][i]['name'] for i in doc['skins'][0]['joints']])
labels=names[joints[np.arange(len(xyz)),weights.argmax(1)]]
near_tree=cKDTree(xyz[np.char.startswith(labels,'B_R_Finger')|(labels=='B_R_Hand')|(xyz[:,1]<.011)])
tree=cKDTree(np.load(P/'work/far/contact-vertices.npy'))
def protected_collapse(points,faces,target,curvature_weight=0):
    # The far UV correspondence and shadow tuck remain the playbook's standard operations.
    f=np.ascontiguousarray(faces,dtype='I'); pos=np.ascontiguousarray(points,dtype='f')
    lock=np.ascontiguousarray((near_tree if target>3500 else tree).query(pos)[0]<.00003,dtype='B')
    out=np.empty_like(f);fn=ctypes.CDLL(str(P/'work/meshopt.so')).meshopt_simplifyWithAttributes
    ptr=ctypes.c_void_p;size=ctypes.c_size_t
    fn.restype=size;fn.argtypes=[ptr,ptr,size,ptr,size,size,ptr,size,ptr,size,ptr,size,ctypes.c_float,ctypes.c_uint,ptr]
    n=fn(out.ctypes.data,f.ctypes.data,f.size,pos.ctypes.data,len(pos),12,None,0,None,0,lock.ctypes.data,round(target)*3,1.,32,None)
    return out.ravel()[:n].reshape(-1,3).astype(np.int64)
lod.collapse=protected_collapse
lod.main()
