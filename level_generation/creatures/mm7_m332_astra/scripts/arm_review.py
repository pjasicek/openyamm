"""Compare both Blender bakes at identical half frames, using the common bind mesh."""
from motion import *

def volume(v,rows):
    # Close both ends of the deltoid at the armhole and upper band with centroid fans.
    tr=T[(T.min(1)>=rows[1][0])&(T.max(1)<=rows[5][-1])]
    assert len(tr)==128
    p=v[:,tr]-v[:,rows[1]].mean(1)[:,None,None]
    a,b,c=p.transpose(2,0,1,3)
    q=v[:,rows[5]]-v[:,rows[1]].mean(1)[:,None]
    end=dot(np.cross(q,np.roll(q,-1,1)),q.mean(1)[:,None]).sum(1)
    return abs(dot(np.cross(a,b),c).sum(1)+(-1 if rows[0][0]==first else 1)*end)/6

def stretch(v,s,e):
    tr=T[(T.min(1)>=s)&(T.max(1)<e)&(tags=='Arm')]
    pairs=np.column_stack((tr.ravel(),np.roll(tr,1,1).ravel()))
    i,j=np.unique(np.sort(pairs,axis=1),axis=0).T
    length=norm(V[i]-V[j],axis=1)
    sizes=norm(v[:,i]-v[:,j],axis=2)
    scale=sizes/length
    t,k=np.unravel_index(scale.argmax(),scale.shape)
    return dict(edges=len(i),p99=np.percentile(scale,99,axis=1).max(),p99_envelope=np.percentile(scale.max(0),99),
                peak=scale[t,k],over3=int((scale.max(0)>3).sum()),edge=[int(i[k]),int(j[k])],
                frame=t/2,bind_mm=length[k],deformed_mm=sizes[t,k])

def compare(folder):
    archive=folder!=work
    data=np.load(folder/'motion.npz')
    names=[label(k) for k in data['names'].tolist()]
    metrics={}
    for role in roles:
        v=np.load(folder/(role+'_actual.npy'),mmap_mode='r')
        p=dict(zip(names,1000*data[role+'X'].swapaxes(0,1)))
        r=dict(zip(names,data[role+'R'].swapaxes(0,1)))
        clip=metrics[role]={}
        for a,(s,e,rows) in zip(sides,armspec):
            x=clip[a.strip()]=stretch(v,s,e)
            centers=v[:,np.array(rows)].mean(2)
            elbow=p[a+'Forearm']
            handle=a+'Twist1'
            cuff=slice(rows[-8][0],rows[-2][0])
            predicted=p[handle][:,None]+mv(r[handle][:,None],V[cuff]-H[handle])
            shaft=unit(p[a+'Hand']-elbow)
            guide=mv(r[handle],unit(H[a+'Hand']-H[a+'Forearm']))
            x['bracer_error_mm']=norm(predicted-v[:,cuff],axis=-1).max()
            x['shaft_angle_deg']=np.degrees(np.arccos(np.clip(dot(guide,shaft),-1,1))).max()
            x['elbow_offset_mm']=norm(centers[:,[-12,-11]].mean(1)-elbow,axis=-1).max()
            vol=volume(v,rows)/volume(V[None],rows)
            x['cap_volume_ratio']=[vol.min(),vol.max()]
            if role=='Standing':
                x['loop_x_mm']=abs(centers[0,-14:-9,0]).tolist()
                x['forward_mm']=float(elbow[0,1]-p[a+'Hand'][0,1])
            if role in ('Standing','Jog'):
                tips=[paths[5*sides.index(a)+j][-1] for j in range(1,5)]
                dist=norm(v[:,np.array(tips,dtype=int)].mean(2)-p[a+'Hand'][:,None],axis=-1)
                x['mean_tip_to_wrist_mm']=dist.mean()
            if not archive:
                assert x['peak']<=3 and x['p99_envelope']<=2,(role,a,x)
                assert x['bracer_error_mm']<.01 and x['shaft_angle_deg']<=4,(role,a,x)
        if role=='Hit':
            for joint in ('L Forearm','L Hand','L Middle3'):
                step=np.diff(p[joint],axis=0)
                peak=norm(step,axis=1).argmax()
                clip[joint]=dict(peak_end_frame=peak/2+.5,steps_mm=norm(step,axis=1).tolist(),
                                 adjacent_dots=dot(unit(step[peak]),unit(step[[peak-1,peak+1]])).tolist())
    return metrics

def recoil():
    # Examine the GLB interpolation inside each baked interval of the arm throw.
    m=model('new')
    nodes=[label(o.get('name','')) for o in m.glb.json['nodes']]
    ids=[nodes.index(k) for k in ('L Forearm','L Hand','L Middle3')]
    end=m.clip_times('Hit')[-1]
    assert abs(end-.5)<1e-6
    xyz=np.array([m.world(m.sample('Hit',t/480))[ids,:3,3] for t in range(49)])*1000
    steps=np.diff(xyz,axis=0)
    speed=norm(steps,axis=2)*.48
    cosine=dot(unit(steps[1:]),unit(steps[:-1]))
    assert cosine.min()>0 and np.all(speed.argmax(0)//8==2)
    # Resolve the original easing through the 47 ms fade independently of the GLB bake.
    curve,_=poses('Hit',steps=241)
    raw=np.diff(curve[:49,[keys.index(k) for k in ('L Forearm','L Hand','L Middle3')]],axis=0)
    raw_speed=norm(raw,axis=2)*.48
    assert np.all(raw_speed.argmax(0)==raw_speed.argmax(0)[0])
    return dict(curve_speed_m_s=raw_speed.tolist(),peak_m_s=speed.max(0).tolist(),
                peak_end_ms=((speed.argmax(0)+1)/.48).tolist(),
                min_direction_dot=cosine.min(0).tolist(),speed_m_s=speed.tolist())

if __name__=='__main__':
    before=compare(work/'stage2_original')
    after=compare(work)
    for side in ('L','R'):
        def curl_change(role):
            return after[role][side]['mean_tip_to_wrist_mm']-before[role][side]['mean_tip_to_wrist_mm']
        assert abs(curl_change('Standing'))<.01 and curl_change('Jog')<0
    pairs=np.column_stack((T.ravel(),np.roll(T,1,1).ravel()))
    edges,count=np.unique(np.sort(pairs,axis=1),axis=0,return_counts=True)
    assert np.all(count[edges[:,1]>=first]==2)
    same=sorted(rigid|parts('Sheath','Hair','Tail','End','Tie','Sole'))
    for role in roles:
        old=np.load(work/'stage2_original'/(role+'_actual.npy'),mmap_mode='r')
        new=np.load(work/(role+'_actual.npy'),mmap_mode='r')
        assert abs(new[:,same]-old[:,same]).max()<.002
    i,j=before['Death']['L']['edge']
    v=np.load(work/'Death_actual.npy',mmap_mode='r')
    tracked=norm(v[:,i]-v[:,j],axis=1)
    report=dict(before=before,after=after,old_worst_edge_after_mm=tracked.tolist(),
                hit_first_100ms_480Hz=recoil())
    (out/'arms_2b.json').write_text(json.dumps(report,indent=2,default=float)+'\n')
    print('Arm stretch, bracer, curl and recoil checks passed.')
