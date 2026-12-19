"""Shared projection helpers for the two 4K returns."""
from surface_paint import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
sections=json.loads((w/'sections.json').read_text())

def interp(layout,face,pos,mask,field):
    # Solve once per triangle, so the detail follows the mesh across chart cuts.
    p=layout['positions']*1000
    q=field[T[layout['which']]]
    mat=np.linalg.pinv(p[:,1:]-p[:,:1])@(q[:,1:]-q[:,:1])
    i=face[mask]
    return q[i,0]+np.einsum('ij,ijk->ik',pos[mask]-p[i,0],mat[i])

def components(tag):
    edges=T[G==tag][:,[0,1,1,2]].reshape(-1,2)
    a=coo_matrix((np.ones(len(edges)),edges.T),shape=(len(V),len(V)))
    _,labels=connected_components(a,directed=False)
    for k in np.unique(labels[edges]):
        yield np.where(labels==k)[0]

def mirror(x,r):
    return r-abs((x+r)%(4*r)-2*r)

def tone(c,l):
    return c*(l/np.maximum(c@Y,1))[...,None]

def smooth(a):
    t=np.clip(a,0,1)
    return t*t*(3-2*t)

def blend(a,b,t):
    return a+(b-a)*t[...,None]
