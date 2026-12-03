"""Fit the Clan Soldier hierarchy and rest frames to the backed-up swordsman, retaining his individual gauntlet joints."""
from common import *
import json
from scipy.optimize import least_squares
g=Glb(BODY); m=Model(g); old=m.world({}); posed=m.world(m.sample('Standing',0))
d=Glb(DONOR); donor=Model(d); dw=donor.world({}); dn=names(d); bn=names(g)
nodes=g.json['nodes']; skin=g.json['skins'][0]; joints=skin['joints']; prefix='Bip01 '
mapped={k.replace('B_','Bip01 ',1).replace('_',' '):v for k,v in bn.items() if k.startswith('B_') and 'Finger' not in k and 'Twist' not in k}
for k,i in mapped.items(): nodes[i]['name']=k
# Insert the missing upper spine and Clan Soldier root, preserving all skin palette indices.
for k in ('Bip01 Spine3','Scene Root'):
    mapped[k]=len(nodes); nodes.append({'name':k}); joints.append(mapped[k])
parents=list(m.parent)+[-1,-1]
for k,i in mapped.items():
    di=dn[k]; j=donor.parent[di]
    parents[i]=mapped[d.json['nodes'][j]['name']] if j>=0 else bn['Rig']
for n in nodes: n.pop('children',None)
for i,p in enumerate(parents):
    if p>=0: nodes[p].setdefault('children',[]).append(i)
world=np.concatenate([old,np.repeat(np.eye(4)[None],2,axis=0)])
world[mapped['Bip01 Spine3'],:3,3]=(old[53,:3,3]+old[30,:3,3])/2
for k,i in mapped.items(): world[i,:3,:3]=dw[dn[k],:3,:3]
def vec(w,ix,start,end): return w[ix[end],:3,3]-w[ix[start],:3,3]
for s in ('R','L'):
    p=prefix+s+' '
    for a,b in [('Clavicle','UpperArm'),('UpperArm','Forearm'),('Forearm','Hand'),('Thigh','Calf'),('Calf','Foot'),('Foot','Toe0')]:
        va=vec(dw,dn,p+a,p+b); vb=vec(world,mapped,p+a,p+b)
        if a=='Foot': va[1]=0; vb[1]=0
        D=swing(va,vb)
        world[mapped[p+a],:3,:3]=D@dw[dn[p+a],:3,:3]
        if a=='Foot': world[mapped[p+b],:3,:3]=D@dw[dn[p+b],:3,:3]
    if s=='R':
        # The MM7 weapon is +Y in socket space. Fit both its blade and the wrist-to-grip ray.
        donor_tip=donor.primitives[2]['positions'][np.argmax(donor.primitives[2]['positions'][:,2])]
        hand=mapped[p+'Hand']; socket=bn['Sword']
        D=basis(old[socket,:3,1],old[socket,:3,3]-old[hand,:3,3]) @ basis(donor_tip-dw[dn['Ybasesword'],:3,3],vec(dw,dn,p+'Hand','Ybasesword')).T
    else:
        D=swing(vec(dw,dn,p+'Hand',p+'Finger1'),old[bn['B_L_Finger2'],:3,3]-old[bn['B_L_Hand'],:3,3])
    world[mapped[p+'Hand'],:3,:3]=D@dw[dn[p+'Hand'],:3,:3]
# Form the fixed grasp in the bind pose. Skin-and-joint transforms match on all four LODs.
hand=bn['B_R_Hand']; inv_hand=old[hand]@np.linalg.inv(posed[hand])
fingers=[i for k,i in bn.items() if k.startswith('B_R_Finger')]
for i in fingers: world[i]=inv_hand@posed[i]
p=m.primitives[0]; palette_indices=np.array(m.joints[:57]); dominant=palette_indices[p['joints'][np.arange(len(p['weights'])),p['weights'].argmax(1)]]
thumb=[bn[x] for x in ('B_R_Finger0','B_R_Finger0.001','B_R_Finger0.002')]
# Move distal pad into contact with the grip, preserving both segment lengths.
pad=p['positions'][dominant==thumb[-1]]
tip=pad[np.linalg.norm(pad-old[thumb[-1],:3,3],axis=1).argmax()]
tip0=(world[thumb[-1]]@np.linalg.inv(old[thumb[-1]])@np.r_[tip,1])[:3]
sock=world[bn['Sword']]; axis=unit(sock[:3,1]); center=sock[:3,3]
def thumb_solution(x):
    G=np.eye(4); mats=[]
    for j,angle in zip(thumb[:2],x.reshape(2,3)):
        F=np.eye(4); F[:3,:3]=Rotation.from_rotvec(angle).as_matrix()
        G=G@world[j]@F@np.linalg.inv(world[j]); mats.append(G.copy())
    return mats,(G@np.r_[tip0,1])[:3]
def thumb_loss(x):
    _,pt=thumb_solution(x); radial=np.linalg.norm(np.cross(pt-center,axis))
    return np.r_[radial-.014, x*.003]
sol=least_squares(thumb_loss,np.zeros(6),bounds=(-.45,.45)); shifts,tip1=thumb_solution(sol.x)
for j,T in zip(thumb,[*shifts,shifts[-1]]): world[j]=T@world[j]
# Close the four fingertips around the 13 mm leather shaft. Move only their distal two hinges.
for digit in range(1,5):
    key=f'B_R_Finger{digit}'
    ids=[bn[key+k] for k in ('','1','2')]
    j=ids[-1]; points=p['positions'][dominant==j]
    local_dir=unit(old[j,:3,3]-old[ids[1],:3,3])
    proj=(points-old[j,:3,3])@local_dir
    pad=points[proj>=np.quantile(proj,.75)].mean(0)
    pad=(world[j]@np.linalg.inv(old[j])@np.r_[pad,1])[:3]
    rest=world[ids].copy()
    def close(x):
        G=np.eye(4); matrices=[]
        for bone,angle in zip(rest[1:],x):
            rot=Rotation.from_rotvec(axis*angle).as_matrix()
            A=np.eye(4); A[:3,:3]=rot; A[:3,3]=bone[:3,3]-rot@bone[:3,3]
            G=G@A; matrices.append(G@bone)
        pt=(G@np.r_[pad,1])[:3]
        return matrices,np.linalg.norm(np.cross(pt-center,axis))
    angles=least_squares(lambda x:np.r_[close(x)[1]-.0185,x*.0018],[.08,.12],bounds=([-.35,-.3],[.75,.95])).x
    mats,radius=close(angles); world[ids[1:]]=mats
    print(key,'pad centre mm',round(radius*1000,1))
newpose=np.repeat(np.eye(4)[None],57,axis=0)
for i in fingers: newpose[joints.index(i)]=world[i]@np.linalg.inv(old[i])
# Repair tension at the index/middle web locally. Weld UV-seam copies during length projection.
for mesh in g.json['meshes']:
    pr=mesh['primitives'][0]; attr=pr['attributes']; P=g.accessor(attr['POSITION']).astype(float)
    if 'JOINTS_0' not in attr: continue
    J=g.accessor(attr['JOINTS_0']).astype(int); W=g.accessor(attr['WEIGHTS_0']); W=W/W.sum(1,keepdims=True)
    tf=np.einsum('nk,nkij->nij',W,newpose[J]); Q=np.einsum('nij,nj->ni',tf[:,:3,:3],P)+tf[:,:3,3]
    N=unit(np.einsum('nij,nj->ni',tf[:,:3,:3],g.accessor(attr['NORMAL']))) if 'NORMAL' in attr else None
    F=g.accessor(pr['indices']).astype(int).reshape(-1,3)
    _,idx,inv=np.unique(P.round(6),axis=0,return_index=True,return_inverse=True)
    uu=Q[idx].copy(); orig=P[idx]; t=inv[F]; edges=np.unique(np.sort(np.vstack((t[:,[0,1]],t[:,[1,2]],t[:,[2,0]])),axis=1),axis=0)
    a,b=edges.T; restlen=np.linalg.norm(orig[a]-orig[b],axis=1)
    active=(orig[a,0]<-.32)&(orig[a,1]<.90)&(restlen>1e-5)
    a,b,restlen=a[active],b[active],restlen[active]
    for _ in range(90):
        v=uu[a]-uu[b]; l=np.linalg.norm(v,axis=1)
        correction=.41*unit(v)*np.maximum(0,l-1.42*restlen)[:,None]
        changes=np.zeros_like(uu); np.add.at(changes,a,-correction); np.add.at(changes,b,correction)
        count=np.bincount(np.r_[a,b],weights=np.tile(l>1.42*restlen,2),minlength=len(uu))
        uu+=changes/np.maximum(count,1)[:,None]
    Q+= (uu-Q[idx])[inv]
    attr['POSITION']=g.append_accessor(Q,'VEC3')
    if N is not None: attr['NORMAL']=g.append_accessor(N,'VEC3')
    if mesh is g.json['meshes'][0]:
        print('right hand edge max after correction',max(np.linalg.norm(uu[a]-uu[b],axis=1)/restlen))
for i,n in enumerate(nodes): trs(n,np.linalg.solve(world[parents[i]],world[i]) if parents[i]>=0 else world[i])
skin['inverseBindMatrices']=g.append_accessor(np.linalg.inv(world[joints]).transpose(0,2,1).reshape(-1,16),'MAT4')
g.json['animations']=[]
g.write(ROOT/'work/fitted.glb')
assert np.max(np.abs(Model(g).world({})[joints]@Model(g).inverse_binds-np.eye(4)))<1e-5
print('thumb end radial mm',np.linalg.norm(np.cross(tip0-center,axis))*1000,'->',np.linalg.norm(np.cross(tip1-center,axis))*1000)
