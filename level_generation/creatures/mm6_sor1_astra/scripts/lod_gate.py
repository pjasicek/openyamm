"""Verify the shell and the closed hand on each independent reduction."""
from review4 import *
from scipy.spatial import cKDTree
from audit import width
if 's4b' in sys.argv:out=P/'review/s4b'
report=[]
cache={}
for lv in range(4):
    a,t,mats=meshes(body,lv)[0]
    dist,ix=cKDTree(V).query(a['POSITION']@C.T*1000)
    assert np.max(dist)<.001 and np.array_equal(a['JOINTS_0'],joints[ix])
    assert np.allclose(a['WEIGHTS_0'],weight[ix])
    orig=ix[t]
    # The free collapse erased the chest V even with the whole skirt intact.
    strip=np.unique(tri[(tags=='Brocade')&(tri[:,0]<s['legStart'])])
    col=texture(body,mats[2])[0]
    bands=[]
    for side in (-1,1):
        ids=np.isin(orig,strip[V[strip,0]*side>0]).all(1)
        rgb=sample(col,a['TEXCOORD_0'][t[ids]].mean(1))
        warm=int(np.sum(rgb[:,0]-rgb[:,2]>.2))
        assert len(rgb)>=6 and warm>=len(rgb)-1,(lv,side,rgb)
        bands.append(dict(faces=len(rgb),red_gold=warm))
    shell=orig[((orig>=s['legEnd'])&(orig<s['arms'])).all(1)]
    cache[str(lv)]=shell
    edges=np.vstack([shell[:,[j,j-1]] for j in range(3)]).T
    hip={}
    for role in ['Standing','Walking','Jog']:
        spans=[]
        times=m.clip_times(role)
        for t0 in np.unique(np.r_[times,np.linspace(0,times[-1],41)]) if role!='Standing' else [0]:
            world=m.world(m.sample(role,t0))
            pose=world[m.joints]@m.inverse_binds
            xyz=np.zeros_like(V)
            mat=np.einsum('nk,nkij->nij',a['WEIGHTS_0'],pose[a['JOINTS_0'].astype(int),:3])
            xyz[ix]=np.einsum('nij,nj->ni',mat,np.c_[a['POSITION'],np.ones(len(ix))])@C.T*1000
            spans.append(width(xyz,world[index['Pelvis'],0,3]*1000,edges))
        if role=='Standing':rest=spans[0]
        else:
            hip[role]=(np.max(spans,axis=0)-rest).round(3).tolist()
            print('Hip growth mm',lv,role,hip[role],flush=True)
            assert max(hip[role])<=10
    pairs=np.sort(np.vstack([shell[:,[j,j-1]] for j in range(3)]),axis=1)
    assert np.all(np.unique(pairs,axis=0,return_counts=True)[1]==2)
    assert all(np.isin(orig,r).all(1).sum()>=4 for r in s['roses'])
    f=orig[((orig>=s['sleeve'][-1][0]+offset)&(orig<s['armEnd'])).all(1)]
    g=load_clip('Standing')[0]
    shaft=g[index['B_Staff']]@bind[index['B_Staff']]
    grip=apply(np.linalg.inv(shaft),skinning(g))[f,:2]
    d=np.roll(grip,1,1)-grip
    u=(-np.sum(grip*d,axis=2)/np.maximum(1e-10,(d*d).sum(2))).clip(0,1)
    r=np.linalg.norm(grip+d*u[:,:,None],axis=-1)-13.8
    assert r.min()>0
    a,tf,_=meshes(body,lv)[1]
    dist,head=cKDTree(V).query(a['POSITION']@C.T*1000)
    assert np.max(dist)<.001 and np.allclose(a['WEIGHTS_0'],weight[head])
    assert np.array_equal(a['JOINTS_0'],joints[head])
    a,ts,_=meshes(staff4,lv)[0]
    prop=a['POSITION']@C.T*1000
    top=prop[prop[:,2]>639.5]
    center=(top.min(0)+top.max(0))*.5
    assert np.max(np.abs(center-[0,0,675]))<3
    crown=float(np.max(skinning(g,head)[:,2]))
    if lv==0:reference=crown
    print(lv,len(shell),len(f),r.min(),crown,center,flush=True)
    report.append(dict(hip_growth_mm=hip,chest_bands=bands,robe=len(shell),fist=len(f),grip_clearance_mm=r.min(),gem_bounds_center_mm=center.tolist(),
                       head_top_delta_mm=crown-reference))
np.savez(work/'shells.npz',**cache)
(out/'lod_gate.json').write_text(json.dumps(report,indent=2))
