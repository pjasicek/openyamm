"""Fair closed hand in its own frame. Keep topology, pad contact, nail bed and skin weights."""
from bind import *
from grip import clearance
raw=(V-H['LeftHand'])@basis
q=raw.copy()
# Round off hypothenar mound and palmar crease. Leave the pads on the shaft.
for row,depths in [(4748,[18,24,24,20,25,26,23]), (4764,[17,23,21,17,23,25,20])]:
    q[row:row+7,1]=-np.array(depths)
for row,depths in [(4741,[13,18,19,18,13]),(4757,[12,16,17,16,12]),(4773,[10,15,16,15,10])]:
    q[row:row+5,1]=depths
for i,path in enumerate(rings[1:5],1):
    for j in range(1,8):
        for k in (0,1,2):
            a,b,c=[r[k] for r in path[j-1:j+2]]
            q[b]+=([0,.17,.24,.68,.29,.26,.61,.23][j])*(.5*(raw[a]+raw[c])-raw[b])
    q[path[0][1],1]=[0,9,9.4,9.9,10.6][i]
    for k in (0,2):
        v=path[0][k]
        q[v,1]=[5.2,6.1,6.9,6.7,5.9][i-1+k//2]
    # The first dorsal station blends the metacarpal into the first phalanx.
    q[path[1][1],1]-=1.6
    q[path[1][0],1]+=.8
    q[path[1][2],1]+=.8
    # Raise each side of the PIP arc, softening the tip of the dorsal octagon.
    for j in (2,3,4,5,6):
        a,b,c=path[j][:3]
        q[b,1:]+=(.5*(q[a,1:]+q[c,1:])-q[b,1:])*.27
        q[[a,c],1:]+=(q[b,1:]-.5*(q[a,1:]+q[c,1:]))*.29
for a,b in nails:
    if a<start+size:q[a]+=q[b]-raw[b]
move=(q-raw)@basis.T*scale/1000
for i in [6,9]:
    move[rings[i][0][1]]=np.array([0,-4,0])@basis.T*[-1,1,1]*scale/1000
if __name__=='__main__':np.save(work/'palm_delta.npy',move)

# Local angle of the *whole projected triangle fan* at every potential convex corner.
# A concealed point can never sharpen the outer silhouette. Test the exposed vertices
# of each digit separately as well as the hand with the finger webs intact.
edges=np.unique(np.sort(np.vstack((T[:,[0,1]],T[:,[1,2]],T[:,[2,0]])),axis=1),axis=0)
def setup(side):
    paths=rings[side*5:side*5+5]
    ids=[np.unique(r) for r in paths]
    ids=[np.r_[d,[a for a,b in nails if b in d]].astype(int) for d in ids]
    hand=np.unique(T[np.isin(tags,['Nail','Hand'])&((T[:,0]<start+size)==(side==0))])
    verts=np.unique(np.r_[hand,np.concatenate(ids)])
    nbrs=[edges[edges[:,0]==v,1].tolist()+edges[edges[:,1]==v,0].tolist() for v in verts]
    neighbors=np.array([row+[row[0]]*(max(map(len,nbrs))-len(row)) for row in nbrs])
    return verts,neighbors,ids
angles=np.arange(8)*np.pi/4
planes=np.array([[[1,0],[0,np.cos(a)],[0,np.sin(a)]] for a in angles])
def measure(frame,mesh,debug=False):
    verts,neighbors,ids=mesh
    d=(frame[neighbors]-frame[verts,None]).reshape(-1,3)
    proj=(d@planes).reshape(8,*neighbors.shape,2)
    a=np.sort(np.arctan2(proj[...,1],proj[...,0]),axis=-1)
    gap=np.diff(np.concatenate([a,a[:,:,:1]+2*np.pi],2),axis=2).max(2)
    turns=360-np.rad2deg(gap)
    if debug:
        for i,j in zip(*np.where(turns[:4]<103)):
            v=verts[j]
            print(i*45,v,round(turns[i,j],2),frame[v].round(1),[(t,k,r.index(v)) for t,p in enumerate(rings) for k,r in enumerate(p) if v in r])
    return np.stack([turns[:,np.isin(verts,d)].min(1) for d in ids],1)
if __name__=='__main__':
    print(measure(q,setup(0),True)[:4].round(1))
    print(measure((V+move*1000/scale-H['RightHand'])*[-1,1,1]@basis,setup(1),True)[:4].round(1))
    hand=T[np.isin(tags,['Nail','Hand'])&(T[:,0]<start+size)]
    print(clearance(q,hand,15.5125/scale).min()*scale)
