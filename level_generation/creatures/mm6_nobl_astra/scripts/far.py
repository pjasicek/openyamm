"""Use the shared collapse per connected piece. Global reduction deletes the clasp, buckle and insteps."""
from pathlib import Path
import numpy as np
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import sys,os,json
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
import build_lods as bl
import unwrap_lods as unwrap
import transfer_textures as tt
folder=Path(os.environ['LOD_REPAIR_RUN'])/P.name
out=folder/'bake_fitted'
out.mkdir(parents=True,exist_ok=True)
doc,raw=bl.read_glb(P/'work/variants.glb')
data=bytearray(raw)
base=doc['meshes'][0]
# Counts identify the connected pieces of this frozen topology. Paired parts have identical budgets.
budgets={
    4078:(758,438),1424:(252,148),216:(66,38),128:(32,18),124:(38,26),
    102:(30,18),94:(22,14),80:(18,0),70:(12,0),60:(20,14),36:(12,0),32:(12,0),28:(14,0),
    3464:(376,208),300:(60,36),190:(92,60)}
def cape(faces,level):
    # Keep both layers on the same grid so an inner fold never cuts across an outer fold.
    s=json.loads((P/'work/sections.json').read_text())
    d=np.load(P/'work/bound.npz')
    t=d['tri'][~d['head']]
    tags=d['tag'][~d['head']]
    lo,hi=s['back']
    m=(t.min(1)>=lo)&(t.max(1)<hi)
    rows,cols=(([0,1,2,3,5,6],[0,2,4,7,9,11,13,16,19,21,23,24,26]) if level==2 else
               ([0,2,3,5,6],[0,2,5,8,13,17,21,24,26]))
    def remap(n,keep):return np.array(keep)[np.argmin(abs(np.arange(n)[:,None]-keep),axis=1)]
    layer,y,x=np.indices((2,7,27))
    retained=(lo+layer*189+remap(7,rows)[y]*27+remap(27,cols)[x]).ravel()
    lookup={(tag,k):j for tag,tri,orig in zip(tags[m],t[m],faces[m]) for k,j in zip(tri,orig)}
    reduced=retained[t[m]-lo]
    corners=np.array([[lookup[tag,k] for k in tri] for tag,tri in zip(tags[m],reduced) if len(set(tri))==3])
    assert len(corners)==4*len(rows)*len(cols)-4
    return corners

def hand_metric(pr,v):
    # Raise the cost of collapsing across fingers. Corner attributes still come from LOD0.
    acc=doc['accessors'][pr['attributes']['POSITION']]
    offset=doc['bufferViews'][acc['bufferView']]['byteOffset']
    metric=bytearray(data)
    pos=np.frombuffer(metric,'<f4',count=len(v)*3,offset=offset).reshape(-1,3)
    m=(abs(v[:,0])>.34)&(v[:,1]<1.04)&(v[:,1]>.77)
    wrist=np.column_stack([np.sign(v[m,0])*.399,np.full(m.sum(),.97),np.full(m.sum(),.017)])
    pos[m]+=(v[m]-wrist)*1.3
    return metric

def reduce(pr,level):
    v=bl.floats(doc,data,pr['attributes']['POSITION'])
    _,weld=np.unique(v,axis=0,return_inverse=True)
    faces=bl.source_faces(doc,data,pr)
    a=weld.ravel()[faces]
    n,cc=connected_components(coo_matrix((np.ones(a.size),(a.ravel(),np.roll(a,1,1).ravel())),
                                        shape=(len(np.unique(weld)),)*2),directed=False)
    parts=[]
    added=[]
    for j in range(n):
        f=faces[cc[a[:,0]]==j]
        if len(f)==752:
            parts.append(cape(faces,level))
            continue
        count=budgets[len(f)][level-2]
        if not count:continue
        idx=bl.append_accessor(doc,data,dict(componentType=5123,type='SCALAR',count=f.size),f.astype('<u2').tobytes())
        corners,extra=bl.decimate_primitive(doc,hand_metric(pr,v) if len(f)==4078 else data,dict(pr,indices=idx),count/len(f))
        corners[corners<0]-=len(added)
        parts.append(corners)
        added.extend(extra)
    result=bl.subset_primitive(doc,data,pr,np.vstack(parts),added)
    bl.drop_inverted_parts(doc,data,result)
    return result

for level in (2,3):
    body=dict(name=f'Swordsman_LOD{level}',primitives=[reduce(pr,level) for pr in base['primitives']])
    doc['meshes'][level]=body
    shadow=bl.merge_body_shadow(doc,data,body)
    shadow['primitives'][0]['extensions']=body['primitives'][0]['extensions']
    bl.tuck_shadow(doc,data,shadow,base,level)
    bl.drop_inverted_parts(doc,data,shadow['primitives'][0])
    doc['meshes'][level+4]=shadow
    print(level,bl.triangles(doc,level),flush=True)
bl.write_glb(folder/'fitted.built.glb',doc,bytes(bl.compact(doc,data)))
doc,data=bl.read_glb(folder/'fitted.built.glb')
for level in (2,3):
    meta={}
    for i,far in enumerate(doc['meshes'][level]['primitives']):
        size=1024>>((level-1)+i)
        v=bl.floats(doc,data,far['attributes']['POSITION'])
        faces=bl.source_faces(doc,data,far)
        meta[f'p{i}_uv']=unwrap.unwrap(v,faces,size)
        meta[f'p{i}_size']=size
    np.savez(out/f'lod{level}.npz',**meta)
sys.argv=['transfer_textures.py',str(folder/'fitted.built.glb'),'Swordsman',str(out)]
tt.main()
