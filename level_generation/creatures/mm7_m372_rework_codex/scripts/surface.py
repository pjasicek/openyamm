"""Measure both skinned shoes, hem, fingers, head, hip and knees at 120 Hz, including the cyclic seam."""
from common import *
from scipy.ndimage import gaussian_filter1d
import argparse
def measure(path,clip,centres=None,stride=None,control=None):
    m=model(path);nms=[m.glb.json['nodes'][i]['name'] for i in m.joints];mm9='FHP Pelvis' in nms
    def name(k,s=None):
        if s:return ('FHP '+s+' '+k if mm9 else 'B_'+s+'_'+k)
        return 'FHP '+k if mm9 and 'FHP '+k in nms else 'B_'+k
    pr=max(m.primitives,key=lambda p:len(p['triangles']));pi=next(i for i,v in enumerate(m.primitives) if v is pr)
    dom=np.array(nms)[pr['joints'][np.arange(len(pr['weights'])),pr['weights'].argmax(1)]]
    rest=m.skinned_positions(m.world({}))[pi][0]
    lo=rest[:,1].min();marks={}
    for s in 'LR':
        mask=np.isin(dom,[name('Foot',s),name('Toe0',s)])
        marks[s]=np.where(mask&(rest[:,1]<lo+.045))[0]
        if len(marks[s])==0:marks[s]=np.where(mask)[0]
    hem=(np.char.startswith(dom,'x')|np.char.startswith(dom,'Robe_'))&(rest[:,1]<lo+.36)
    duration=max(m.clip_times(clip));N=481;phase=np.arange(N)/N if clip in ('Walking','Walk2','Walk','Jog','run','Standing','Dead') else np.linspace(0,1,N+1)
    ts=duration*phase;foot=[];hr=[];joints=[];vertices=[];height=[]
    for t in ts:
        w=m.world(m.sample(clip,t));pp=m.skinned_positions(w)[pi][0];joints.append(w[m.joints,:3,3]);height.append(pp[:,1].min())
        foot.append([[pp[ids,1].min(),*np.median(pp[ids],axis=0)] for ids in marks.values()]);hr.append(pp[hem,1].min() if hem.any() else np.nan);vertices.append(pp)
    vertices=np.array(vertices);joints=np.array(joints);foot=np.array(foot);hr=np.array(hr);height=np.array(height)
    if control=='donor':
        # The source mesh is pelvis-centered. Put its unmodified standing pose on the same display floor.
        origin=m.lowest('Standing',0);foot[:,:,0]-=origin;hr-=origin;height-=origin
    loop=clip.lower() in ('walk','walk2','walking','jog','run','standing','stand1','dead')
    def accel(x):
        return np.linalg.norm(np.roll(x,1,axis=0)+np.roll(x,-1,axis=0)-2*x,axis=-1) if loop else np.linalg.norm(np.diff(x,n=2,axis=0),axis=-1)
    def span(x):return np.array([x.min(),x.max()]).round(3).tolist()
    h=np.ptp(rest[:,1]);res=dict(seconds=duration,samples=N,body_floor_mm=span(1000*height),feet={},kinematics={})
    if hem.any():res['hem_floor_mm']=span(hr*1000)
    res['lowest_shoe_mm']=span(1000*foot[:,:,0].min(1))
    for si,s in enumerate('LR'):
        f=foot[:,si];res['feet'][s]=dict(sole_mm=span(1000*f[:,0]),
            in_place_foreaft_span_mm=round(1000*np.ptp(f[:,3]),2),in_place_lateral_span_mm=round(1000*np.ptp(f[:,1]),2))
        if not centres and not control:
            # At zero actor speed, the longest grounded interval directly measures planted shoe drift.
            grounded=f[:,0]<=.005
            edges=np.flatnonzero(np.diff(np.r_[False,grounded,False])).reshape(-1,2)
            if len(edges):
                left,right=max(edges,key=lambda pair:pair[1]-pair[0]);segment=f[left:right]
                res['feet'][s].update(longest_ground_contact_samples=int(right-left),
                    foreaft_drift_mm=round(1000*np.ptp(segment[:,3]),2),
                    lateral_drift_mm=round(1000*np.ptp(segment[:,1]),2))
        r=centres[s] if centres else None
        localstride=stride
        if control:
            # Infer plant centers independently from each control's own low, backward-moving sole.
            axis=-1 if control=='donor' else 1
            z=f[:,3]*axis;vel=(np.roll(z,-1)-np.roll(z,1))*.5*N
            loaded=(f[:,0]-foot[:,1-si,0]<.018)&(vel<-.12)
            if np.count_nonzero(loaded)<4:loaded=vel<np.quantile(vel,.32)
            middle=(np.angle(np.exp(2j*np.pi*phase[loaded]).mean())/(2*np.pi))%1
            r=dict(centre=middle,width=np.clip(loaded.mean()*.5,.14,.235))
            d=(phase-middle+.5)%1-.5;inner=np.abs(d)<r['width']*.75
            localstride=axis*(-np.polyfit(d[inner],z[inner],1)[0] if stride is None else stride)
        if r:
            delta=(phase-r['centre']+.5)%1-.5;inside=np.abs(delta)<min(r['width']*.75,.16)
            res['feet'][s].update(support_samples=int(inside.sum()),stance_center=round(r['centre'],4),stride_reference=round(localstride,4),support_sole_mm=span(1000*f[inside,0]),
                 foreaft_drift_mm=round(1000*np.ptp(f[inside,3]+localstride*delta[inside]),2),
                 lateral_drift_mm=round(1000*np.ptp(f[inside,1]),2))
        if name('Thigh',s) in nms:
            H,K,A=(joints[:,nms.index(name(part,s))] for part in ('Thigh','Calf','Foot'))
            leg1=K-H;leg2=A-K;res['feet'][s]['knee_flex_deg']=span(np.degrees(np.arccos(np.clip(np.sum(unit(leg1)*unit(leg2),1),-1,1))))
        for part in ('Hand','Foot','UpperArm','Forearm','Calf','Thigh'):
            if name(part,s) not in nms:continue
            a=accel(joints[:,nms.index(name(part,s))])*N*N/h
            res['kinematics'][s+part]=dict(peak=round(a.max(),2),phase=round(a.argmax()/N,3),seam=round(a[0],2),mid=round(a[N//2],2))
    for part in ('Pelvis','Head'):
        a=accel(joints[:,nms.index(name(part))])*N*N/h;res['kinematics'][part]=dict(peak=round(a.max(),2),phase=round(a.argmax()/N,3),seam=round(a[0],2),mid=round(a[N//2],2))
    acc=np.percentile(accel(vertices)*1000,99,axis=1)
    res['surface_p99_accel_mm_per_subframe2']=round(acc.max(),3);res['surface_worst_phase']=round(acc.argmax()/N,4)
    return res
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--all',action='store_true');args=ap.parse_args()
    fit=json.loads((P/'work/motion_fit.json').read_text());result={}
    for key,path,clips in [('donor',P/'work/control/pfemale-raw.glb',['Walk','run']),('installed',oldpath,['Walk2','Walking','Jog']),('candidate',P/'export/mm7_m372.glb',list(model(P/'export/mm7_m372.glb').clips) if args.all else ['Walk2','Jog','Death'])]:
        result[key]={}
        for clip in clips:
            data=fit.get(clip) if key=='candidate' else None
            stride=data['stride'] if data else (1.9958 if clip=='Jog' else 1.3861) if key=='installed' else None
            v=measure(path,clip,data,stride,None if key=='candidate' else key);result[key][clip]=v
            print(key,clip,'shoe',v['lowest_shoe_mm'],'hem',v.get('hem_floor_mm'),'feet',v['feet'],'head',v['kinematics']['Head'],flush=True)
    (P/'review/gates/surface.json').write_text(json.dumps(result,indent=2))
