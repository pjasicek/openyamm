"""Local changes in mm, applied before UV splitting, on the full-resolution mesh only."""
from parts import *

def adjusted():
    v=V.copy()
    x,y,z=V.T
    # Lower the two upper lid margins, tapering the adjustment to zero at the canthi.
    lid=(lab=='Face')&(abs(abs(x)-33)<16)&(y<-111)&(z>1623)&(z<1635)
    dz=1.75*np.clip((z-1623)/4,0,1)*np.clip((1635-z)/5,0,1)*np.clip((16-abs(abs(x)-33))/9,0,1)
    v[lid,2]-=dz[lid]
    # Carry the outer fold forward over the same cornea as it closes.
    v[lid,1]-=1.45*dz[lid]/1.75
    assert 1.6<dz[lid].max()<=1.75
    # Relax the web between the thenar pad and the side of the thumb.
    clay=Glb(P/'export/mm6_mer1.glb')
    poses=[]
    for role,t in [('Standing',0),('Attack',23/30)]:
        s,_=clay.pose(clay.frame(role,t))
        m=np.einsum('ij,ijab->iab',W,s[J,:3])
        poses.append((C@m[:,:,:3]@C.T,m[:,:,3]@C.T*1000))
    for side in ['R_','L_']:
        thumb=np.sum(W*np.isin(J,[names.index(side+'Thumb'+str(n)) for n in (0,1)]),axis=1)
        root=(lab==side+'Palm')&(thumb>.012)&(z>819)&(z<866)&((y<-108)|((abs(x)<368)&(y<-101)))
        idx=np.flatnonzero(root)
        neighbors=[np.setdiff1d(F[(F==i).any(1)],[i]) for i in idx]
        for j in range(5):
            correction=0
            for strength,(rotations,p) in zip((.235,.32),poses):
                w=np.einsum('ijk,ik->ij',rotations,v)+p
                delta=np.array([w[ns].mean(0) for ns in neighbors])-w[idx]
                correction+=strength*np.einsum('ikj,ik->ij',rotations[idx],delta)
            v[idx]+=correction
        # Include the two end vertices of the crease on the index side.
        edge=(lab==side+'Palm')&(thumb>.005)&(z>816)&(z<844)&(y<-115)
        idx=np.flatnonzero(edge)
        neighbors=[np.setdiff1d(F[(F==i).any(1)],[i]) for i in idx]
        rotations,p=poses[0]
        for j in range(3):
            w=np.einsum('ijk,ik->ij',rotations,v)+p
            delta=np.array([w[ns].mean(0) for ns in neighbors])-w[idx]
            v[idx]+=.52*np.einsum('ikj,ik->ij',rotations[idx],delta)
    # Soften the visible ridge at the last two triangles of each web.
    for i,offset in [(1774,[-2,-4,-1]),(1793,[0,-3,0]),(1891,[2,2,1]),(1924,[-1,-3,-1]),(1885,[2,3,0])]:
        v[i]+=offset
        mirror=np.array([-1,1,1])
        d=np.linalg.norm(V-V[i]*mirror,axis=1)
        assert d.min()<3
        v[d.argmin()]+=mirror*offset
    return v
