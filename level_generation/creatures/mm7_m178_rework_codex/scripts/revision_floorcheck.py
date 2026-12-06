from revision_common import *
g=Glb(W/'arms.glb');m=Model(g);rows={}
for clip in ('Attack','Death','Dead'):
    t=np.linspace(0,m.clip_times(clip)[-1],321);minima=[]
    for sec in t:
        v=m.skinned_positions(m.world(m.sample(clip,sec)))[0][0];minima.append(v[:,1].min())
    i=np.argmin(minima);rows[clip]=dict(floor_mm=1000*minima[i],time=t[i])
save(W/'floorcheck.json',rows)
