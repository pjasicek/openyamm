from pathlib import Path
import zipfile,struct,collections
f=zipfile.ZipFile(Path(__file__).resolve().parents[1]/'work/skin.npz')
def read(name,fmt):
    data=f.read(name+'.npy')
    return list(struct.iter_unpack('<'+fmt*3,data[10+int.from_bytes(data[8:10],'little'):]))
V=read('v','d')
F=read('f','q')
edges=collections.Counter()
for a,b,c in F:
    for s,t in [(a,b),(b,c),(c,a)]:
        if edges[t,s]>0:edges[t,s]-=1
        else:edges[s,t]+=1
e=list(edges.elements())
while e:
    loop=[]
    a,b=e[0]
    while True:
        e.remove((a,b));loop.append(a)
        u=next((x for x in e if x[0]==b),None)
        if u is None or b==loop[0]:break
        a,b=u
    print(len(loop),[tuple(round(q*100) for q in V[x]) for x in loop])
