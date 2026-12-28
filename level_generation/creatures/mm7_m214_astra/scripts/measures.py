from film import *
from motion import bend,ix,BR
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation
from collections import Counter
import hashlib
from fk import MODEL
print('SHA256',hashlib.sha256(MODEL.read_bytes()).hexdigest())
print('vertices triangles bones influences',len(V),len(T),len(names),(W>0).sum(1).max())
print('triangles',dict(Counter(g['mats'][g['mat']].tolist())))
parts=g['parts'][g['part']]
E=np.unique(np.sort(T[:,[0,1,1,2,2,0]].reshape(-1,2),1),axis=0,return_counts=True)
print('edges times used',Counter(E[1].tolist()))
tri=T[~np.isin(parts[T[:,0]],['Arrow.live','Bow','String'])]
a,b=np.unique(np.sort(tri[:,[0,1,1,2,2,0]].reshape(-1,2),1),axis=0).T
l=np.linalg.norm(V[a]-V[b],axis=1)
a,b,l=a[l>.002],b[l>.002],l[l>.002]
print('triangles by majority vertex part (first for ties)',dict(Counter(
    np.where(parts[T[:,1]]==parts[T[:,2]],parts[T[:,1]],parts[T[:,0]]).tolist())))
# Track cross-sections cut in bind space. Measure the narrowest span in each
# deformed ring's best-fit plane so elbow flexion alone does not foreshorten it.
t=np.arange(90)*np.pi/90
directions=np.array([np.cos(t),np.sin(t)])
def diameters(x):
    y=x-x.mean(axis=1,keepdims=True)
    basis=np.linalg.svd(y,full_matrices=False)[2][:,:2]
    return np.ptp(y@basis.transpose(0,2,1)@directions,axis=1).min(axis=1)
assert np.allclose(diameters(np.c_[np.cos(2*t),np.sin(2*t),t*0][None]),2,atol=.002)
cuts={}
for side in 'LR':
    elbow,wrist=[g['pos'][ix['B_'+side+'_'+joint]] for joint in ('Forearm','Hand')]
    axis=unit(wrist-elbow)
    edges=E[0][np.isin(parts[E[0]],['Arm.'+side,'Mail.'+side]).all(axis=1)]
    for mm in range(-30,231,10):
        d=(V-elbow)@axis-mm/1000
        i,j=edges[(d[edges[:,0]]>0)!=(d[edges[:,1]]>0)].T
        assert len(i)>=6
        cuts[side,mm]=(i,j,(d[i]/(d[i]-d[j]))[:,None])
total=0
for c in 'Standing Walk2 Jog Hit Attack Fidget Death Dead Walking Running'.split():
    v,J=frames(c)
    total+=len(v)
    widths={'L':[],'R':[]}
    for (side,mm),(i,j,fraction) in cuts.items():
        ring=np.vstack([V[None,i],v[:,i]])*(1-fraction)+np.vstack([V[None,j],v[:,j]])*fraction
        span=diameters(ring)*1000
        k=span[1:].argmin()+1
        widths[side].append((round(float(100*span[k]/span[0]),2),int(k-1),mm,*np.round(span[[0,k]],2).tolist()))
    print(c,'min arm width % / key / cut from elbow mm / rest and posed mm',*[min(widths[s]) for s in 'LR'])
    R=np.stack([J[n][:,:,:3] for n in names],1)
    wmax=[]
    for s in 'LR':
        h=R[:,ix[f'B_{s}_Hand']]
        wmax.append((float(bend(R,s).max()),float(np.degrees(Rotation.from_matrix(h[1:]@h[:-1].transpose(0,2,1)).magnitude()).max())))
    stretch=np.linalg.norm(v[:,a]-v[:,b],axis=-1)/l
    allz=v[:,parts!='Arrow.live',2]
    print(c,len(v), 'z min / max-low mm',round(allz.min()*1000,3),round(allz.min(1).max()*1000,3),
          'wrist bend/step L R',np.round(wmax,2).tolist(),'edge ratio p1,99,max',np.round(np.percentile(stretch,[1,99,100]),3))
    def xyz(j): return J['B_'+j][:,:,3]
    def hinge(a,b,c):
        dot=(unit(a-b)*unit(c-b)).sum(-1)
        return np.degrees(np.arccos(dot.clip(-1,1)))
    if c in ('Jog','Running','Attack'):
        sl=slice(12,20) if c!='Attack' else slice(37,48)
        angle=hinge(*[xyz('R_'+b) for b in ('UpperArm','Forearm','Hand')])[sl]
        print('  R included elbow angle / wrist height mm',np.round([angle.min(),angle.max(),*np.percentile(1000*xyz('R_Hand')[sl,2],[0,100])],2))
    if c=='Standing':
        print('  ankle separation x mm',1000*(xyz('L_Foot')-xyz('R_Foot'))[0,0])
        print('  lead mm',1000*(xyz('R_Foot')-xyz('L_Foot'))[0,1])
        print('  hip and shoulder rises L-R mm',[(xyz('L_'+n)-xyz('R_'+n))[0,2]*1000 for n in ('Thigh','UpperArm')])
        print('  posed width and depth at pockets mm',np.ptp(v[0,np.isin(parts,['Pocket.L','Pocket.R','Leg.L','Leg.R'])&(abs(V[:,2]-.85)<.026)],axis=0)*1000)
        for s in 'LR':
            ang=hinge(*[xyz(s+'_'+k) for k in ('Thigh','Calf','Foot')])
            print('  knee included angle range',s,ang.min(),ang.max())
        start=v[0]
        crown=start[parts=='Head',2].max()
        chin=start[(parts=='Head')&(V[:,1]<-.081),2].min()
        shoulders=start[np.isin(parts,['Arm.L','Arm.R'])&(start[:,2]>1.336),0]
        waist=start[(np.abs(V[:,0])<.009)&(V[:,1]<-.092)&(V[:,2]>.93)&(V[:,2]<.96),2]
        knee=np.mean([J['B_'+s+'_Calf'][0,2,3] for s in 'LR'])
        print('  crown mm',round(crown*1000,1),'head, outer shoulders, belt centre, knee as % of height',
              np.round(np.array([crown-chin,np.ptp(shoulders),np.mean(waist),knee])*100/crown,2))

    if c in ('Attack','Fidget','Hit','Death'):
        sel=parts!='Arrow.live'
        print('  pose delta mm',np.round([np.linalg.norm((v[i]-start)[sel],axis=1).max()*1000 for i in [0,-1]],2))
    if c=='Attack':
        for s in 'LR':
            sep=[cKDTree(p[parts=='Head']).query(p[np.isin(parts,['Hand.'+s,'Mail.'+s])])[0].min()*1000 for p in v]
            print('  hand/forearm to head mm',s,min(sep),np.argmin(sep))
        print('  visible',np.flatnonzero(np.linalg.norm(J['Arrow'][:,:,2],axis=1)>.01).tolist())
        print('  max socket offset m',np.linalg.norm(J['Arrow'][:,:,3]-J['Socket_Arrow_Release'][:,:,3],axis=1).max())
        print('  release in body axes, XYZ mm')
        for k in ['B_R_UpperArm','B_R_Forearm','B_R_Hand','BowNock','Bow','B_L_Hand','B_L_Forearm','B_L_UpperArm']:
            print(k,np.round(J[k][33,:,3]*1000,2))
        print('  bow bottom, top, nock travel relative to bow mm')
        for n in ['BowBottom','BowTop','BowNock']:
            q=np.einsum('tji,tj->ti',J['Bow'][:,:,:3],J[n][:,:,3]-J['Bow'][:,:,3])
            print(n,np.round(q[[0,33,34,35]]*1000,2).tolist())
        for s in 'LR':
            f,k=[J['B_'+s+'_'+j][:,:,3] for j in ('Foot','Calf')]
            toe=J['B_'+s+'_Toe0'][:,:,:3]
            width=np.einsum('tij,j->ti',toe,BR[ix['B_'+s+'_Toe0']][0])
            d=np.abs(np.sum((k-f)*width,1))
            print('  knee lateral mm in stance',s,np.round(1000*d[13:38].max(),2))
    if c=='Death':
        last=v[-1]
        print('  rest min mm',{k:round(1000*float(last[parts==k,2].min()),2) for k in ['Head','Boot.L','Boot.R','Bow','Quiver','Hand.L','Hand.R']})
        print('  knee heights mm',xyz('L_Calf')[-1,2]*1000,xyz('R_Calf')[-1,2]*1000)
    if c=='Dead': print('  corpse continuity mm',np.max(abs(v-last))*1000)
print('frames',total)
