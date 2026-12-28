from motion import *
c=dict(np.load(P/'work/clips.npz')); X=skin(c['Death|R'],c['Death|p'])
for f in range(0,58): 
    z=X[f][:,2]; 
    if z.min()<-.003: i=z.argmin(); print(f,round(z.min()*1000),PARTS[part[i]])
