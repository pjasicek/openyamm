"""Report world-space gesture measurements on the shipped tracks."""
from draw import *
from bvh import Tree
from scipy.sparse.csgraph import connected_components
from scipy.sparse import coo_matrix
from scipy.spatial import cKDTree
for s in 'RL':
    mask=np.flatnonzero(np.char.startswith(parts,s+'digit')|(parts==s+'palm'))
    faces=F[np.isin(F[:,0],mask)]
    assert np.isin(faces,mask).all()
    if g.j.get('images'):
        src=np.load(W/'indices.npy')
        faces=src[faces]
        mask=np.unique(src[mask])
    edges=np.sort(np.searchsorted(mask,faces[:,[[0,1],[1,2],[2,0]]].reshape(-1,2)))
    unique,count=np.unique(edges,axis=0,return_counts=True)
    links=coo_matrix((np.ones(len(edges)),edges.T),shape=(len(mask),)*2)
    assert (count==2).all() and connected_components(links,directed=False)[0]==1
    assert len(mask)-len(unique)+len(faces)==2
    print(s,len(mask),'vertices',len(faces),'triangles, single closed component, Euler 2')
v=frame('Standing',0)[0]*1000
print('thumb to forefingers vertices mm', cKDTree(v[np.isin(parts,['Rdigit0','Rdigit1'])]).query(v[parts=='Rdigit4'])[0].min())
index=F[(parts[F]=='Rdigit0').all(1)]
gap=Tree(v,index).near(v[parts=='Rdigit4'])[0].min()
print('thumb to index surface mm',gap)
assert 0<=gap<.5
t,m=g.world('Attack')
xyz=lambda k:m[k][:,:3,3]
sh=xyz('B_R_UpperArm')
up=unit(xyz('B_R_Forearm')-sh)
lo=unit(xyz('B_R_Hand')-xyz('B_R_Forearm'))
elbow=np.degrees(np.arccos(np.clip((up*lo).sum(1),-1,1)))
axis=m['Sword'][:,:3,1]
print('k   elbow flex  shaft pitch yaw  elbow wrt shoulder   tip  speed  pelvis x')
tip=(m['Sword']@np.r_[cv[np.linalg.norm(cv,axis=1).argmax()],1])[:,:3]
speed=np.r_[0,np.linalg.norm(np.diff(tip,axis=0),axis=1)*30]
assert 80<elbow[12]<100 and elbow[20]<50
assert tip[12,2]<-.6 and (xyz("B_R_Forearm")-sh)[12,2]<-.1
assert abs(tip[20,0])<.01 and tip[20,1]>1.05 and abs(axis[20,1])<np.sin(np.radians(1))
assert speed[23:28].min()>1 and tip[26,0]>.25
for k in range(6,29):
    print(k,round(elbow[k],1),round(np.degrees(np.arcsin(axis[k,1])),1),round(np.degrees(np.arctan2(axis[k,0],axis[k,2])),1),
          (xyz('B_R_Forearm')-sh)[k].round(3),tip[k].round(3),round(speed[k],2),round(xyz('B_Pelvis')[k,0],3))
for c in ('Walking','Jog'):
    t,m=g.world(c)
    A=m['B_Spine2'][:,:3,:3]
    print(c,'pitch',np.degrees(np.arcsin(-A[:,1,2])).mean(),'yaw range',np.ptp(np.degrees(np.arctan2(A[:,0,2],A[:,2,2]))))
for i in [0,5,7,9,13,19]:
    v,n,M=frame('Hit',i/19)
    p=v[parts=='beard']@M['B_Head'][:3,0]
    print('Hit',i,'lock spread mm',round(np.ptp(p)*1000,1))
