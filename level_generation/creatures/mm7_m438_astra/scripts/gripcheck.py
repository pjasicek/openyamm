from mesh import *
# Shaft support planes in socket space. Overlap occurs only if a triangle reaches the inside of all facets.
v=pose('Standing',0)[0]
M=frames('Standing')[1]['Sword'][0]
q=(v@C-M[:3,3])@M[:3,:3]@C.T*1000
angles=(np.arange(14)+.5)*np.pi/7
uv=np.stack((np.cos(angles),np.sin(angles)))
from scipy.optimize import linprog
for k in ['Palm','Thumb','Digit1','Digit2','Digit3','Digit4']:
    sub=tri[(parts[tri]==k).all(1)]
    plane=q[:,[0,2]]@uv-21*np.cos(np.pi/14)
    near=plane[sub].min(1).max(1)
    for f in sub[near<.1]:
        res=linprog([0,0,0,1],np.c_[plane[f].T,-np.ones(14)],np.zeros(14),A_eq=[[1,1,1,0]],b_eq=[1],
            bounds=[(0,1)]*3+[(None,None)])
        assert res.fun>=0,(k,f,res.fun,q[f])
