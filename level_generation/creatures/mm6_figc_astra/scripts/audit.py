"""Motion gates in mm, checked on all action samples and exact clip ends."""
from motion import *
m=np.load(work/'motion.npz')
ix=keys.index
out={}
def grip(s):
    # F1 occupancy on the real shaft between the outer knuckles, in 5 mm by 10 degree bins.
    rings=grasp['digits'][s*5+1:s*5+5]
    x,y,z=((V[rings.ravel()]*grasp['signs'][s]-grasp['base'])@grasp['basis']).T
    y+=26.24 if s else 24.98
    z-=94
    angle=np.degrees(np.arctan2(-y,z))
    r=np.hypot(y,z)
    roots=x.reshape(rings.shape)[:,0].mean(1)
    lo,hi=min(roots),max(roots)
    n=round((hi-lo)/5)
    ok=(r>8.5)&(r<36.5)&(x>=lo)&(x<=hi)&(angle>=40)&(angle<=140)
    occ=np.histogram2d(x[ok],angle[ok],bins=(n,10),range=((lo,hi),(40,140)))[0]
    return round(100*np.mean(occ>0),2)
def degrees(M):return np.degrees(Rotation.from_matrix(M).magnitude())
def roll(M,v):
    q=Rotation.from_matrix(M).as_quat()
    return np.degrees(np.unwrap(2*np.arctan2(q[:,:3]@unit(v),q[:,3])))%360
def signed(v):return (v+180)%360-180
def maximum(v):return round(float(np.max(abs(v))),5)
def edges(mask):
    return np.unique(np.sort(np.vstack([T[mask][:,[i,i-2]] for i in range(3)]),axis=1),axis=0)
armEdges=edges((T.min(1)>=1772)&(T.max(1)<3312))
handEdges=edges(np.isin(tags,['Hand','Nail']))
def p99(q,e):
    return max(np.percentile(strain(a,e),99) for a in q)
def load(k):return np.load(work/(k+'_skin.npy'),mmap_mode='r')
def check(k):
    q=load(k)
    X,R=m[k+'X']*1000,m[k+'R']
    ts=timekeys(k)
    on=ts<.38 if k=='Death' else ts<(-1 if k=='Dead' else 5)
    z=q[:,:,2].min(1)
    result=dict(count=len(q),min_z_mm=float(z.min()),max_z_mm=float(z.max()),arm_p99=p99(q,armEdges),
          hand_max=max(np.max(strain(a,handEdges)) for a in q),plate_error=max(maximum(strain(a,plateEdges)-1) for a in q),
          pairs=sum(len(hits(a)) for a in q))
    for s,b in enumerate(sides):
        u,f,h,gear=[ix(b+j) for j in ('UpperArm','Forearm','Hand')]+[ix(props[s])]
        twist=signed(roll(trans(R[:,u])@R[:,f],H[b+'Hand']-H[b+'Forearm']))
        top=signed(roll(trans(R[:,ix(chest)])@R[:,u],H[b+'Forearm']-H[b+'UpperArm']))
        wrist=degrees(trans(R[:,f])@R[:,h])
        error=0
        if on.any():
            region=d['regions'][s][228:]
            rel=trans(R[on,h])
            prop=ref[props[s]]
            pose=(prop@trans(R[on,gear])+(X[on,gear]-X[on,h])[:,None])@R[on,h]
            rest=(prop@mount[s].T+offset[s])@handR[s]
            error=max(maximum(pose-rest),maximum((q[on][:,region]-X[on,h,None])@R[on,h]-(V[region]-H[b+'Hand'])))
        result[props[s]]=dict(wrist=maximum(wrist),twist=maximum(twist),twist_step=maximum(np.diff(twist)),
             shoulder=maximum(top),shoulder_step=maximum(np.diff(top)),fit_error_mm=error,
             jerk_mm=maximum(mag(np.diff(X[:,h],n=3,axis=0))))
    if k=='Attack':
        j=ix('Axe')
        u=ref['Axe'][np.argmin(ref['Axe'][:,0])]
        edge=unit(u*[1,1,0])
        tip=mv(R[:,j],u)+X[:,j]
        velocity=np.gradient(tip,axis=0)*.06
        speed=mag(velocity)
        f=speed.argmax()
        delta=np.diff(tip,axis=0)
        along=dot(delta,mv(R[1:,j],edge))
        flat=dot(delta,mv(R[1:,j],np.cross(edge,I[2])))
        fast=mag(delta)>=np.percentile(mag(delta),80)
        impact=abs(ts[1:]-.85)<=.050001
        result['blow']=dict(edge_share=float(np.mean(abs(along[fast])/np.hypot(along[fast],flat[fast]))),
             signed_impact=float(np.mean(along[impact]/mag(delta)[impact])),point=u.tolist(),s=ts[f],mps=speed[f],velocity=velocity[f].tolist(),
             edge_dot=unit(velocity[f])@R[f,j]@edge,normal_dot=abs(unit(velocity[f])@R[f,j]@np.cross(edge,I[2])))
    if k=='Standing':
        crown=q[:,np.flatnonzero((np.arange(len(V))<1772)&(abs(V[:,0])<50)),2].max(1)
        result.update(crown_mm=[crown.min(),crown[0],crown.max()],target_mm=spec['sole_crown_height_mm'][2])
    if k=='Dead':
        for s,name in enumerate(props):
            p=ref[name]@R[0,ix(name)].T+X[0,ix(name)]
            result[name].update(ground_mm=float(p[:,2].min()),centroid_mm=p.mean(0).tolist())
    start=load('Standing')[0]
    result['join_mm']=maximum(q[[0,-1]]-start) if k in ['Attack','Hit','Fidget'] else (
        max(maximum(q[0]-start),maximum(q[-1]-load('Dead')[0])) if k=='Death' else maximum(q[0]-q[-1]))
    print(k,'p99 / plate / cross / join',np.round([result[i] for i in ['arm_p99','hand_max','plate_error','pairs','join_mm']],4),
          'L,R',*[np.round(list(result[b].values())[:7],2).tolist() for b in props],flush=True)
    return result
def angular(k,R,names):
    joints=[b+j for b in sides for j in ('UpperArm','Forearm','Hand','Foot')]+['B_Head']
    sample=R[:,[list(names).index(j) for j in joints]]
    delta=trans(sample[1:])@sample[:-1]
    return [maximum(degrees(a.reshape(-1,3,3))) for a in [delta,trans(delta[1:])@delta[:-1]]]
for k in roles:
    out[k]=check(k)
    out[k]['installed_deg']=angular(k,source[k+'R'],source['names'])
    out[k]['candidate_deg']=angular(k,m[k+'R'],keys)
print(out['Attack']['blow'])
out['cover_pct']=dict(zip(props,map(grip,range(2))))
print(out['cover_pct'])
out['look']=[]
for yaw in range(-60,61,10):
    for pitch in [-35,-25,-15,0,15,25,35]:
        n=len(hits(frame('Standing',0,yaw,pitch).points()))
        out['look'].append([yaw,pitch,n])
        if n:print(yaw,pitch,n)
(work.parent/'review/s2/audit.json').write_text(json.dumps(out,indent=2))
for k in roles:
    row=out[k]
    assert row['pairs']==0 and row['plate_error']<.01 and row['join_mm']<.01,k
    assert row['arm_p99']<2 and row['hand_max']<4.5 and -20<=row['min_z_mm']<=row['max_z_mm']<=20,k
    for name in props:
        rec=row[name]
        assert rec['fit_error_mm']<.01 and rec['wrist']<=60 and rec['twist']<91,k
assert not any(n for _,_,n in out['look'])
assert min(out['cover_pct'].values())>=35
assert out['Attack']['blow']['signed_impact']>0 and out['Attack']['blow']['velocity'][1]<0
assert abs(out['Attack']['blow']['s']-.85)<.0001
assert abs(out['Standing']['crown_mm'][1]/out['Standing']['target_mm']-1)<.005
