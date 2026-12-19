"""Evaluate the candidate between keys at the review rate. Angles in degrees per 1/48 s."""
from motion import *
joints=[b+j for b in sides for j in ('UpperArm','Forearm','Hand','Foot')]+['B_Head']
def measure(m,k,times,check):
    nodes=[n.get('name') for n in m.glb.json['nodes']]
    indices=[nodes.index(j) for j in joints]
    frames=[]
    errors=[]
    for t in times:
        a=m.world(m.sample(k,t))
        frames.append(a[indices,:3,:3])
        if check:
            parts=[m.skinned_positions(a)[0][0]@C.T*1000]
            for name in props:
                mat=a[nodes.index(name)]
                parts.append((ref[name]@C@mat[:3,:3].T+mat[:3,3]*1000)@C.T)
            q=np.vstack(parts)
            pairs=hits(q)
            if len(pairs):errors.append([t,len(pairs),*map(int,tris[pairs[0],0])])
    R=np.array(frames)
    step=trans(R[1:])@R[:-1]
    result={}
    for name,value in [('step',step),('change',trans(step[1:])@step[:-1])]:
        angles=np.degrees(Rotation.from_matrix(value.reshape(-1,3,3)).magnitude()).reshape(-1,len(joints))
        result[name]=dict(zip(joints,angles.max(0).round(3)))
    if check:result['issues']=errors
    return result
old=Model(Glb(work/'before_install/mm6_figc.glb'))
new=Model(Glb(work/'candidate.glb'))
out={}
for k in roles:
    ts=np.arange(int(roles[k]*48+.0001)+1)/48
    a=measure(old,k,ts,False)
    b=measure(new,k,ts,True)
    out[k]=dict(installed=a,candidate=b,samples=len(ts))
    print(k,[max(v[i].values()) for v in (a,b) for i in ('step','change')],b['issues'][:4],flush=True)
(work.parent/'review/s2/preview48.json').write_text(json.dumps(out,indent=2))
assert not any(rec['candidate']['issues'] for rec in out.values())
