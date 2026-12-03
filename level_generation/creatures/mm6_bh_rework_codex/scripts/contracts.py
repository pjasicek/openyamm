"""Audit the fitted source, sampled geometry, five staged bindings and the actual private cook."""
from pathlib import Path
import copy,csv,hashlib,json,sys
import numpy as np
from scipy.spatial.transform import Rotation as R
import yaml
from glb import Glb as Source
P=Path(__file__).resolve().parents[1]; C=P.parent/'claude_shared';repo=P.parents[2]
sys.path[:0]=[str(C/'floor'),str(C/'postprocess')]
from glb_pose import Model,Glb
import floor_audit,gait_audit
def sha(f): return hashlib.sha256(f.read_bytes()).hexdigest()
def model(f): return Model(Glb(f))
def pos(m,w): return m.skinned_positions(w)[0][0]
def relative(m,i,w):
    p=m.parent[i]
    r=R.from_matrix(m.world({})[p,:3,:3])
    return r*R.from_matrix(w[p,:3,:3]).inv()*R.from_matrix(w[i,:3,:3])*R.from_matrix(m.world({})[i,:3,:3]).inv()
oldpath=P/'work/before_rework/mm6_bh.glb'; newpath=P/'export/mm6_bh.glb'; root=P/'work/roots/after'
rel='worlds/mm6/models/mm6_bh.glb'
old,new=model(oldpath),model(newpath); a,b=Source(oldpath),Source(newpath)
cooked=Source(root/rel); assert cooked.doc['asset']['extras']['openyamm_cooked']['source_sha256']==sha(newpath)
sha_record=dict(source=sha(oldpath),candidate=sha(newpath),runtime_before=sha(P/'work/before_rework/runtime/mm6_bh.glb'),
    runtime_candidate=sha(root/rel),binary=sha(repo/'build/game/openyamm'),cooker=sha(repo/'build/game/openyamm_model_texture_cook'),
    donor=sha(P.parent/'mm9_eye_claude/source/tier1/orbus1.glb'),abc=sha(repo/'mm9/extracted/MODELS/MODELS/EVILEYETERROR.abc'))
assert sha(repo/'assets_source'/rel)==sha_record['source']; assert sha(repo/'assets_dev'/rel)==sha_record['runtime_before']
assert a.doc['materials']==b.doc['materials'] and a.doc['extensions']==b.doc['extensions']
tris=[]
for i,(ma,mb) in enumerate(zip(a.doc['meshes'],b.doc['meshes'],strict=True)):
    x,y=ma['primitives'][0],mb['primitives'][0]
    assert np.array_equal(a.accessor(x['indices']),b.accessor(y['indices']))
    for k in ('POSITION','NORMAL')+(('TEXCOORD_0',) if i>=2 else ()):
        assert np.array_equal(a.accessor(x['attributes'][k]),b.accessor(y['attributes'][k]))
    tris.append(len(b.accessor(y['indices']))//3)
for i in range(4,12):
    assert a.view_bytes(a.doc['images'][i]['bufferView'])==b.view_bytes(b.doc['images'][i]['bufferView'])
oldrest=old.world({});newrest=new.world({})
assert set(old.clips)==set(new.clips) and np.allclose(pos(old,oldrest),pos(new,newrest),atol=2e-6)
pupil=np.r_[np.load(P/'work/pupil.npy'),1]; socket=np.array([-.002,.325824,.075077,1])
# Reconstruct the visible landmark through the weighted eyeball and independently through Head.
h,e=3,0; eye_local=np.linalg.inv(newrest[e])@pupil
eye_vertices=old.primitives[0]['joints'][:,0]==2
assert np.all(new.primitives[0]['weights'][eye_vertices,0]>.9999)
assert np.all(new.primitives[0]['joints'][eye_vertices,0]==2)
vtri=old.primitives[0]['triangles']; xyz=old.primitives[0]['positions']
area=np.linalg.norm(np.cross(xyz[vtri[:,1]]-xyz[vtri[:,0]],xyz[vtri[:,2]]-xyz[vtri[:,0]]),axis=1)
surface=np.bincount(vtri.flatten(),weights=np.repeat(area/3,3),minlength=len(xyz));surface/=surface.sum()
quality={}
for c in new.clips:
    duration=new.clip_times(c)[-1]; assert abs(old.clip_times(c)[-1]-duration)<2e-6
    elapsed=np.linspace(0,duration,round(duration*96)+1)
    lows=[]; pupils=[]; diff=[]; jaw=[]; tip=[]; original_socket=[]
    for j,t in enumerate(elapsed):
        w=new.world(new.sample(c,t)); posed=pos(new,w); lows.append(posed[:,1].min())
        pupils.append(np.linalg.norm((w[e]@eye_local-w[h]@socket)[:3]))
        if j%4==0:
            wo=old.world(old.sample(c,t)); before=pos(old,wo)
            diff.append(np.sqrt(surface@np.sum((posed-before)**2,axis=1)))
            # Remove skull motion and compare the actual deformation at the beard tips.
            def headspace(points,world,rest):
                f=rest[h]@np.linalg.inv(world[h]);return points@f[:3,:3].T+f[:3,3]
            tip.append(np.linalg.norm(headspace(posed,w,newrest)-headspace(before,wo,oldrest),axis=1)[(xyz[:,1]<.14)&(xyz[:,2]>.29)].max())
            jaw.append(float(np.rad2deg(relative(new,1,w).magnitude())))
            original_socket.append(np.linalg.norm((wo[e]@eye_local-wo[h]@[-.0081,.2761,-.1613,1])[:3]))
    w0=new.world(new.sample(c,0));we=new.world(new.sample(c,duration))
    closure=np.linalg.norm(pos(new,w0)-pos(new,we),axis=1).max()
    quality[c]=dict(duration=duration,min_y=min(lows),max_lowest_y=max(lows),pupil_error=max(pupils),
        previous_pupil_error_range=[min(original_socket),max(original_socket)],peak_surface_rms_difference=max(diff),
        peak_head_relative_tendril_difference=max(tip),jaw_angle_max=max(jaw),endpoint_surface_difference=closure)
    assert max(pupils)<1e-5 and min(lows)>-.012
    if c in ('Standing','Walking','Running','Fidget','Dead'): assert closure<2e-5
held=np.max(np.linalg.norm(pos(new,new.world(new.sample('Death',1)))-pos(new,new.world(new.sample('Dead',0))),axis=1))
assert held<1e-5
# Moving attack/cast uses the skeleton below Head over a playing gait above it.
for action in ('Attack','Cast'):
    over=new.sample(action,.421 if action=='Attack' else .411)
    for gait in ('Walking','Running'):
        mix=new.sample(gait,.25); mix.update({i:v for i,v in over.items() if i!=4})
        # head and its descendants absent in the upper clip use their own bind TRS inside a full-weight layer.
        for i in [*range(4),*range(7,len(new.rest))]:
            if i not in over: mix[i]=new.rest[i]
        assert np.max(abs(pos(new,new.world(mix))-pos(new,new.world(over))))<2e-5
donor=model(P.parent/'mm9_eye_claude/source/tier1/orbus1.glb')
dw=donor.world(donor.sample('HattackAir1',.471)); dr=donor.world(donor.sample('standair',0))
cw=new.world(new.sample('Attack',.421))
donor_labels=[n['name'] for n in donor.glb.json['nodes']];errors={}
for i,n in enumerate(b.doc['nodes']):
    if 'mm9_joint' not in n.get('extras',{}):continue
    j=donor_labels.index(n['extras']['mm9_joint']); parent=donor.parent[j]
    expected=R.from_matrix(dr[parent,:3,:3])*R.from_matrix(dw[parent,:3,:3]).inv()*R.from_matrix(dw[j,:3,:3])*R.from_matrix(dr[j,:3,:3]).inv()
    expected=R.from_rotvec(n['extras']['rotation_gain']*expected.as_rotvec())
    errors[n['name']]=np.rad2deg((relative(new,i,cw).inv()*expected).magnitude())
assert max(errors.values())<.015,errors
floor=[];gaits=[];contracts=[]; scenarios={}
# The shared floor/gait tools accept absolute model paths. Their table roots point at this private snapshot.
floor_audit.ROOT=gait_audit.ROOT=P/'work/xeen_check'
for world in ('mm6','xeen'):
    rows=yaml.safe_load((P/f'integration/{world}_actors.yml').read_text())
    actual=yaml.safe_load((root/f'worlds/{world}/models/actors.yml').read_text())['actors']
    assert [r for r in actual if r.get('model')==rel]==rows
    for row in rows:
        anim=row['animation']; mapped=dict(row['clips'],run=anim['run'],cast=anim['cast'])
        assert set(mapped.values())==set(new.clips) and row['death_effect']=='disintegration'
        assert anim['upper_body_root']=='Head' and anim['look']['nodes']==['Head']
        for role in ('attack_ranged','cast'):
            event=anim['events'][role];assert event['glow']==['head'] and event['release']=='head'
        assert anim['sockets']['head']==dict(node='Head',offset=socket[:3].tolist())
        contracts.append(dict(world=world,descriptor=row['descriptor'],skin=row['skin'],roles=mapped,events=anim['events']))
    rows=copy.deepcopy(rows)
    for r in rows:r['model']=str(newpath)
    floor.extend(floor_audit.audit(world,None,2.5,.01,rows))
    if world=='xeen':
        # The stock gait tool only reads the engine speed table. Supply its missing world contribution for this audit.
        native=gait_audit.monster_speeds
        data=floor_audit.read_table(root/'worlds/xeen/data_tables/monster_data.txt')
        speed={r[2]:float(r[13]) for r in data if r[2].startswith('Xeen Eye')}
        gait_audit.monster_speeds=lambda ruleset: {**native(ruleset),**speed}
        old_hurry=gait_audit.hurry_multipliers
        gait_audit.hurry_multipliers=lambda: {**old_hurry(),**{k:gait_audit.PURSUE for k in speed}}
        scales=floor_audit.standing_sprite_scales; floor_audit.standing_sprite_scales=lambda:scales('xeen')
    gaits.extend(gait_audit.audit(world,None,rows))
assert len(floor)==len(gaits)==len(contracts)==5 and not any(r['problems'] for r in floor) and not any(r['flagged'] for r in gaits)
report=dict(hashes=sha_record,triangles=tris,joints=[len(old.joints),len(new.joints)],
    binding_contracts=contracts,floor=floor,gait=gaits,clips=quality,death_to_dead_surface_error=held,donor_bite_error_degrees=errors)
(P/'review/contracts.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(sha_record,indent=2))
