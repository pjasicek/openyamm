from revision_common import *
g=Glb(PARENT);m=Model(g);names={n['name']:i for i,n in enumerate(g.json['nodes'])}
p=m.primitives[0];v=p['positions'];dom=np.array(m.joints)[p['joints'][np.arange(len(v)),p['weights'].argmax(1)]]
for clip in ('Standing','Walk2','Walking','Running','Jog'):
    d=m.clip_times(clip)[-1];t=np.linspace(0,d,49);w=np.asarray([m.world(m.sample(clip,t0)) for t0 in t]);vp=np.array([m.skinned_positions(x)[0][0] for x in w])
    for s in 'LR':
        js=[names[f'B_{s}_{n}'] for n in ('Thigh','Calf','Foot','Toe0')];mask=np.isin(dom,js[2:])&(v[:,1]<.12);a,b,c,e=(w[:,j,:3,3] for j in js)
        h=vp[:,mask,1].min(1)
        print(clip,s,'hip',a.mean(0).round(3),'lengths',np.linalg.norm(b-a,axis=1).mean().round(3),np.linalg.norm(c-b,axis=1).mean().round(3),'ankle',c.mean(0).round(3),'knee front',np.mean(b-(a+c)*.5,axis=0).round(3),'low',np.round(np.where(h<.010)[0]/48,2),'toe',e.mean(0).round(3))
