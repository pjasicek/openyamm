"""Vertex chains for the visible skin/hair boundary and cloak piping."""
from collections import Counter
import numpy as np

def hair_edge(faces,tags,v):
    counts=Counter(tuple(sorted((a,b))) for f,tag in zip(faces,tags) if tag=='Hair'
                   for a,b in zip(f,list(f[1:])+list(f[:1])))
    rim=[e for e,n in counts.items() if n==1]
    a=min(np.ravel(rim),key=lambda k:v[k][1]+abs(v[k][0]))
    path=[]
    while rim:
        path.append(a)
        e=next(e for e in rim if a in e)
        rim.remove(e)
        a=sum(e)-a
    if v[path[1]][0]<0:path=path[:1]+path[:0:-1]
    return np.array(path)

def curves(path,hem):
    if len(hem):
        for row in (hem[:len(hem)//2],hem[len(hem)//2:]):
            yield 'back',row,0,26
            yield 'side',row,90,25
        return
    from cameras import bust
    # Trace the near temple to the nape on each side. The opposite temple is hidden in profile.
    for i in range(6,11):
        angle=bust[i][0]
        if i in (6,7):row=path[np.arange(-27 if i==6 else -12,29)]
        elif i==9:row=path[35:-34]
        else:row=path[9:52] if i==8 else path[-9:-52:-1]
        yield str(i),row,angle,31
