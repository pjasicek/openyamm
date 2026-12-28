"""Blender BVH tests against evaluated GLB triangles. Use joint weights for chained aim."""
import sys
from pathlib import Path
P=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(P/'scripts'))
from fk import G
from mathutils.bvhtree import BVHTree
from mathutils import Quaternion
import numpy as np
from collections import defaultdict
glb=G('',str(P/'work/cand/mm7_m214.glb'))
g=np.load(P/'work/rig.npz')
V,T=g['v'],g['f']
ib=glb.acc(glb.j['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
names=g['names']
W=np.zeros_like(g['w'])
C0=np.array([[1,0,0],[0,0,-1],[0,1,0]])
for i,prim in enumerate(glb.j['meshes'][0]['primitives']):
    v=glb.acc(prim['attributes']['POSITION'])@C0.T
    ix=glb.acc(prim['indices']).ravel()
    if 'TEXCOORD_0' in prim['attributes']:
        ref=np.load(P/('work/frozen/geo_'+['Body','Head'][i]+'.npz'))
        faces=T[ref['tri']]
        ids=np.full(len(v),-1)
        ids[ix]=faces.ravel()
    else:
        faces=T[g['mat']==i]
        ids=np.unique(faces)
    assert ids.min()>=0 and np.array_equal(ids[ix],faces.ravel())
    assert np.allclose(v,V[ids])
    V[ids]=v
    w,j=[glb.acc(prim['attributes'][k]) for k in ['WEIGHTS_0','JOINTS_0']]
    rows,cols=np.nonzero(w)
    W[ids[rows],j[rows,cols]]=w[rows,cols]
assert np.allclose(W,g['w'])
def skin(M):
    A=C0@(M@ib)[:,:3,:]
    return np.einsum('vij,vj->vi',(W@A.reshape(len(names),12)).reshape(-1,3,4),np.c_[V@C0,np.ones(len(V))])
parts=g['parts'][g['part']].astype('U20')
for m_,n_ in (('Tooth','Tooth'),('Pouch','Pouch')):
    q_=np.unique(T[g['mats'][g['mat']]==m_]); q_=q_[parts[q_]!='Quiver']; parts[q_]=n_
groups={'head':['Head'],'neck':['Neck'],'body':['Chest','Skin','Tab'],'hip':['Pouch','Tooth'],
        'trim':['Tooth'],'q':['Arrows','Quiver','Fletching','Feather'],'bow':['Bow'],'s':['String'],'a':['Arrow.live']}
for x in 'LR':
    for k,n in [('upper',['Arm']),('arm',['Mail']),('hand',['Hand']),('leg',['Leg','Pocket','Boot'])]:
        groups[k+x]=[p+'.'+x for p in n]
f={}
tris={}
for key,group in groups.items():
    sel=np.isin(parts,group)
    fi=T[sel[T].sum(1)>=2]
    tris[key]=fi
    ids,inv=np.unique(fi,return_inverse=True)
    f[key]=(ids,inv.reshape(-1,3).tolist())
panel=np.array([mat!='Edge' for mat in g['mats'][g['mat']]])
plain={tuple(row) for row in T[panel]}
def tree(v,k):
    ids,tri=f[k]
    return BVHTree.FromPolygons(v[ids].tolist(),tri,all_triangles=True)
# The collar, trims and armholes aren't closed on their own. Use the complete
# connected torso for the inside test, keeping the raw projection for comparison.
links=defaultdict(set)
for a,b,c in T:
    links[a].update((b,c))
    links[b].update((a,c))
    links[c].update((a,b))
torso_=np.flatnonzero(np.isin(parts,['Chest','Neck']))
shell=T[np.isin(T,torso_).all(1)]
def inside(p,tree):
    # The first crossing from an interior point must be outward.
    d=(.171,1.,.237)
    _,n,_,_=tree.ray_cast(p,d)
    return n is not None and np.dot(n,d)>0
checks={'handR':'body hip legR legL q head neck bow s armL upperL handL','handL':'body hip legR legL q head neck armR upperR',
        'trim':'legL legR','armL':'body hip legL legR q head neck armR upperR','armR':'body hip legR legL q head neck upperL',
        'bow':'body hip legL legR q neck head armL armR upperL upperR',
        's':'body hip legL legR q neck head armL armR upperL upperR handL',
        'a':'body hip legL legR head neck armL armR bow upperL upperR handL',
        'q':'head neck upperR upperL legL legR body hip'}
aims=[(x,y) for x in (-30,30) for y in (-15,15)]
for clip in sys.argv[sys.argv.index('--')+1:]:
    if clip=='quick': continue
    J=glb.world(clip)[1]
    Ms=np.stack([J[n] for n in names],1)
    case=np.flatnonzero(parts=='Quiver')
    base=J['B_Spine1']
    local=np.linalg.inv(base)@J['B_Quiver']
    assert np.abs(local-local[0]).max()<1.e-5
    bow=np.linalg.inv(J['B_L_Hand'])@J['Bow']
    assert np.abs(bow-bow[0]).max()<1.e-5
    hits=defaultdict(list)
    distance=defaultdict(list)
    lo=defaultdict(list)
    for i,M in enumerate(Ms):
        v=skin(M)
        trees={k:tree(v,k) for k in groups}
        for hand,gear in [('handL','bow'),('handR','a')]:
            if gear=='a' and (clip!='Attack' or i<11 or i>33): continue
            match=trees[hand].overlap(trees[gear])
            nearest=[trees[gear].find_nearest(pt) for pt in v[f[hand][0]]]
            depth=max(0.,max(np.dot(np.asarray(q)-pt,np.asarray(n)).item() for pt,(q,n,_,_) in zip(v[f[hand][0]],nearest)))
            distance[hand+' on '+gear+' min gap / deepest mm / pairs'].append((
                i,round(min(r[3] for r in nearest)*1000,3),round(depth*1000,3),len(match)))
        near=[trees['body'].find_nearest(pt) for pt in v[case]]
        gap=min(r[3] for r in near)
        depth=max(np.dot(np.asarray(q)-pt,np.asarray(n)) for pt,(q,n,_,_) in zip(v[case],near))
        hull=BVHTree.FromPolygons(v.tolist(),shell.tolist(),all_triangles=True)
        inner=[hull.find_nearest(pt)[3]*1000 for pt in v[case] if inside(pt,hull)]
        distance['quiver inside closed shell mm'].append((i,round(max(inner,default=0),3)))
        distance['quiver seat depth mm'].append((i,round(1000*float(depth),3)))
        distance['quiver to vest mm'].append((i,round(1000*gap,3)))
        if clip in ('Jog','Running'):
            gap=min(trees['upperR'].find_nearest(pt)[3] for pt in v[f['q'][0]])
            distance['quiver to right upper arm mm'].append((i,round(1000*gap,3)))
        if clip in ('Walking','Walk2'):
            for j in ('trim','hip','body','legR'):
                d=min(trees[j].find_nearest(pt)[3] for pt in v[np.isin(parts,['Hand.R','Mail.R'])])
                distance['R to '+j+' mm'].append((i,round(1000*d,3)))
        for side in 'LR':
            a,b=(C0@M[np.flatnonzero(names=='B_'+side+'_'+joint)[0],:3,3] for joint in ('UpperArm','Forearm'))
            distal=(v-a)@((b-a)/np.linalg.norm(b-a))>.09
            selected=np.isin(parts,['Arm.'+side,'Mail.'+side,'Hand.'+side])&distal
            near=min(trees['body'].find_nearest(pt)[3] for pt in v[selected])
            distance[side+' distal to chest mm'].append((i,round(1000*near,3)))
            arm=tris['upper'+side]
            # Test even triangles straddling the cut at 90 mm.
            arm=arm[distal[arm].any(1)]
            test=BVHTree.FromPolygons(v.tolist(),arm.tolist(),all_triangles=True)
            match=[(u,r) for u,r in test.overlap(trees['body'])
                   if not set(arm[u])&set(tris['body'][r])]
            if match:
                # The raised roll is sewn to the armhole and crosses edge faces.
                seam=sum(tuple(tris['body'][r]) not in plain for u,r in match)
                if seam: hits['upper'+side+'-roll'].append((i,seam))
                if len(match)>seam: hits['upper'+side+'-chest'].append((i,len(match)-seam))
        if clip=='Attack':
            # The string edges are long. Sample their interiors as well as both tips.
            a,b=v[tris['s'][:,[0,1,1,2,2,0]].reshape(-1,2)].transpose(1,0,2)
            samples=(a[:,None]+(b-a)[:,None]*np.linspace(0,1,65)[None,:,None]).reshape(-1,3)
            gap=min(trees['head'].find_nearest(pt)[3] for pt in samples)
            distance['string samples to head surface mm'].append((i,round(1000*gap,3)))
            for side in 'LR':
                d=min(trees['head'].find_nearest(pt)[3] for pt in v[np.isin(parts,['Hand.'+side,'Mail.'+side])])
                distance[side+' to head surface mm'].append((i,round(1000*d,3)))
        if clip=='Fidget' and 17<=i<=39:
            d=min(trees['bow'].find_nearest(pt)[3] for pt in v[parts=='Hand.R'])
            distance['finger to bow mm'].append((i,round(1000*d,3)))
        for k,r in checks.items():
            if k=='a' and (clip!='Attack' or i<11 or i>33): continue
            for other in r.split():
                match=trees[k].overlap(trees[other])
                if match and k=='trim':
                    # The stems are sewn through the waistband. Track the free lengths separately.
                    match=[(u,r) for u,r in match
                           if V[tris[k][u],2].max() < (.98 if other=='legL' else .966)]
                if match and other=='body':
                    match=[(u,r) for u,r in match if not set(tris[k][u])&set(tris[other][r])]
                if match: hits[k+'-'+other].append((i,len(match)))
        for k in ['bow','legL','legR','s','q','head']:
            lo[k].append(v[f[k][0],2].min())
        if clip in ('Death','Dead') or ('quick' in sys.argv and clip not in ('Attack','Hit','Jog')): continue
        for yaw,pitch in aims:
            B=M.copy()
            Q=Quaternion((0,1,0),np.radians(yaw))@Quaternion((1,0,0),np.radians(-pitch))
            Q.angle/=2
            for j in [3,4]:
                mat=np.eye(4)
                mat[:3,:3]=np.array(Q.to_matrix())
                mat[:3,3]=B[j,:3,3]-mat[:3,:3]@B[j,:3,3]
                B[j:5]=mat@B[j:5]
            v2=skin(B)
            h=tree(v2,'head')
            for k in ('q','armL','armR','bow','handL','handR','s','upperL','upperR','a','neck'):
                if k=='a' and (clip!='Attack' or i<11 or i>33): continue
                match=h.overlap(trees[k] if k!='neck' else tree(v2,k))
                if match: hits['turn'+str((yaw,pitch))+k].append((i,len(match)))
    print(clip,len(Ms),'min mm',{k:round(min(r)*1000,2).item() for k,r in lo.items()})
    print('lowest frames',{k:int(np.argmin(r)) for k,r in lo.items()})
    for k,r in distance.items():
        if ' on ' in k:
            print(k,'nearest',min(r,key=lambda x:x[1]),'deepest',max(r,key=lambda x:x[2]),'keys with contact',sum(x[3]>0 for x in r))
        elif k.startswith('quiver'): print(k,min(r,key=lambda x:x[1]),max(r,key=lambda x:x[1]))
        else: print(k,min(r,key=lambda x:x[1]),r if len(r)<30 else '')
    for k,r in hits.items(): print(k,len(r),max(r,key=lambda x:x[1]),r if len(r)<16 else [r[0],r[-1]])
