"""Motion measurements on the final half-frames, with the same time and length units as Blender."""
from retarget6 import *
def ray(o,t,v):
    a,b,c=v[T].transpose(1,0,2)
    e=b-a;f=c-a
    d=t-o
    pp=np.cross(d,f)
    det=dot(e,pp)
    s=o-a
    det=np.where(abs(det)<1e-10,np.nan,det)
    u=dot(s,pp)/det
    r=np.cross(s,e)
    v=dot(r,d)/det
    z=dot(r,f)/det
    return np.flatnonzero((u>=0)&(v>=0)&(u+v<=1)&(z>=0)&(z<1))

from scipy.spatial import cKDTree
contacts=json.loads((out/'contact_actual.json').read_text())
assert set(contacts)==set(roles) and all(not row['hits'] for row in contacts.values())
print('No nonadjacent or staff intersections at',sum(row['frames'] for row in contacts.values()),'samples')
preview=Model(Glb(out/'preview.glb'))
for name in [*chosen,'Dead']:
    print(name,flush=True)
    data=np.load(w/(name+'_pose.npz')); X=data['X'];R=data['R']
    v=np.load(w/(name+'_actual.npy'))
    pole=np.load(w/(name+'_stick.npy'))
    count=roles[name]
    assert len(v)==count+1==len(X)==contacts[name]['frames']
    assert v[:,:,2].min()>-.01 and v[:,:,2].min(1).max()<20 and pole[:,:,2].min()>-.01
    print('floor mm',np.round([v[:,:,2].min(),v[:,:,2].min(1).max(),pole[:,:,2].min()],3))
    # Export positions can have split UV edges and extra normals. Compare unordered point sets.
    maxerr=0.
    for i,t in enumerate(preview.clip_times(name)):
        posed=preview.skinned_positions(preview.world(preview.sample(name,t)))
        points=np.vstack([q for q,tri in posed])@C.T*1000
        target=np.vstack((v[i],pole[i]))
        maxerr=max(maxerr,cKDTree(target).query(points)[0].max(),cKDTree(points).query(target)[0].max())
    print('GLB / evaluated mesh max error mm',round(maxerr,4))
    assert maxerr<.04
    if name=='Dead':
        assert np.allclose(v,np.load(w/'Death_actual.npy')[-1],atol=.002)
        assert pole[:,:,2].min()<1
        continue
    e=limbs[1][4];h=hands[1]
    wrist=np.degrees(np.arccos(dot(normalize(X[:,h]-X[:,e]),R[:,h]@unit(np.array([-.387,-1.,0.])))))
    print('peak grip wrist angle',round(wrist.max(),2))
    assert wrist.max()<=(16 if name=='Walking' else 25)
    check(name,X,R,v,pole)
    twist=np.ptp(heading(X[:,limbs[0][0]]-X[:,limbs[1][0]]))
    for key in pairs[name] if name=='Cast' else pairs[name][:1]:
        p,_=mm9(key)
        # Compare the same point along the spine in leg-length units.
        target=p[:,3]
        delta=length(target-p[:,0]).mean()
        mage=X[:,spine]+R[:,spine,:,2]*(delta-96)
        ratio=length(np.ptp(mage,0))/length(np.ptp(target,0))
        sh=np.ptp(heading(p[:,7]-p[:,15]))
        print('donor',key,'Spine2 axis ranges mm',np.ptp(target,0).round(1),'->',np.ptp(mage,0).round(1),
              'extent ratio',round(ratio,3),'twist',round(sh,1),'->',round(twist,1),'ratio',round(twist/sh,3))
        assert min(ratio,twist/sh)>=.85
    if name in stride:
        assert np.array_equal(X[0],X[-1]) and np.array_equal(R[0],R[-1])
        print('mean forward lean',round(angles(R[:,spine])[:-1,0].mean(),2))
        for s,leg in enumerate(legs):
            ids=np.where((W[:,leg[-1]]==1)&(V[:,2]<140))[0]
            u=v[:,ids].astype(float)
            u[:,:,1]-=np.arange(len(u))[:,None]*stride[name]/count
            low=u[:,:,2]
            frames=np.where((low[1:].min(1)<.01)&(low[:-1].min(1)<.01))[0]
            samples=[length((u[i+1,j]-u[i,j])[:2]) for i in frames for j in [((low[i]+low[i+1])/2).argmin()]]
            print('planted intervals',s,len(samples),'peak drift mm',round(max(samples),4))
            assert max(samples)<.1
    else:
        assert np.allclose(X[0],x0) and np.allclose(R[0],r0)
        if name!='Death':assert np.allclose(X[-1],x0) and np.allclose(R[-1],r0)
    if name in ('Attack','Cast'):
        frame=48 if name=='Attack' else 46
        radius=length(X[:,club,:2]).max()*.099944016
        assert radius<150
        for dist in [4,5,6]:
            for i in range(15,frame+1):
                assert not len(ray(np.array([0.,-dist*1000.,1761.]),X[i,club],v[i]))
        print('radius units',round(radius,2),'unobstructed 4,5,6m through',frame/60,'s, socket XYZ mm',X[frame,club].round(1),
              'shaft',R[frame,staff,:,2].round(2))
        assert 900<X[frame,club,2]<1400 and R[frame,staff,1,2]<-.8
        if name=='Attack':
            print('left hand vertex to shaft surface mm',contacts[name]['nearestLeftHandVertexMM'])
    if name=='Death':
        for label,vs in [('skirt',v[:,3372:3545]),('mantle',v[:,2620:3100]),('open hand',v[:,4966:5388]),('head',v[:,:2364])]:
            print(label,'first within 1mm',np.where(vs[:,:,2].min(1)<1)[0][0]/60,'s, rest gap mm',round(float(vs[-1,:,2].min()),2))
        assert np.max(abs(v[78:]-v[-1]))<1
