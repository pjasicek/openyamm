"""arm_in_body.py <clip> <impact> (written for mm8_m460_opus; the column "wrist bend" is relative to the bone axes, not to a straight wrist). Arm against torso in the cleric's clips: signed depth of arm skin inside the robe/torso, elbow against the chest in chest axes, wrist angles."""
import sys, re
src=open('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m214_astra/scripts/attack_energy.py').read().split("rows=[]")[0]
clip=sys.argv[1]; imp=sys.argv[2]; side=sys.argv[3]; sys.argv=['x','mm7_m214_astra','mm7_m214_astra.glb','embedded',side,imp,clip,'Bow']; exec(src)
F=[];off=0
materials=[]
for p in j['meshes'][n0['mesh']]['primitives']:
    materials.extend([j['materials'][p['material']]['name']] * (j['accessors'][p['indices']]['count']//3))
    f=acc(j,buf,p['indices'])[:,0].astype(int).reshape(-1,3)+off; off+=j['accessors'][p['attributes']['POSITION']]['count']; F.append(f)
F=np.vstack(F)
if FINAL:
    rig=np.load(C/pr/'work/rig.npz')
    indices=np.concatenate([np.load(C/pr/f'work/geo_{k}.npz')['tri'] for k in ('Body','Head')])
    materials=rig['mats'][rig['mat'][indices]]
    assert len(F)==len(materials)
pos=lambda k,b:Y(P[k][nm[b]][:3,3]); rot=lambda k,b:P[k][nm[b]][:3,:3]/np.linalg.norm(P[k][nm[b]][:3,:3],axis=0)
rel=lambda k,a,b:np.degrees(Ro.from_matrix(rot(k,a).T@rot(k,b)).magnitude())
tor=np.array([o in('B_Spine','B_Spine1','B_Spine1','B_Pelvis') for o in own]); arm=isin(f'{side}_Finger',f'{side}_UpperArm',f'{side}_Forearm',f'{side}_Elbow',f'{side}_Radius',f'{side}_Hand')
print(clip,'x = her left, y = forward, z = up. chest frame: elbow relative to shoulder. in = arm vertices (from 9 cm below the shoulder joint) nearer to the body axis than the torso skin; depth in cm')
print(' f    t | elbow-shoulder x  y  z | shoulder x | hand x y z | wrist bend  elbow bend | clavicle | wU wF wB | arm in torso: n  max cm | tip x y z  off')
pt=None; from scipy.spatial import cKDTree
for k,t in enumerate(times):
    X=sk_(k); sh,el=pos(k,f'B_{side}_UpperArm'),pos(k,f'B_{side}_Forearm'); ha=pos(k,f'B_{side}_Hand'); a=arm&(((X-sh)@((el-sh)/np.linalg.norm(el-sh)))>.09)
    tf=F[tor[F].all(1)]; tr=X[tf]; cen=tr.mean(1); nn=np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)
    ax=cKDTree(np.array([pos(k,'B_Pelvis')*(1-u)+pos(k,'B_Spine1')*u for u in np.linspace(0,1,9)])); c0=ax.data[ax.query(cen)[1]]; s=np.sign(((cen-c0)*nn).sum(1)); nn*=s[:,None]     # normals outwards
    d,i=cKDTree(cen).query(X[a]); sg=((X[a]-cen[i])*nn[i]).sum(1); inn=(sg<-.004)&(d<.12)
    if inn.any():
        selected=np.asarray(materials)[tor[F].all(1)][i[inn]]
        print('projected onto',k,np.unique(selected,return_counts=True))
    M=P[k][nm['Bow']]; e2=sorted([Y((M@[*tipl,1])[:3]),Y((M@[*buttl,1])[:3])],key=lambda v:-v[2]) if k==0 else None
    T_,B_=Y((M@[*tipl,1])[:3]),Y((M@[*buttl,1])[:3]); 
    if k==0: sw=T_[2]<B_[2]
    if sw: T_,B_=B_,T_
    dd=(T_-B_)/np.linalg.norm(T_-B_); w=lambda b:np.degrees(Ro.from_matrix(rot(k,b)@rot(k-1,b).T).magnitude())*30 if k else 0
    ub,fb=(el-sh)/np.linalg.norm(el-sh),(ha-el)/np.linalg.norm(ha-el)
    print(f"{k:2d} {t:5.2f}{'*' if abs(t-imp)<.017 else ' '}| {' '.join(f'{x*100:4.0f}' for x in el-sh)} | {sh[0]*100:4.0f} | {' '.join(f'{x:5.2f}' for x in ha)} | {rel(k,f'B_{side}_ForearmTwist',f'B_{side}_Hand'):4.0f} {np.degrees(np.arccos(ub@fb)):4.0f} | {rel(k,'B_Spine1',f'B_{side}_Clavicle')-rel(0,'B_Spine1',f'B_{side}_Clavicle'):4.0f} | {w(f'B_{side}_UpperArm'):4.0f} {w(f'B_{side}_Forearm'):4.0f} {w('Bow'):4.0f} | {inn.sum():4d} {(-sg[inn].min()*100 if inn.any() else 0):4.1f} | {' '.join(f'{x:5.2f}' for x in T_)} {np.degrees(np.arccos(np.clip(dd[1],-1,1))):4.0f}")
