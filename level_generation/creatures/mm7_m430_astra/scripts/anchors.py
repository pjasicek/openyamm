from contacts import *
parts=[]
for side in 'RL':
    sub=[]
    for s in np.split(np.flatnonzero(verts==side+'Tails'),3):
        f=faces[np.isin(faces,s).all(1)]
        sub.append((s,f,fast.edges(f)))
    parts.append((side,group(side+'Cuff '+side+'Inside'),sub))
for c in sys.argv[1:] or clips:
    t,p,q,w=motion(c)
    miss=[]
    for i in range(len(t)):
        x=p(i)
        for side,other,sub in parts:
            loose=[j for j,s in enumerate(sub) if not test(x,s,other)[0]]
            if loose:miss.append((i,side,loose))
    print(c,len(t)*6,'roots tested, misses',miss,flush=True)
