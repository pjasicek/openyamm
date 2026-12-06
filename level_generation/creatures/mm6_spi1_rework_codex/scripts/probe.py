"""Quick direct source check of every stance before cooking a gait change."""
from physical import *
file=Path(sys.argv[1]);m=Model(Glb(file));s=surfaces(m)[0]
nodes=[n['name'] for n in m.glb.json['nodes']];dom=np.array([nodes[m.joints[i]] for i in s.j[np.arange(len(s.w)),np.argmax(s.w,axis=1)]])
for clip,(stride,duty,lead) in roles.items():
    ph=np.linspace(0,1,289);end=m.clip_times(clip)[-1]
    ids=[(lambda a:a[s.xyz[a,1].argmin()])(np.flatnonzero(dom=='Tarsus_'+l)) for l in legs]
    pts=np.array([s.skin(palette(m,clip,t*end))[ids] for t in ph])
    for j,l in enumerate(legs):
        shift=(0 if l in group else .5)+lead*(int(l[1])-1)
        p=np.r_[ph[:-1],ph+1];v=np.vstack([pts[:-1,j],pts[:,j]])
        sel=(p>=1-shift-1e-8)&(p<=1-shift+duty+1e-8)
        f=v[sel].copy();f[:,2]+=p[sel]*stride
        print(clip,l,'horizontal mm',round(float(pdist(f[:,[0,2]]).max())*1000,3),'floor mm',np.round([1000*f[:,1].min(),1000*f[:,1].max()],2))
