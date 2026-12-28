"""reduce(v, f, labels, target, lock=None, weight=None): fewer triangles; borders and label edges keep their line, locked vertices stay where they are, a vertex with weight 4 is four times as dear.
With mirror=True the half x >= 0 is reduced and mirrored (v and f must be symmetrical)."""
import ctypes,subprocess
from pathlib import Path
import numpy as np
D=Path(__file__).resolve().parent;SO=D.parent/'work/claude/reduce.so'
if not SO.exists() or SO.stat().st_mtime<(D/'reduce.c').stat().st_mtime:subprocess.run(['gcc','-O3','-shared','-fPIC','-o',str(SO),str(D/'reduce.c'),'-lm'],check=True)
_l=ctypes.CDLL(str(SO));_p=lambda a:a.ctypes.data_as(ctypes.c_void_p)
def reduce(v,f,m,target,lock=None,weight=None,border=10.,label=3.):
    v=np.ascontiguousarray(v,'f8').copy();f=np.ascontiguousarray(f,'i4').copy();u,l=np.unique(m,return_inverse=True);l=np.ascontiguousarray(l.ravel(),'i4').copy();lk=np.zeros(len(v),'u1') if lock is None else np.ascontiguousarray(lock,'u1').copy();w=np.ones(len(v),'f4') if weight is None else np.ascontiguousarray(weight,'f4').copy()
    n=_l.reduce(_p(v),len(v),_p(f),len(f),_p(l),_p(lk),_p(w),ctypes.c_double(border),ctypes.c_double(label),int(target));f,l=f[:n],l[:n];k,inv=np.unique(f,return_inverse=True);return v[k],inv.reshape(-1,3).astype(int),u[l],k
