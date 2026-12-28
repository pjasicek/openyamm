"""Validate actual glTF buffers at all levels including seams under every key."""
from film import *
from studio import geometry
original=P/'work/bind_b3'
with np.load(original/'rig.npz') as prev:
    assert np.array_equal(prev['w'][:len(V)],g['w'])
    assert np.array_equal(prev['f'][:len(T)],T)
    delta=1000*(g['v']-prev['v'][:len(V)])
    assert np.all(delta[prev['v'][:len(V),2]<1.39]==0)
    assert np.all(delta[1187]==0)
    print('B3 weights, triangles, outer shoulder and lower body unchanged on retained mesh')
    print('Outer shoulder mm',1000*g['v'][1187])
    shoulder=(prev['v'][:len(V),2]<1.5)&(abs(g['v'][:,0])>.06)
    print('Shoulder height change mm min/max',delta[shoulder,2].min(),delta[shoulder,2].max())
for group in ('Body','Head'):
    file='geo_'+group+'.npz'
    with np.load(original/file) as old,np.load(P/'work'/file) as cur:
        for field in ('f','uv','tri'):
            assert np.array_equal(cur[field],old[field][:len(cur[field])])
        print(group, 'retained UV corners match B3',len(cur['f'])*3)
a=G('',str(P/'work/ready_stop_b3/mm7_m214.glb'))
for j,k in zip(a.j['animations'],glb.j['animations'],strict=True):
    assert j['name']==k['name'] and j['channels']==k['channels']
    for p,r in zip(j['samplers'],k['samplers'],strict=True):
        assert p['interpolation']==r['interpolation']
        for field in ('input','output'):assert np.array_equal(a.acc(p[field]),glb.acc(r[field]))
assert glb.n==a.n
print('Nodes, clips and samplers match B3 ready export',len(glb.n),len(glb.j['animations']))
print('Joints',len(names),'max influences',(W>0).sum(1).max())
assert len(names)<=110 and (W>0).sum(1).max()<=4
source=np.load(P/'work/clips.npz')
layer=np.load(P/'work/stance.npz')
for key in layer.files:
    a,b=source[key],layer[key]
    assert a.shape==b.shape
    clip,channel=key.split('|')
    if channel in ('p','R') and clip in ['Standing','Attack','Hit','Fidget','Death']:
        if clip=='Attack':assert np.array_equal(a[9:41],b[9:41])
        if clip=='Death':assert np.array_equal(a[8:],b[8:])
        for bone in ('Socket_Arrow_Release','Arrow'):
            i=list(names).index(bone)
            assert np.array_equal(a[:,i],b[:,i])
    else:assert np.array_equal(a,b)
print('Original gait, Dead, Attack 9..40, Death 8..end, socket and arrow tracks identical')
err=0
for i,m in enumerate(glb.j['meshes']):
    t,ids,head,uv,n,mats=geometry(i)
    for k,p in enumerate(m['primitives']):
        at=p['attributes']
        if i<4:
            assert len(mats[k])==3 and np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
            assert np.allclose(np.linalg.norm(glb.acc(at['NORMAL']),axis=1),1)
            assert all(len(mat['extras']['openyamm_region_ramps'])==2 for mat in mats[k])
            u=uv[head==k]
            assert np.abs(np.linalg.det(u[:,1:]-u[:,:1])).min()>1e-14
        ix=glb.acc(p['indices']).ravel()
        ref=ids[t[head==k]].ravel()
        joints=glb.acc(at['JOINTS_0'])
        weights=glb.acc(at['WEIGHTS_0'])
        err=max(err,np.abs(weights.sum(1)-1).max())
        assert err<1e-5 and (weights>=0).all()
        w=np.zeros((len(weights),len(names)))
        r,c=np.nonzero(weights)
        w[r,joints[r,c]]=weights[r,c]
        assert np.array_equal(w[ix],W[ref])
    # Coincident copies are exactly identical in rest coordinates and weights.
    # Their edge pairs therefore stay closed after every joint transform.
    e=t[:,[0,1,1,2,2,0]].reshape(-1,2)
    assert np.array_equal(np.sort(e[:,0]*len(ids)+e[:,1]),np.sort(e[:,1]*len(ids)+e[:,0]))
    print(m['name'],len(t),'triangles',len(ids),'vertices',len(e)//2,'edge pairs, zero open')
print('max weight error',err)
count=0
for anim in glb.j['animations']:
    name=anim['name']
    v,J=frames(name)
    count+=len(v)
    for i in range(8):
        t,ids,*_=geometry(i)
        assert np.isfinite(v[:,ids]).all()
        # The live arrow collapses intentionally outside its shot window.
        valid=~np.isin(g['parts'][g['part'][ids[t[:,0]]]],['Arrow.live'])
        for frame in v:
            a,b,c=frame[ids[t[valid]]].transpose(1,0,2)
            assert np.linalg.norm(np.cross(b-a,c-a),axis=1).min()>1e-14
    if name=='Attack':
        A=J['Arrow']
        S=J['Socket_Arrow_Release']
        visible=np.linalg.norm(A[:,:,2],axis=1)>.01
        print('visible',np.flatnonzero(visible))
        assert np.array_equal(np.flatnonzero(visible),np.arange(11,34))
        err=np.linalg.norm(A[33,:,3]-S[33,:,3])
        print('socket error at 1.100 s',err,'m',err*119.54,'game units')
        assert err<1e-6
        print('release position',S[33,:,3],'scaled',119.54*S[33,:,3],'direction',S[33,:,2])
        for k in range(31,36):print(k,A[k,:,3],S[k,:,3],np.linalg.norm(A[k,:,2]))
print('finite, noncollapsed and welded',count,'keys x 8 meshes')
