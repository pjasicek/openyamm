"""Fit pad support with two-bone IK and keep ankle pitch and the old knee pole.
Blend the braced start of the fall directly into its face-first corpse.
"""
from common import *
from scipy.ndimage import gaussian_filter1d
from merge_head_material import compact
g=Glb(Path(sys.argv[1]));m=Model(g);doc=g.json;nodes=doc['nodes'];ni={n['name']:i for i,n in enumerate(nodes)}
def rot(mat):return R.from_matrix(np.array(mat,copy=True)[:3,:3])
def smooth(x):
    v=np.clip(x,0,1);return v*v*(3-2*v)
def swing(a,b):
    a=unit(a);b=unit(b);v=np.cross(a,b)
    return R.from_rotvec(unit(v)*np.arctan2(np.linalg.norm(v),a@b))
def blend(a,b,f):
    return [(1-f)*a[0]+f*b[0],(R.from_quat(a[1])*R.from_rotvec((R.from_quat(a[1]).inv()*R.from_quat(b[1])).as_rotvec()*f)).as_quat(),(1-f)*a[2]+f*b[2]]
def put(a,tt,poses):
    time=g.append_accessor(tt,'SCALAR');a['channels']=[];a['samplers']=[]
    for j in m.joints:
        for i,k in enumerate(['translation','rotation','scale']):
            v=np.stack([q[j][i] for q in poses])
            if np.allclose(v,m.rest[j][i],atol=2e-6):continue
            if i==1:v[1:]*=np.cumprod(np.where((v[1:]*v[:-1]).sum(1)<0,-1.,1.))[:,None]
            a['channels'].append(dict(target=dict(node=j,path=k),sampler=len(a['samplers'])))
            a['samplers'].append(dict(input=time,output=g.append_accessor(v,('VEC3','VEC4','VEC3')[i]),interpolation='LINEAR'))
def pose_at(clip,t):
    q=m.sample(clip,t)
    return {j:[v.copy() for v in q.get(j,m.rest[j])] for j in m.joints}
pr=m.primitives[0];v=pr['positions'];jdom=np.array(m.joints)[pr['joints'][np.arange(len(v)),pr['weights'].argmax(1)]]
feet={s:np.flatnonzero(np.isin(jdom,[ni[f'B_{s}_Foot'],ni[f'B_{s}_Toe0']])&(v[:,1]<.14)) for s in 'LR'}
endpose=pose_at('Dead',0)
steps=[pose_at('Death',t) for t in (0,.29,.69)]+[endpose]
receipt={}
for role in ('Walking','Running','Walk2','Jog','Death','Dead'):
    a=doc['animations'][m.clips[role]];d=max(m.clip_times(role))
    ts=np.unique(np.r_[np.linspace(0,d,145 if role!='Death' else 181),m.clip_times(role)]).astype('f')
    ts=np.unique(ts);phase=ts/d;poses=[];meshes=[];worlds=[]
    walking=role in ('Walking','Walk2');loop=role not in ('Death','Dead')
    for t,u in zip(ts,phase):
        if role=='Death':
            k=np.searchsorted([.12,.28,.66,1.01],u,side='right');k=min(k,2)
            lo=[0,.12,.28][k];hi=[.12,.28,.72][k];f=smooth((u-lo)/(hi-lo))
            q={j:blend(steps[k][j],steps[k+1][j],f) for j in m.joints}
        else:q=pose_at(role,float(t))
        w=m.world(q);p=m.skinned_positions(w)[0][0]
        poses.append(q);meshes.append(p);worlds.append(w)
    meshes=np.array(meshes);worlds=np.array(worlds);root=ni['B_Pelvis']
    if role=='Death':
        # The striking forearms reach the floor before the chest. Ease down only once the brace can support it.
        y=meshes[:,:,1].min(1)
        shift=-y*smooth((phase-.28)/.24)
    elif loop:
        # Keep the mutant lurch's low-frequency arc. Smooth the crest's short vertical corners on a periodic grid.
        top=v[:,1]>np.quantile(v[:,1],.995);crown=meshes[:,top,1].mean(1)
        uniform=np.linspace(0,1,300,endpoint=False);y=np.interp(uniform,phase,crown)
        smooth_delta=gaussian_filter1d(y,8.,mode='wrap')-y
        shift=np.interp(phase,np.r_[uniform,1.],np.r_[smooth_delta,smooth_delta[0]])
        if role=='Jog':shift-=.042
    else:shift=np.zeros(len(ts))
    for k,q in enumerate(poses):
        if shift[k]:q[root][0]+=np.linalg.solve(worlds[k,m.parent[root],:3,:3],[0,shift[k],0])
    errors={}
    for s,sel in feet.items():
        thigh,calf,foot=[ni[f'B_{s}_{n}'] for n in ('Thigh','Calf','Foot')]
        pt=meshes[:,sel];h=pt[:,:,1].min(1)
        # One low toe-pad reference defines horizontal stance alignment. It is never changed at a vertex switch.
        low=v[sel,1]<.035
        contact=pt[:,low].mean(1)
        if loop:
            # Crossing of the native ankle sweep determines the centre of each load, for both raw and h12 clips.
            mid={'Walk2':.48,'Jog':.397,'Walking':None,'Running':None}[role]
            if mid is not None:center=(mid+(0 if s=='L' else .5))%1
            else:
                z=contact[:,2];p=np.linspace(0,1,145);vel=np.gradient(np.interp(p,phase,z),p)
                loaded_h=np.interp(p,phase,h);choose=(loaded_h<max(.015,loaded_h.min()+.010))&(vel<0)
                if not choose.any():choose=loaded_h<=loaded_h.min()+.002
                angles=2*np.pi*p[choose]
                center=(np.arctan2(np.sin(angles).mean(),np.cos(angles).mean())/(2*np.pi))%1
            delta=(phase-center+.5)%1-.5;ad=abs(delta);stride={'Walk2':2.1506,'Jog':2.9536,'Walking':1.878,'Running':2.063}[role]
            blendz=1-smooth((ad-(.16 if walking else .12))/.13)
            anchor=np.array([np.interp(center,phase,contact[:,j]) for j in (0,2)])
            dx=blendz*(anchor[0]-contact[:,0]);dz=blendz*(anchor[1]-stride*delta-contact[:,2])
            dx=np.clip(dx,-.045,.045);dz=np.clip(dz,-.12,.12)
            swingweight=smooth((ad-.205)/.16)
            height=(1-swingweight)*(.0009+(0 if walking else .002))+swingweight*np.maximum(h,.065*smooth((ad-.22)/.12))
            if role=='Jog' and '--project-toe' in sys.argv[3:]:
                # Anchor the actual loaded toe pad. Swing clearance must rise before an anchor is allowed to move.
                # A continuous blend of the lowest vertices is independent of the mirrored heel spur's length.
                influence=np.exp(-(pt[:,:,1]-h[:,None])/.006)
                tip=np.einsum('tv,tvc->tc',influence,pt)/influence.sum(1)[:,None]
                middle=np.array([np.interp(center,phase,tip[:,j]) for j in (0,2)])
                follow=1-smooth((ad-.17)/.13)
                dx=follow*(middle[0]-tip[:,0]);dz=follow*(middle[1]-stride*delta-tip[:,2])
                air=smooth((ad-.155)/.22)
                height=.0015+air*np.maximum(h,.052)
            dy=height-h-shift
        else:
            dx=np.zeros(len(ts));dz=dx.copy()
            dy=-(h+shift-.001)*(.92+.08*smooth((phase-.62)/.12)) if role=='Death' else .001-h
        residual=[]
        for k,q in enumerate(poses):
            w=worlds[k];A,B,D=w[[thigh,calf,foot],:3,3].copy();offset=np.array([dx[k],dy[k],dz[k]])
            target=D+offset;axis=unit(target-A);l1=np.linalg.norm(B-A);l2=np.linalg.norm(D-B)
            dist=np.clip(np.linalg.norm(target-A),abs(l1-l2)+.001,l1+l2-.001)
            pole=unit(B-A-axis*((B-A)@axis))
            along=(l1*l1-l2*l2+dist*dist)/(2*dist)
            K=A+axis*along+pole*np.sqrt(max(0,l1*l1-along*along));T=A+axis*dist
            new_u=swing(B-A,K-A)*rot(w[thigh]);new_c=swing(D-B,T-K)*rot(w[calf])
            q[thigh][1]=(rot(w[m.parent[thigh]]).inv()*new_u).as_quat()
            q[calf][1]=(new_u.inv()*new_c).as_quat()
            q[foot][1]=(new_c.inv()*rot(w[foot])).as_quat()
            residual.append(np.linalg.norm(T-target))
        errors[s]=max(residual)
    # Whole-body floor correction is only the actual remaining penetration, after toe-pad IK.
    hh=[]
    for q in poses:hh.append(m.skinned_positions(m.world(q))[0][0][:,1].min())
    lift=np.maximum(-np.array(hh)+.0003,0)
    # A smooth envelope prevents short repairs from introducing a vertical step.
    uniform=np.linspace(0,1,241);lu=np.interp(uniform,phase,lift)
    from scipy.ndimage import maximum_filter1d
    lf=gaussian_filter1d(maximum_filter1d(lu,size=7,mode='wrap' if loop else 'nearest'),1.8,mode='wrap' if loop else 'nearest')
    lift=np.maximum(lift,np.interp(phase,uniform,lf))
    for k,q in enumerate(poses):q[root][0]+=np.linalg.solve(worlds[k,m.parent[root],:3,:3],[0,lift[k],0])
    if role=='Death':endpose=poses[-1]
    if role=='Dead':poses=[endpose for _ in poses]
    if loop:poses[-1]={j:[v.copy() for v in poses[0][j]] for j in m.joints}
    put(a,ts,poses);receipt[role]=dict(reach_residual_mm={k:v*1000 for k,v in errors.items()},max_root_lift_mm=lift.max()*1000)
g.json,g.bin=compact(doc,g.bin);g.write(Path(sys.argv[2]));save(ROOT/'review/ground-fit.json',receipt)
