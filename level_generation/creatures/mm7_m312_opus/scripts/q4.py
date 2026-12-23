from mot import *
d=np.load(P/'work/clips.npz')
for c in ('Attack','Hit','Fidget2','Fidget3','Talk'):
    a=np.degrees(Ro.from_matrix(d[c+'|R'][0]@T_(d['Standing|R'][0])).magnitude()); print(c,{NM[i]:float(a[i].round(1)) for i in range(NJ) if a[i]>.5}, 'pos mm', (np.linalg.norm(d[c+'|p'][0]-d['Standing|p'][0],axis=1).max()*1000).round(1))
