"""Minimum separation on disjoint surfaces, including edge-edge closest points."""
from bind import *
from scipy.spatial import cKDTree
sys.path.insert(0,str(P.parent/'claude_shared'))
from detached_parts_audit import closest_on_triangles

def distance(a,b):
    # Both vertex-face directions include the endpoints of every segment pair.
    result=np.inf
    for p,q in ((a,b),(b,a)):
        vertices=p.reshape(-1,3)
        closest,_=closest_on_triangles(vertices,*np.repeat(q,3,axis=0).transpose(1,0,2))
        result=min(result,np.linalg.norm(closest-vertices,axis=1).min())
    p,q=a[:,:,None,:],b[:,None,:,:]
    e,f=np.roll(p,1,1)-p,np.roll(q,1,2)-q
    h=np.cross(e,f)
    n=dot(h,h)
    u=dot(np.cross(q-p,f),h)
    v=dot(np.cross(q-p,e),h)
    inside=(u>0)&(u<n)&(v>0)&(v<n)
    if inside.any():
        result=min(result,(abs(dot(q-p,h)[inside])/np.sqrt(n[inside])).min())
    return result

def bounds(tri):
    lo,hi=tri.min(1),tri.max(1)
    return (hi+lo)/2,(hi-lo)/2

def near(a,b,limit):
    # Cull in the rapier's frame so the long scabbard faces have narrow boxes.
    ca,ha=bounds(a)
    cb,hb=bounds(b)
    rows=cKDTree(cb).query_ball_point(ca,np.linalg.norm(ha+hb.max(0)+limit,axis=1),p=np.inf)
    i=np.repeat(np.arange(len(rows)),list(map(len,rows)))
    if not len(i):return np.inf
    j=np.concatenate(rows).astype(int)
    gap=np.maximum(0,abs(ca[i]-cb[j])-ha[i]-hb[j])
    keep=dot(gap,gap)<limit**2
    if not keep.any():return np.inf
    return distance(a[i[keep]],b[j[keep]])

def outside(q,probes):
    # A centroid offset along a face normal cannot use the wrong normal at a fold.
    # Check winding against every closed component, including the hand's own arm.
    a,b,c=q[T[probes]].astype(float).transpose(1,0,2)
    point=(a+b+c)/3+.05*unit(np.cross(b-a,c-a))
    r=unit(q[None,:,:]-point[:,None,:])
    a,b,c=r[:,T].transpose(2,0,1,3)
    angle=np.arctan2(dot(a,np.cross(b,c)),1+dot(a,b)+dot(a,c)+dot(b,c))
    winding=angle.sum(1)/(2*np.pi)
    assert np.max(abs(winding))<1e-4,winding

def check(role):
    rows=json.loads((work/(role+'_contacts.json')).read_text())
    assert not any(u['pairs'] for u in rows)
    d=np.load(work/(role+'_poses.npz'))
    points=np.load(work/(role+'_actual.npy'),mmap_mode='r')
    holder=keys.index('Belt hanger')
    blade=T[(T.min(1)>=sword.start)&(T.max(1)<sword.stop)]
    # Orient the long axis along Z.
    axes=swing(np.array([-.128,-.579,.849]),[0.,0.,1.]).T
    zones={'hand':['Hand','Nail'],'leg':['Boot','Turn','Shoe','Sole','Trousers'],
           'skirt':['Skirt','Lining','Facing'],'sleeve':['Roll','Stripe','Cuff','Sleeve']}
    faces={k:T[np.isin(tags,g)] for k,g in zones.items()}
    minima={k:min(u[k] for u in rows)+.02 for k in zones}
    probes=[]
    for side in sides:
        for part in ('Hand','Thumb3','Middle3','Twist1','Puff2'):
            probe=W[T,keys.index(side+part)].mean(1)
            assert probe.max()>.5
            probes.append(probe.argmax())
    for j,q in enumerate(points):
        if j and role=='Dead':break
        outside(q,probes)
        v=q@d['R'][j,holder]@axes
        steel=v[blade]
        for k,t in faces.items():
            minima[k]=min(minima[k],near(steel,v[t],minima[k]))
        if role=='Fidget' and j==74:
            pivot=sword.start
            bow=blade[(blade.min(1)>=pivot+233)&(blade.max(1)<pivot+273)]
            leather=blade[(blade.min(1)>=pivot+96)&(blade.max(1)<pivot+120)]
            fingers={k for rows in paths[1:5] for row in rows for k in row}
            hand=faces['hand']
            digit=np.isin(hand,list(fingers)).any(1)
            palm=hand[(V[hand,0].mean(1)>0)&~digit]
            for label,a,b in [('palm to bow',bow,palm),('fingers to grip',leather,hand[digit])]:
                gap=near(v[a],v[b],10)
                print(label,round(gap,3))
                assert 0<gap<=5
    print(role,' '.join(f'{k} {u:.3f}' for k,u in minima.items()),flush=True)
    for k,u in minima.items():
        assert 0<u<=min(r[k] for r in rows)+.01

def arm_flags(frames=None):
    # The shared gate signs the nearest point using one triangle normal, which is ambiguous at a fold.
    # Measure all faces incident to the tested vertices against the same body selection at each peak.
    if frames is None:actor=model('new')
    dom=np.array(keys)[idx[:,0]]
    clips=json.loads((out/'arm.json').read_text())['clips']
    print('clip side region frame gap_mm')
    for role,results in clips.items():
        for side in sides:
            info=results[side.strip()]
            groups=('Clavicle','UpperArm','Puff','Twist','Forearm','Hand',*digits)
            arm=[k for k in keys if k.startswith(side) and k[len(side):].startswith(groups)]
            body=T[~np.isin(dom[T],arm).any(1)]
            for name,prefix in [('hand',('Hand',*digits)),('forearm','Twist')]:
                if not info[name+'_in_body_cm']:continue
                j=info[name+'_frame48']  # Historic label. stage2.sh samples at 60 Hz.
                if frames is None:
                    verts=actor.skinned_positions(actor.world(actor.sample(role,j/60)))[0][0]@C.T*1000
                else:
                    verts=frames[role][j]
                active=[k for k in arm if k[len(side):].startswith(prefix)]
                test=T[np.isin(dom[T],active).any(1)]
                gap=near(verts[test],verts[body],61.)  # The shared check tests a 60 mm radius.
                print(role,side.strip(),name,j/2,round(gap,3),flush=True)
                assert 0<gap<=61

if __name__=='__main__':
    a=np.array([[[0.,0,0],[4,0,0],[2,-1,0]]])
    b=np.array([[[2.,-2,1],[2,2,1],[2,1,3]]])
    assert abs(distance(a,b)-1)<1e-8
    if sys.argv[1:]==['--arm']:
        arm_flags()
    else:
        for role in sys.argv[1:] or roles:check(role)
