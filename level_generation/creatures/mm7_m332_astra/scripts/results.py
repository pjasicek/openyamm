"""Check the GLB directly against Blender and record clearance and motion extremes."""
import hashlib
from motion import *
from measure import section

def continuity(p,r,loop):
    # Include the last-to-first change of velocity across a cyclic seam.
    if loop:
        p={k:np.concatenate((a[-2:-1],a)) for k,a in p.items()}
        r={k:np.concatenate((a[-2:-1],a)) for k,a in r.items()}
    def peak(a):return float(norm(a,axis=-1).max())
    dr={k:np.degrees(log(a[1:]@trans(a[:-1]))) for k,a in r.items()}
    angle,joint=max((peak(a),k) for k,a in dr.items())
    distance,link=max((peak(np.diff(a,axis=0)),k) for k,a in p.items())
    return dict(max_joint_step_deg=angle,joint=joint,max_step_mm=distance,link=link,
                head_dz2_mm=float(abs(np.diff(p['Head'][:,2],2)).max()),
                ankle_step_deg=[peak(dr[s+'Foot']) for s in sides],
                ankle_change_deg=[peak(np.diff(dr[s+'Foot'],axis=0)) for s in sides])

asset=model('new')
doc=asset.glb.json
prim,=asset.primitives
assert list(asset.clips)==list(roles) and len(asset.joints)==len(keys)<=110
assert len(doc['meshes'])==1 and doc['nodes'][-1]['name']=='Elf'
attributes=doc['meshes'][0]['primitives'][0]['attributes']
assert 'TEXCOORD_0' not in attributes and 'WEIGHTS_1' not in attributes
assert np.allclose(prim['weights'].sum(1),1) and np.all(prim['weights']>=0)
assert np.array_equal(prim['triangles'],T) and len(T)<=12000
stats=dict(joints=len(keys),weights=int(np.count_nonzero(prim['weights'],axis=1).max()),
           sha256={k:hashlib.sha256((work/k).read_bytes()).hexdigest() for k in ('stage2.blend','candidate.glb')})
for role,f in roles.items():
    skin_frames=np.load(work/(role+'_actual.npy'),mmap_mode='r')
    contacts=json.loads((work/(role+'_contacts.json')).read_text())
    assert len(contacts)==len(skin_frames)==2*f+1 and not any(q['pairs'] for q in contacts)
    minimum={k:min(q[k] for q in contacts) for k in contacts[0] if k not in ('frame','pairs','regions')}
    assert min(minimum.values())>0
    worst=0
    assert abs(asset.clip_times(role)[-1]-f/30)<1e-5
    for i,frame in enumerate(skin_frames):
        vertices,_=asset.skinned_positions(asset.world(asset.sample(role,i/60)))[0]
        worst=max(worst,float(norm(1000*vertices@C.T-frame,axis=-1).max()))
    assert worst<.03,(role,worst)
    d=np.load(work/(role+'_poses.npz'))
    p=dict(zip(keys,1000*d['X'].swapaxes(0,1)))
    r=dict(zip(keys,d['R'].swapaxes(0,1)))
    result=stats[role]=dict(samples=len(contacts),glb_max_mm=worst,min_mm=minimum,
                           steps=continuity(p,r,role in ('Standing','Walking','Jog')))
    if role in ('Walking','Jog'):
        a,b,t=fetch(*casts[role][0].split(),np.linspace(0,1,len(contacts)))
        result['donor_at_equal_phase']=continuity(a,b,True)
    if role=='Standing':
        torso=T[(tags=='Vest')|(tags=='Chest')]
        waist=[float(np.ptp(section(q,torso,Z,1180)[:,:,0])) for q in skin_frames]
        result['waist_mm']=[min(waist),max(waist)]
        assert max(abs(value-300) for value in waist)<1
        result['stance_mm']=float(norm(p['L Foot'][0]-p['R Foot'][0]))
        assert 250<=result['stance_mm']<=300
    if role=='Dead':
        result['floor_mm']={k:float(skin_frames[0,list(parts(k)),2].min()) for k in
                           ('Hair','Tie','Tail','End','Vest','Hand','Trousers','Sole')}
        for side,s in zip(('L','R'),(1,-1)):
            for k in ('Hand','Sole'):
                ids=[i for i in parts(k) if s*V[i,0]>0]
                result['floor_mm'][side+k]=float(skin_frames[0,ids,2].min())
        assert max(v for k,v in result['floor_mm'].items() if k!='End')<20
    print(role,'max skin difference %.6f mm'%worst)
# The tip follows the chest. Bound the separation from every shoulder or back triangle
# whose position changes under look. Unchanged triangles are in the base BVH tests.
frames=np.load(work/'Look_skin.npy',mmap_mode='r')
moving=(W[:,5:7].sum(1)>0)[T].any(1)
near=np.unique(T[moving&np.isin(tags,['Arm','Band','Trim','Chest','Vest','Neck'])])
tip=frames[:,list(parts('End')),2]
stats['look_tip_floor_mm']=float(tip.min())
stats['look_tip_below_moving_cloth_mm']=float((frames[:,near,2].min(1)-tip.max(1)).min())
assert stats['look_tip_below_moving_cloth_mm']>0 and stats['look_tip_floor_mm']>0
(out/'results.json').write_text(json.dumps(stats,indent=2)+'\n')
