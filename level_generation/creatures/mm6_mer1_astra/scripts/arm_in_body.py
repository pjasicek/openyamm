"""arm_in_body.py <clip> <impact> (written for mm8_m460_opus; the column "wrist bend" is relative to the bone axes, not to a straight wrist). Arm against torso in the cleric's clips: signed depth of arm skin inside the robe/torso, elbow against the chest in chest axes, wrist angles."""
import sys, re
from pathlib import Path
src=(Path(__file__).parent/'strike.py').read_text().split("rows=[]")[0]
clip=sys.argv[1]; imp=sys.argv[2]; sys.argv=['x','mm6_mer1_astra','mm6_mer1.glb','mm6_mer1_club_astra.glb','R',imp,clip,'Club']; exec(src)
F=[];off=0
for p in j['meshes'][n0['mesh']]['primitives']:
    f=acc(j,buf,p['indices'])[:,0].astype(int).reshape(-1,3)+off; off+=j['accessors'][p['attributes']['POSITION']]['count']; F.append(f)
F=np.vstack(F)
pos=lambda k,b:Y(P[k][nm[b]][:3,3]); rot=lambda k,b:P[k][nm[b]][:3,:3]/np.linalg.norm(P[k][nm[b]][:3,:3],axis=0)
rel=lambda k,a,b:np.degrees(Ro.from_matrix(rot(k,a).T@rot(k,b)).magnitude())
tor=np.array([o in('B_Spine','B_Spine1','B_Spine2','B_Pelvis','B_Belly') for o in own]); arm=isin('R_UpperArm','R_Forearm','R_Elbow','R_Hand')
print(clip,'x = his left, y = forward, z = up. chest frame: elbow relative to shoulder. in = arm vertices (from 9 cm below the shoulder joint) nearer to the body axis than the torso skin; depth in cm')
print(' f    t | elbow-shoulder x  y  z | shoulder x | hand x y z | wrist bend  elbow bend | clavicle | wU wF wB | arm in torso: n  max cm | tip x y z  off')
# Keep the original estimate, and identify which part of the continuous sleeve it selects.
parts=json.loads((D.parent/'work/mesh.json').read_text())[1]
labels=np.concatenate([np.repeat(k,len(v)) for k,v,*_ in parts[:-1]])
labels=labels.astype('U12')
labels[np.flatnonzero(labels=='Doublet')[-588:-294]]='R_Sleeve'
sewn=np.flatnonzero(labels=='R_Sleeve')[:70]
# Each GLB vertex on a UV island refers back to one cage vertex.
original=np.full(len(V),-1)
for key,faces in zip(('Body','Head'),np.split(F,[len(np.load(D.parent/'work/frozen/Body.npz')['ids'])])):
    q=np.load(D.parent/f'work/frozen/{key}.npz')
    tri=q['original'][q['f']]
    original[faces]=tri
    assert np.array_equal(original[faces],tri)
assert original.min()==0 and len(np.unique(original))==len(labels)
labels=labels[original]
seam=np.flatnonzero(np.isin(original,sewn))
from collections import Counter
flags=Counter()
hits=outside=0
pt=None; from scipy.spatial import cKDTree
for k,t in enumerate(times):
    X=sk_(k); sh,el=pos(k,'B_R_UpperArm'),pos(k,'B_R_Forearm'); ha=pos(k,'B_R_Hand'); a=arm&(((X-sh)@((el-sh)/np.linalg.norm(el-sh)))>.09)
    tf=F[tor[F].all(1)]; tr=X[tf]; cen=tr.mean(1); nn=np.cross(tr[:,1]-tr[:,0],tr[:,2]-tr[:,0]); nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-9)
    ax=cKDTree(np.array([pos(k,'B_Pelvis')*(1-u)+pos(k,'B_Spine2')*u for u in np.linspace(0,1,9)])); c0=ax.data[ax.query(cen)[1]]; s=np.sign(((cen-c0)*nn).sum(1)); nn*=s[:,None]     # normals outwards
    d,i=cKDTree(cen).query(X[a]); sg=((X[a]-cen[i])*nn[i]).sum(1); inn=(sg<-.004)&(d<.12)
    for vi,fi in zip(np.flatnonzero(a)[inn],i[inn]):
        target=labels[tf[fi,0]]
        flags[(str(labels[vi]),str(target))]+=1
        from near import Tree
        trunk=Tree(X,F[(labels[F]=='Doublet').all(1)])
        gap=trunk.near(X[vi:vi+1])[0][0]*1000
        print(f'RECHECK {clip} {k} sleeve vertex {original[vi]} nearest torso surface {gap:.2f} mm')
    hits+=int(inn.sum())
    outside+=int((~np.isin(np.flatnonzero(a)[inn],seam)).sum())
    M=P[k][nm['Club']]; e2=sorted([Y((M@[*tipl,1])[:3]),Y((M@[*buttl,1])[:3])],key=lambda v:-v[2]) if k==0 else None
    T_,B_=Y((M@[*tipl,1])[:3]),Y((M@[*buttl,1])[:3]); 
    if k==0: sw=False
    if sw: T_,B_=B_,T_
    dd=(T_-B_)/np.linalg.norm(T_-B_); w=lambda b:np.degrees(Ro.from_matrix(rot(k,b)@rot(k-1,b).T).magnitude())*30 if k else 0
    ub,fb=(el-sh)/np.linalg.norm(el-sh),(ha-el)/np.linalg.norm(ha-el)
    print(f"{k:2d} {t:5.2f}{'*' if abs(t-imp)<.017 else ' '}| {' '.join(f'{x*100:4.0f}' for x in el-sh)} | {sh[0]*100:4.0f} | {' '.join(f'{x:5.2f}' for x in ha)} | {rel(k,'B_R_ForearmTwist','B_R_Hand'):4.0f} {np.degrees(np.arccos(ub@fb)):4.0f} | {rel(k,'B_Spine2','B_R_Clavicle')-rel(0,'B_Spine2','B_R_Clavicle'):4.0f} | {w('B_R_UpperArm'):4.0f} {w('B_R_Forearm'):4.0f} {w('Club'):4.0f} | {inn.sum():4d} {(-sg[inn].min()*100 if inn.any() else 0):4.1f} | {' '.join(f'{x:5.2f}' for x in T_)} {np.degrees(np.arccos(np.clip(dd[1],-1,1))):4.0f}")
print('FLAGS',clip,hits,'outside gold shoulder seam',outside,flags.most_common())
