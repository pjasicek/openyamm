"""Weights shared by all nine actions. The shoulder cap supplies the half rotation."""
from audition import *
import skeleton
for l,s,_ in hands:
    bone('B_'+l+'_Cap','B_'+l+'_Clavicle',heads['B_'+l+'_UpperArm'])
names=list(heads)
H=np.stack(list(heads.values()))
par=np.array([names.index(p) if p else -1 for p in parents.values()])
skeleton.W=W=np.pad(W,((0,0),(0,2)))
skeleton.names=names
idx=names.index
for i,(l,s,side) in enumerate(hands):
    k='B_'+l+'_'
    arm=section['arms'][i]
    for j,row in enumerate(arm):
        if j<3:
            f=[.10,.47,.86][j]
            bind(row,(ch,.8*(1-f)),(k+'Clavicle',.2*(1-f)),(k+'Cap',f))
        elif j<=4:
            blend(row,k+'Cap',k+'UpperArm',[.89,.98][j-3])
        elif j<=10:bind(row,(k+'UpperArm',1))
        elif j<=14:
            if j<13:blend(row,k+'UpperArm',k+'UpperArmTwist',[.31,1][j-11])
            else:blend(row,k+'UpperArmTwist',k+'Forearm',[.42,.84][j-13])
        elif j<=21:bind(row,(k+'Forearm',1))
    for ids,key in [(part('Armlet'),'UpperArm'),(part('Bracer'),'Forearm')]:
        bind(ids[s*x[ids]>.13],(k+key,1))
    ids=part('Gold')
    ids=ids[s*x[ids]>.135]
    bind(ids[z[ids]>1.155],(k+'UpperArm',1))
    bind(ids[z[ids]<=1.155],(k+'Forearm',1))
    # The upper seat moves with the cap. The rest falls free from this row.
    for j in range(1,4):
        for u in range(1,11):
            a=coat[:,j,10+s*u]
            blend(a,ch,k+'Clavicle',np.clip((abs(x[a])-.056)/.10,0,.94))
# Transfer the supporting triangle's deformation to the contact strip, preserving
# the rest offset on both sides. The first free row blends out over the back.

shell=T[np.isin(G,['Skin','Bodice','Neck','Arm','Leather edge'])]
tris=V[shell]
pinv=np.linalg.pinv((tris[:,1:]-tris[:,:1]).transpose(0,2,1))
for j in range(1,5):
    for col in range(21):
        a,b=coat[:,j,col]
        uv=np.einsum('ijk,ik->ij',pinv,V[b]-tris[:,0])
        coords=np.maximum(0,np.c_[1-uv.sum(1),uv])
        coords/=coords.sum(1,keepdims=True)
        points=np.einsum('ij,ijk->ik',coords,tris)
        hit=norm(points-V[b],axis=1).argmin()
        bary=coords[hit]
        influence=np.maximum(0,bary@W[shell[hit]])
        influence[np.argsort(-influence)[4:]]=0
        W[[a,b]]=influence/influence.sum()

for n,offset in [(0,0),(8,17)]:
    for j in range(3,6):
        for col in range(4):
            blend(coat[:,j,offset+col],f'B_Cloak_{n}_0',f'B_Cloak_{n+1}_0',col/3)
for j in range(4,6):
    for col in range(4,17):
        a,b=between(col,columns)
        blend(coat[:,j,col],f'B_Cloak_{a}_0',f'B_Cloak_{a+1}_0',b)
for rails in section['rails']:
    for rail in rails:
        for i in range(1,len(rail),2):
            u,v=rail[i-1],rail[i+1]
            t=norm(V[rail[i]]-V[u])/norm(V[v]-V[u])
            weights=mix(W[u],W[v],min(t,1.))
            weights[np.argsort(-weights)[4:]]=0
            W[rail[i]]=weights/weights.sum()
# Follow the turn at the complete arch. Let the rest shear out over the back.
hood=np.array(section['Hood'])
for j in range(hood.shape[1]):
    for c in range(15):
        ids=hood[:,j,c]
        rim=V[hood[0,j,0 if c<=7 else -1]]
        dist=norm(V[hood[0,j,c]]-rim)
        u=max(smooth(1-dist/.112),smooth((V[ids,2].mean()-1.36)/.091))
        bind(ids,(head,u),(neck,(1-u)*.58),(ch,(1-u)*.42))
bind(np.r_[part('Roll'),np.ravel(section['arch'])],(head,1))
for side,(l,sign,_) in enumerate(hands):
    for j,row in enumerate(section['waves'][1-side][10:]):
        f=np.clip((1.451-V[row,2])/.155,0,1)
        k='B_'+l+'_Hair'
        bind(row,(head,(1-f)**2),(k+'0',2*(1-f)*f),(k+'1',f*f*(1-f)),(k+'2',f**3))
for group in [('Hair',),('Hood','Hood lining','Neck')]:
    ids=part(*group)
    bind(ids[z[ids]>=1.451],(head,1))
assert len(names)==110 and np.allclose(W.sum(1),1) and np.count_nonzero(W,axis=1).max()<=4
def skin(p,r,ids=slice(None)):
    w=W[ids]
    a=(w@r.reshape(len(H),9)).reshape(-1,3,3)
    return (a@V[ids,:,None])[:,:,0]+w@(p-(r@H[:,:,None])[:,:,0])
