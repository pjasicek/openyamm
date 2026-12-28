from actor import *
from scipy.spatial.transform import Rotation as Rot
from itertools import product
from scipy.spatial import cKDTree
out=open(O/'checks/turns.txt','w')
indices={n:names.index(n) for n in ['B_Neck','B_Head','HairRoot','HairTip']}
head=ids('B_Head')|ids('Hair')
fixed=~head&~ids('B_Neck')
targets=fixed&(np.isin(tagsV,['Fleece','Doublet','Buckle','CuffL','CuffR','StudL','StudR','Binding'])|ids('B_L_')|ids('B_R_'))
# Exclude the natural neck/head seam from the collision target.
test=F[targets[F].all(1)]
ef=fast.edges(F[head[F].all(1)])
for c in ['Standing','Walking','Jog','Fidget','Attack','Hit']:
    t,W=g.world(c)
    poses=np.stack([W[n] for n in names],1)
    for yaw,pitch in product([45,-45],[25,-25]):
        q=Rot.from_euler('ZX',[yaw,-pitch],degrees=True)
        a=C.T@Rot.from_rotvec(q.as_rotvec()/2).as_matrix()@C
        turns=poses.copy()
        for parent in ['B_Neck','B_Head']:
            base=turns[:,indices[parent],:3,3].copy()
            for n,j in indices.items():
                if n=='B_Neck' and parent!='B_Neck':continue
                turns[:,j,:3,3]=(turns[:,j,:3,3]-base)@a.T+base
                turns[:,j,:3,:3]=a@turns[:,j,:3,:3]
        distances=[];hits=[]
        for i,m in enumerate(turns):
            v=pose(m);propv=prop(W,i)
            distance=cKDTree(np.vstack([v[targets],propv])).query(v[head])[0].min()
            distances.append(distance)
            if distance<.10 and (fast.pierce(v,ef,v,test).any() or fast.pierce(v,ef,propv,pf).any()):
                hits.append(i)
                cut=ef[fast.pierce(v,ef,v,test)]
                print('CONTACT',i,'body',set(tagsV[cut].ravel()),'weapon',fast.pierce(v,ef,propv,pf).sum(),file=out)
                if len(cut):
                    print('nearest',tagsV[targets][cKDTree(v[targets]).query(v[cut[0,0]])[1]],file=out)
        print(c,len(t),yaw,pitch,'min vertex gap mm',round(min(distances)*1000,2),'at',np.argmin(distances),'crossings',hits,file=out,flush=True)
out.close()
