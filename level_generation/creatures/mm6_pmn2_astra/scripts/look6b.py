"""Sample the runtime look extremes on the exported skin, including combined pitch and yaw."""
from motion import *
m=Model(Glb(P/'export/mm6_pmn2_astra.glb'))
extra='--s7' in sys.argv
stage=P/'work'/('s7' if extra else 's6b')
limits=[(-60,0),(60,0),(0,35),(0,-35),(-60,35),(-60,-35),(60,35),(60,-35)]
assert [n['name'] for n in m.glb.json['nodes'][:-1]]==keys
assert [keys[i] for i in [neck,head,hair]]==['mixamorig:Neck','mixamorig:Head','Nape']
indices=np.concatenate([np.load(P/'work/s4'/(k+'_ids.npy')) for k in ('Mage_A','MageHead')])
assert np.array_equal(np.unique(indices),np.arange(len(V)))
_,back=np.unique(indices,return_index=True)
prop=Model(Glb(P/'export/mm6_pmn2_staff_astra.glb'))
wood=prop.primitives[0]['positions']
_,ash=np.unique(np.load(P/'work/s4/Ash_ids.npy'),return_index=True)
def pose(world):
    return np.vstack([v for v,tr in m.skinned_positions(world)])[back]@C.T*1000
def descendants(i):
    return [i]+[j for c in m.glb.json['nodes'][i].get('children',[]) for j in descendants(c)]
chains=[descendants(j) for j in (neck,head)]
assert chains==[[neck,head,hair],[head,hair]]
samples=[]
body=[];pole=[]
standard=('Walking','Jog','Attack','Cast','Hit')
for role in ([k for k in roles if k not in standard] if extra else standard):
    for i,t in enumerate(m.clip_times(role)):
        base=m.world(m.sample(role,t))
        slot=base[staff]
        stick=(wood[ash]@slot[:3,:3].T+slot[:3,3])@C.T*1000
        for yaw,pitch in limits:
            # The engine applies half the world-space rotation about each updated pivot.
            # The engine decays its last look target once the actor starts dying.
            elapsed=t+(roles['Death']/60 if role=='Dead' else 0)
            amount=np.exp(-np.floor(elapsed*15)/15/.18) if role in ('Death','Dead') else 1.
            share=C.T@blend(I,turn(x=-pitch*amount,z=yaw*amount),.5)@C
            world=base.copy()
            for group in chains:
                pivot=world[group[0],:3,3].copy()
                world[group,:3,:3]=share@world[group,:3,:3]
                world[group,:3,3]=(world[group,:3,3]-pivot)@share.T+pivot
            body.append(pose(world).astype('f'))
            pole.append(stick)
            samples.append([role,i,yaw,pitch])
    print(role,len(samples),flush=True)
np.save(stage/'Look_glb.npy',np.asarray(body))
np.save(stage/'Look_stick.npy',np.asarray(pole,dtype='f'))
(stage/'looks.json').write_text(json.dumps(samples))
