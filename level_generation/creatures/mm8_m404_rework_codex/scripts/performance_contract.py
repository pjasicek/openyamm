"""Verify every original fitted channel on the approved actions and sample the transient wrist and weapon transfer."""
from common import *
import hashlib
sys.path.insert(0,str(SHARED/'gates'));import run_gates as gg
prior=ROOT/'work/review1_before/export/mm8_m404.glb';rigs=[gg.Glb(p) for p in (BODY,prior,EXPORT)]
indices=[{a['name']:a for a in r.doc['animations']} for r in rigs]
def tracks(r,a):
    rows={}
    for c in a['channels']:
        node=c['target']['node'];s=a['samplers'][c['sampler']]
        rows[(r.nodes[node]['name'],c['target']['path'])]=(r.accessor(s['input']),r.accessor(s['output']))
    return rows
receipt={};compare={}
for role in indices[1]:
    before,final=[tracks(r,aa[role]) for r,aa in zip(rigs[1:],indices[1:])]
    changed=sorted(' '.join(k) for k in set(before)|set(final) if k not in before or k not in final or
        any(not np.array_equal(a,b) for a,b in zip(before[k],final[k])))
    if role in ('Attack','Attack2','Walking','Hit','Standing','Fidget'):assert not changed,(role,changed)
    compare[role]=dict(previous_channels=len(before),revised_channels=len(final),changed=changed)
for name in ['Death','Dead','Attack','Attack2','Walking','Jog','Sprint']:
    keys=[np.unique(np.concatenate([g.accessor(s['input']).ravel() for s in cl[name]['samplers']])) for g,cl in zip(rigs,indices)]
    t=np.unique(np.r_[np.linspace(0,keys[0][-1],961),*keys,[.718] if name.startswith('Attack') else []]);t=np.unique(np.r_[t,(t[1:]+t[:-1])*.5])
    w=[g.pose(cl[name],t) for g,cl in zip(rigs,indices)]
    def error(node,sel):
        a,b=[ww[sel,g.names[node]] for ww,g in zip(w[1:],rigs[1:])]
        trans=np.linalg.norm(a[:,:3,3]-b[:,:3,3],axis=1)*1000
        ang=np.rad2deg((R.from_matrix(a[:,:3,:3]).inv()*R.from_matrix(b[:,:3,:3])).magnitude())
        return dict(max_pivot_mm=trans.max(),max_orientation_deg=ang.max(),at_max_pivot_s=t[sel][trans.argmax()])
    intervals={'all':np.ones(len(t),bool)}
    if name=='Death':intervals.update(held_left=t<=.1,held_right=t<=.35,flight_before_settle=(t>.35)&(t<=.805),settlement=t>.805)
    receipt[name]={k:{node:error(node,sel) for node in ['B_Pelvis','B_Spine','B_Head','B_L_Hand','B_R_Hand','Socket_Sword','B_L_Foot','B_R_Foot','Tail6']} for k,sel in intervals.items()}
save(ROOT/'review/correction1/performance-parity.json',dict(sources=[g.sha256 for g in rigs],channels=compare,world=receipt))
