"""Stage 2 record, calculated from the reopened GLB and the original donor files."""
from strips import *
from contextlib import redirect_stdout
from scipy.spatial import cKDTree
import io,csv
sys.path.insert(0,str(P/'review/inputs'))
import motion_strength
def strength(file,clip):
    log=io.StringIO()
    with redirect_stdout(log):motion_strength.run(file,[clip])
    return log.getvalue().strip() or '(no clip by that name)'
def angle(a,b):return np.degrees(np.arccos(np.clip((unit(a)*unit(b)).sum(-1),-1,1)))
def score(name):
    q=read(name)
    p=q['p']
    r=q['r']
    v=q['v']
    def joint(k):return p[:,index(k)]
    sh=joint('L_UpperArm')-joint('R_UpperArm')
    tw=np.degrees(np.ptp(np.unwrap(np.arctan2(sh[:,1],sh[:,0]))))
    xyz=np.ptp(joint('Spine2'),axis=0)
    who,clip=sources[name]
    d=sample(who,clip,np.linspace(0,1,121))
    travel=norm(xyz)/max(norm(np.ptp(d['Spine2'],axis=0)),1)
    twist=tw/max(np.ptp(d['yaw']),.01)
    aim=r[:,index('Head')]@-Y
    yaw=np.degrees(np.arctan2(aim[:,0],-aim[:,1]))
    pitch=np.degrees(np.arcsin(aim[:,2]))
    heights=v[:,:,2].min(1)
    staff=q['staff'][:,:,2].min(1)
    feet=[]
    for j,(s,sign) in enumerate(sides):
        thigh,knee,foot=[joint(s+k) for k in ('Thigh','Calf','Foot')]
        flex=angle(knee-thigh,foot-knee)
        sole=np.array(sec['legs'][j])
        sole=sole[V[sole,2]<.01]
        z=v[:,sole,2]
        tip=sole[np.argmin(V[sole,1])]
        feet.append(dict(z=z.min(1).tolist(),knee=flex.max(),slide=norm(np.ptp(v[:,tip,:2],axis=0))))
    air=np.minimum(*[np.array(b['z']) for b in feet])
    band=np.array(sec['cloak'])[5:]
    width=norm(v[:,band[:,[0,-1]]]-v[:,band[:,[1,-2]]])
    rest=norm(V[band[:,[0,-1]]]-V[band[:,[1,-2]]])
    t=T[(tags=='Skirt')&(abs(V[T,2].mean(1)-520)<160)]
    edge=np.unique(np.sort(np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]),axis=1),axis=0)
    a,b=edge.T
    stretch=norm(v[:,a]-v[:,b])/norm(V[a]-V[b])
    m=ids('Skirt')
    x,z=v[:,m,0],v[:,m,2]
    width_hip=np.max(np.where((z>=750)&(z<=1050),abs(x-p[:,0,0,None]),0))
    metrics=dict(length=frames[name]/30,travel=travel,twist=twist,deg=tw,chest=xyz.tolist(),floor=heights.min(),
                 wand=staff.min(),yaw=max(abs(yaw)),pitch=max(abs(pitch)),air=air.max(),knee=max(t['knee'] for t in feet),
                 tip=max(t['slide'] for t in feet),hip=width_hip,border=np.max(abs(width/rest-1)),stretch=stretch.max(),
                 speed=0 if name not in gaits else 3.8 if name=='Jog' else 1.90)
    if name in ('Attack','Cast'):
        release=40 if name=='Attack' else 48
        shaft=r[:,len(bones)+1]@Z
        crystal=p[:,len(bones)+2]
        # Test the front-most vertices and triangle interiors at the face in the eye-height projection.
        covered=[]
        include=np.isin(tags,['Arm','Hand','Cuff','Inlay'])|((tags=='Gold')&(abs(V[T,0].mean(1))>185))
        face=np.isin(tags,['Face','Eye','Brow','Lip'])
        for j in range(len(p)):
            center=joint('Head')[j]+[0,-80,80]
            geom=body(name,j)
            def mask(take):
                v,t,n,g=geom
                return draw(v,t[take],n[take],g[take],camera(0),center,132,165,.58,5000,ss=1)[1]
            f=mask(np.r_[face,np.zeros(len(wand['tri']),bool)])
            front=(geom[0][geom[1],1].mean(1)<center[1])
            block=mask(np.r_[include,np.ones(len(wand['tri']),bool)]&front)
            covered.append((f&block).sum()/max(f.sum(),1))
        metrics.update(aim=angle(shaft[release],-Y),level=crystal[release,2]-joint('Spine2')[release,2],
                       clear=float(np.mean(np.array(covered)<.01)),release=release/60,
                       crystal_peak=norm(np.diff(crystal,axis=0)).max()*.06)
    if name=='Fidget':
        fingers=np.unique(np.concatenate([np.ravel(path[2:]) for path in sec['paths'][6:]]))
        hair=ids('Hair')
        metrics['finger_gap']=min(cKDTree(frame[hair]).query(frame[fingers])[0].min() for frame in v)
    return metrics
if __name__=='__main__':
    data={}
    lines=[]
    for name in main:
        data[name]=score(name)
        lines.extend(['## '+name,'','```text','Astra     '+strength(preview,name),'Installed '+strength(source('old'),name)])
        for k in [name]+{'Walking':['Evil','King'],'Standing':['Stance'],'Attack':['Coil'],'Cast':['Gather'],'Death':['Fall']}.get(name,[]):
            who,clip=sources[k]
            lines.append(who+'  '+strength(source(who),clip))
        lines.extend(['```',''])
        print(name,{k:np.round(v,2).tolist() for k,v in data[name].items()},flush=True)
    (out/'measurements.json').write_text(json.dumps(data,indent=2,default=float))
    (out/'strength.md').write_text('\n'.join(lines))
    assert np.allclose(read('Dead')['v'],read('Death')['v'][-1],atol=.02)
    assert np.allclose(read('Dead')['staff'],read('Death')['staff'][-1],atol=.02)
    assert all(v['floor']>=0 and v['wand']>=0 for v in data.values())
