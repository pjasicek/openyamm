from common import *
import yaml
native=json.loads((C/'mm7_m242/manifest.json').read_text())['descriptor_animations']
rig=Model(Glb(OUT));rows=yaml.safe_load((OLD.parent/'mm7_actors.yml').read_text());result={}
for key,row in zip(native,rows):
    clips=row['clips']; timers={}
    for role,action in [('standing','standing'),('walking','walk'),('attack_melee','attack'),('attack_ranged','shoot'),('hit','hit'),('fidget','fidget'),('dying','death'),('dead','corpse')]:
        anim=native[key].get(action); bound=clips[role]
        assert bound in rig.clips
        timers[role]=dict(native_s=sum(f['duration_ms'] for f in anim['directions']['0'])/1000 if anim else None,
                            exported_s=round(rig.clip_times(bound)[-1],5),bound=bound)
    for k in ['attack_melee','attack_ranged']:assert row['animation']['events'][k]['impact']==1.164
    assert row['animation']['cast']=='Attack' and row['animation']['run']=='Walking'
    result[row['descriptor']]=timers
save('native-timing.json',result)
def extension(rig):
    pr=rig.primitives[0];j=pr['joints'];w=pr['weights'];names=[rig.glb.json['nodes'][i]['name'] for i in rig.joints]
    sel=np.array([names[i].startswith(('B_R_Finger','B_R_Hand')) for i in j[np.arange(len(j)),w.argmax(1)]])
    ts=np.unique(np.r_[np.arange(.7,1.501,1/144),1.164])
    h=np.c_[pr['positions'][sel],np.ones(sel.sum())]
    furthest=[]
    for t in ts:
        world=rig.world(rig.sample('Attack',float(t)));pal=world[rig.joints]@rig.inverse_binds
        pts=np.einsum('vij,vj->vi',np.einsum('vk,vkij->vij',w[sel],pal[j[sel]]),h)
        furthest.append(pts[:,2].max())
    furthest=np.array(furthest)
    return dict(target_impact_s=1.164,forwardmost_time_s=round(float(ts[furthest.argmax()]),4),
                forwardmost_m=round(float(furthest.max()),4),at_impact_m=round(float(furthest[ts==1.164][0]),4))
save('impact.json',dict(before=extension(Model(Glb(OLD))),candidate=extension(rig),source_event='HattackAir1/Rattack, 400 ms'))
