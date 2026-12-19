"""Record the two triangles removed and the fan replaced by each eligible edge collapse."""
from reduce5 import *
from collections import defaultdict

def library(l):
    faces=[]
    regions=[]
    changes=[]
    removed=[]
    charts=[]
    for item in ('','wand'):
        d=dict(np.load(work/f'{item}path{l}.npz'))
        tri=d['start'].copy()
        labels=d['regions'] if not item else np.repeat('wand',len(tri))
        src=np.zeros_like(tri)
        if not item:
            src=d['original'].copy()
        first=len(faces)
        indices=np.arange(len(tri))+first
        faces.extend(tri.tolist())
        regions.extend(labels)
        charts.extend(src.tolist())
        adjacent=defaultdict(set)
        for i,t in enumerate(tri):
            for x in t:adjacent[x].add(i)
        for x,y in d['history']:
            before=[]
            after=[]
            local=sorted(adjacent[x])
            shared=adjacent[x]&adjacent[y]
            assert len(shared)==2
            edge={src[i,tri[i]==x][0]:src[i,tri[i]==y][0] for i in sorted(shared,reverse=True)}
            for i in local:
                before.append(indices[i])
                if i in shared:
                    for z in tri[i]:adjacent[z].remove(i)
                    tri[i]=-1
                else:
                    adjacent[y].add(i)
                    k=np.argmax(tri[i]==x)
                    tri[i,k]=y
                    if labels[i]=='head':src[i,k]=edge[src[i,k]]
                    indices[i]=len(faces)
                    after.append(len(faces))
                    faces.append(tri[i].tolist())
                    regions.append(labels[i])
                    charts.append(src[i].tolist())
            del adjacent[x]
            changes.append((before,after))
            removed.append(int(x)+(len(bind) if item else 0))
        assert np.array_equal(d['end'],tri)
        if not item:
            head=(labels=='head')&(tri[:,0]>=0)
            assert np.array_equal(d['source'][head],src[head])
    regions=np.array(regions)
    faces=np.array(faces,'i')
    a=regions=='head'
    charts=np.array(charts)
    assert (keys[charts[a],0]==faces[a]).all()
    np.savez(work/f'library{l}.npz',faces=faces,regions=regions,charts=uv[charts],removed=removed)
    (work/f'changes{l}.json').write_text(json.dumps(changes,default=int))
    print(l,len(faces),len(changes))
if __name__=='__main__':
    for l in [2,3]:library(l)
