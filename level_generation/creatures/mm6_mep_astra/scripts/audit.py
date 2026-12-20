"""Half-frame arc, placement, grip and motion gates in Blender space."""
from stats import *
def length(v):return np.linalg.norm(v,axis=-1)
def edges(mask):
    f=T[mask]
    return np.unique(np.sort(np.vstack([f[:,p] for p in ([0,1],[0,2],[1,2])]),1),axis=0).T
arm=edges((T.max(1)>=sec['arms'])&~np.isin(tags,['Nail','Hand']))
hand=edges(np.isin(tags,['Nail','Hand']))
finger=T[(T.min(1)>=sec['hand']+half)&np.isin(tags,['Hand','Nail'])]
def strain(v,e):
    a,b=e
    st=length(v[:,a]-v[:,b])/length(bind[a]-bind[b])
    return np.percentile(st,99,axis=1).max(),st.max()

def cover(q):
    # Front cover between the four finger roots. Sample the skin at 2 mm pitch.
    longids=np.concatenate([np.concatenate(d[1:]) for d in paths[6:]])
    z=np.array([q[d[1]].mean(0)[2] for d in paths[6:]])
    low,high=z.min(),z.max()
    n=round((high-low)/5)
    occ=np.zeros((n,10),bool)
    for t in finger[np.isin(finger,longids).all(1)]:
        a,b,c=q[t]
        count=max(1,int(np.ceil(max(length(a-b),length(a-c),length(b-c))/2)))
        i,j=np.tril_indices(count+1)
        x,y,h=(a+np.outer(i/count,b-a)+np.outer(j/count,c-b)).T
        # The shaft is +Z. The palm is on the outside of the right fist.
        angle=np.degrees(np.arctan2(-y,x))
        take=(h>=low)&(h<=high)&(angle>=40)&(angle<140)&(np.hypot(x,y)<35)
        occ[np.minimum(n-1,((h[take]-low)/(high-low)*n).astype(int)),((angle[take]-40)/10).astype(int)]=True
    return occ.mean()*100


def angular(R):
    dr=R[1:]@R[:-1].swapaxes(-2,-1)
    speed=np.rad2deg(Rot.from_matrix(dr.reshape(-1,3,3)).as_rotvec()).reshape(len(dr),-1,3)
    return [length(speed).max(),length(np.diff(speed,axis=0)).max()]
def proxy(role):
    # Inspect the captured motion directly. A rotation vector can jump at the ±pi cut.
    from scipy.spatial.transform import Slerp
    k,p,_=take(role)
    _,r=capture(sources[role])
    poses=[Slerp(np.arange(len(r)),Rot.from_matrix(row))(k).as_matrix() for row in r.swapaxes(0,1)]
    return np.stack(poses,axis=1),p
def energy(p):
    return [length(np.ptp(p[:,0],axis=0)),np.rad2deg(np.ptp(np.unwrap(np.arctan2(*(p[:,1]-p[:,2])[:,1::-1].T)))),
            length(np.ptp(p[:,3],axis=0)),length(np.ptp(p[:,4],axis=0))]
def metrics(role,draft):
    data=np.load(work/(role+'.npz'))
    X,R,E=data['x'],data['r'],data['e']
    v=np.load(work/(role+('_skin.npy' if draft else '_actual.npy')))
    w=np.load(work/(role+('_stick.npy' if draft else '_wood.npy')))
    n=roles[role]
    held=0 if role=='Dead' else np.sum(data['k']<=6) if role=='Death' else len(v)
    armstrain=strain(v,arm)
    fingerstrain=strain(v,hand)
    forearm=[rings[s][13] for s in (0,1)]
    j=[head,*forearm,*[h for a,e,h in arms],*[h for a,e,h in legs]]
    rot=angular(R[:,j])
    local=R[:,np.maximum(0,parent)].swapaxes(2,3)@R
    a=np.rad2deg(Rot.from_matrix((local[1:]@local[:-1].swapaxes(2,3)).reshape(-1,3,3)).magnitude()).reshape(len(X)-1,-1)
    speed=[a.max(),keys[a.argmax()%len(keys)],a.argmax()//len(keys)]
    d=dict(seconds=n/60,samples=len(v),arm_p99_peak=armstrain,hand_p99_peak=fingerstrain,
           angular_step_change=rot,worst_local=speed,all_joints=angular(R),
           floor_mm=[v[:,:,2].min(),v[:,:,2].min(1).max()],staff_low_mm=w[:,:,2].min(),
           held=held,join_mm=length(v[-1]-v[0]).max(),wrists={})
    if role!='Dead':
        r,p=proxy(role)
        d['source']=sources[role]
        d['reference_step_change']=angular(r[:,[5,8,16,9,17,12,20]])
        d['source_excursion']=energy(p[:,[0,7,15,17,12]])
        d['target_excursion']=energy(X[:,[hips,rings[0][0],rings[1][0],arms[1][2],legs[0][2]]])
    if held:
        frame=R[:held,pole]@shaft0
        local=(v[:held,sec['hand']+half:]-X[:held,pole,None])@frame
        grip=(V[sec['hand']+half:]-heads[pole])@shaft0
        d['hand_drift_mm']=length(local-grip).max()
        d['wood_drift_mm']=length((w[:held]-X[:held,pole,None])@frame-staff['v']*1000).max()
        d['front_cover_pct']=cover((v[0]-X[0,pole])@frame[0])
    for s,name in enumerate(['Left','Right']):
        vals=wrists(X,R,E,s)
        d['wrists'][name]=np.column_stack([vals.min(1),vals.max(1)])
    if not draft:
        assert armstrain[0]<=2 and fingerstrain[1]<4.5
        assert min(d['floor_mm'])>-.01 and max(d['floor_mm'])<20 and d['staff_low_mm']>0
        assert len(v)==n+1
        if held:
            assert d['hand_drift_mm']<.005 and d['wood_drift_mm']<.005 and d['front_cover_pct']>=35
        for s,(side,values) in enumerate(d['wrists'].items()):
            assert values[0,0]>=12 and values[0,1]<140
            assert values[1,0]>=(-20 if s else -18) and values[1,1]<=(32 if s else 25)
            assert abs(values[2]).max()<55
    print(role,'arm & hand',np.round([*armstrain,*fingerstrain],2),'step',np.round(rot,1),np.round(d.get('reference_step_change',[0,0]),1),
          'local',round(speed[0],1),speed[1:],'cover',round(d.get('front_cover_pct',0),2),flush=True)
    return d
if __name__=='__main__':
    draft='draft' in sys.argv
    report={r:metrics(r,draft) for r in roles}
    (work if draft else folder).joinpath('metrics.json').write_text(json.dumps(report,indent=2,default=lambda v:v.tolist()))
