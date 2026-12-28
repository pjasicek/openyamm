from actor import *
from collections import defaultdict
def subset(sel):return F[np.all(sel[F],axis=1)]
def obj(sel):return subset(sel),fast.edges(subset(sel)),np.flatnonzero(sel)
both=np.isin(tagsV,[a+s for s in 'LR' for a in ('Palm','Digits','Thumb')])
masks={'shaft':~both,'torso':np.isin(tagsV,['Doublet','Panels','Belt','Buckle','Hem','Hose','Fleece','Binding','Boot','Instep'])|ids('B_Head')|ids('B_Spine'),'head':ids('B_Head')&(tagsV=='Skin'),'hair':tagsV=='Lock'}
for s in 'LR':
    masks[s]=both&ids('B_'+s+'_')
    masks['hand'+s]=masks[s]|np.isin(tagsV,['Stud'+s,'Cuff'+s])
    masks['arm'+s]=ids('B_'+s+'_UpperArm')|ids('B_'+s+'_Forearm')|masks[s]
masks['lining']=np.isin(tagsV,['Panels','Hem'])
masks['trousers']=tagsV=='Hose'
masks['doublet']=tagsV=='Doublet'
masks['wool']=tagsV=='Fleece'
masks['forearms']=np.logical_or.reduce([ids('B_'+s+'_Forearm') for s in 'LR'])
parts={k:obj(v) for k,v in masks.items()}
parts['weapon']=pf+len(body.V),fast.edges(pf)+len(body.V),np.arange(len(body.V),len(body.V)+len(pv))
def hit(a,b):
    f,e,v=parts[a];h,i,j=parts[b]
    x=X[v];y=X[j]
    if np.any((x.max(0)<y.min(0))|(y.max(0)<x.min(0))):return
    if len(h)>1000:
        q=X[h];h=h[((q.max(1)>=x.min(0))&(q.min(1)<=x.max(0))).all(1)]
        if not len(h):return
    cuts=e[fast.pierce(X,e,X,h)]
    if not len(cuts):return
    d=fast.nearest(x,X,h,.06)[0]
    depth=max(-d.min(),0)*1000
    history[a+'-'+b].append((round(float(depth),2),k,len(cuts),str(tagsV[cuts[0,0]])+'/'+str(owner[cuts[0,0]]) if cuts[0,0]<len(tagsV) else 'bill'))
out=open(O/'checks/mesh.txt','w')
for c in body.clips:
    history=defaultdict(list)
    t,W=g.world(c);stats=[]
    for k in range(len(t)):
        X,_,_=scene(W,k)
        hit('shaft','weapon')
        hit('weapon','shaft')
        hit('lining','trousers')
        hit('forearms','doublet')
        hit('hair','head')
        hit('hair','wool')
        hit('trousers','lining')
        hit('forearms','wool')
        row=[X[:,2].min(),X[-len(pv):,2].min(),X[:-len(pv),2].max()]
        for s,other in [('L','R'),('R','L')]:
            hit(s,'weapon')
            hit('weapon',s)
            hit('hand'+s,'torso')
            hit('hand'+s,'arm'+other)
            wrist=center(W,k,'B_'+s+'_Hand')
            palm=wrist+C@W['B_'+s+'_Hand'][k,:3,:3]@[0,.077,-.048 if s=='L' else .048]
            grip=(palm-center(W,k,'Sword'))@C@W['Sword'][k,:3,:3]
            row.extend([grip[0],np.linalg.norm(grip[1:])])
        stats.append(row)
        print(c,k,*np.round(row,6),file=out)
    stats=np.array(stats)
    print(c,len(t),'min Z / prop Z / max Z / L along,rad / R along,rad',np.round(stats.min(0),4),np.round(stats.max(0),4),file=out)
    print(c,stats[:,1].min().round(3),stats[:,2].max().round(3))
    for label,events in history.items():
        print(label,len(events),max(events),[k for d,k,l,u in events if d>2][:16])
        print(c,label,events,file=out)
print('Pairs tested on each frame in both directions for weapon vs body, weapon vs each hand, lining vs trousers. Other pairs test source edges against target triangles. Only nonempty crossing lists are emitted. Ground and each grip in metres.',file=out)
out.close()
