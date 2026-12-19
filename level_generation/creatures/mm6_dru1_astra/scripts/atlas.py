"""Run once per texture set on the final bind. The upload is a static, neutral Blender export."""
from pathlib import Path
import bpy,sys,json,tempfile
import numpy as np
P=Path(__file__).resolve().parents[1]
work=P/'work'
sys.dont_write_bytecode=True
sys.path.insert(0,str(P.parent/'claude_shared'))
import uv_atlas
tempfile.tempdir=str(work)
target=sys.argv[sys.argv.index('--')+1]
assert target=='head' and not (work/'stage3_unpainted.blend').exists()
size=2048 if target=='body' else 1024
bpy.ops.wm.read_factory_settings(use_empty=True)
d=np.load(work/'surface.npz')
V,T,tag=[d[k] for k in ('v','tri','tag')]
motion=np.load(work/'motion.npz')
W=motion['weights']
keys=motion['names'].tolist()
section=json.loads((work/'sections.json').read_text())
head=np.isin(tag,['Face','Hair','Brow','Neck','Eye','Iris','Limbus','Lash','Pupil','Lip'])
head|=(tag=='Skin') & np.isin(T,T[tag=='Neck']).any(1)
border=np.intersect1d(T[head],T[~head])
assert len(border)==16 and np.isin(border,T[tag=='Gold']).all()
zone=np.full(len(T),'base',dtype='U16')
zone[np.isin(tag,['Hand','Nail'])]='digits'
zone[np.isin(tag,['Bodice','Leather edge','Belt','Panel','Panel back','Scroll'])]='leather'
zone[(tag=='Gold') & (abs(V[T,0]).max(1)<.135) & (V[T,2].mean(1)<1.17)]='leather'
zone[np.isin(tag,['Hood lining','Lining'])]='lining'
factors={'digits':1.5,'leather':1.25,'lining':.5}
# Split only the unwrap copy, then transfer by original face and corner index.
seams=set()
def cut(row,closed=False):
    for a,b in zip(row,list(row[1:])+([row[0]] if closed else [])):
        seams.add(tuple(sorted((a,b))))
for rows in section['arms']:
    cut([r[len(r)//2] for r in rows])
    for i in [5,10,16,21]:cut(rows[i],True)
for rows in section['legs']:
    cut([r[14 if len(r)==16 else 11] for r in rows])
for rows in section['waves']:
    cut([r[10] for r in rows[9:]])
for tip in json.loads((work/'tips.json').read_text()):
    cut([r[-1] for r in tip['rows']]+[tip['tip']])
for hood in section['Hood']:cut([r[7] for r in hood])
# Four strips can pack between the broad panels. A closed hem encloses wasted space.
for side in (0,-1):
    for row in (0,3,5,-1):
        cut(np.array(section['Cloak'])[:,row,side])
    for row in (2,7):
        cut(np.array(section['rails'])[side,:,row])
for rows in np.unique(T[tag=='Cuff']).reshape(2,4,12):
    i=rows[-1,-1]+1
    cut([*rows[:,6],*[i+j for j in (5,15,25,35,45,56,68,82)]])
    cut(rows[-1],True)
for i in [0,-1]:cut(section['belt'][i],True)
cut([r[10] for r in section['belt']])
patch=zone.copy()
separate=np.isin(tag,['Cloak','Rim','Lining','Hood','Roll','Hood lining','Hair','Panel','Panel back','Sole','Heel'])
patch[separate]=tag[separate]
def make(part):
    which=np.where(head==(part=='head'))[0]
    faces=T[which]
    parents=list(range(faces.size))
    def root(i):
        while parents[i]!=i:i=parents[i]
        return i
    seen={}
    for i,face in enumerate(faces):
        for j in range(3):
            a,b=face[j],face[(j+1)%3]
            key=tuple(sorted((a,b)))
            if key in seams:continue
            u,v=i*3+j,i*3+(j+1)%3
            if key in seen:
                other,p,q=seen[key]
                if patch[which[other]]!=patch[which[i]]:continue
                assert faces.flat[q]==a and faces.flat[p]==b
                parents[root(u)]=root(q)
                parents[root(v)]=root(p)
            else:seen[key]=(i,u,v)
    ids,t=np.unique([root(i) for i in range(faces.size)],return_inverse=True)
    t=t.reshape(-1,3)
    idx=faces.ravel()[ids]
    assert np.array_equal(idx[t],faces)
    me=bpy.data.meshes.new(part)
    me.from_pydata(V[idx].tolist(),[],t.tolist())
    me.update()
    assert not me.validate()
    obj=bpy.data.objects.new(part,me)
    bpy.context.collection.objects.link(obj)
    for k,w in zip(keys,W[idx].T):
        group=obj.vertex_groups.new(name=k)
        for i in np.flatnonzero(w): group.add([int(i)],float(w[i]),'REPLACE')
    for label in factors:
        ids=t[zone[which]==label]
        if ids.size:
            obj.vertex_groups.new(name=label).add(np.unique(ids).tolist(),1.,'REPLACE')
    return obj,which,idx,t
other=make('head' if target=='body' else 'body')[0]
obj,which,idx,t=make(target)
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
report=uv_atlas.unwrap(obj,size=size,vis_objects=[other],weld=0,group_factors=factors,partuv_threshold=1.105 if target=='head' else 1.25,
                       seam_rounds=1 if target=='head' else 6,
                       sparrow_seconds=12 if target=='head' else 19)
print('LAYOUT',report,flush=True)
(P/f'review/s3b/{target}_pack.json').write_text(json.dumps(report,indent=2))
assert not report['fallbacks'] and report['charts_used']=='partuv' and report['packer_used']=='sparrow'
me=obj.data
assert np.array_equal([p.vertices[:] for p in me.polygons],t)
assert np.allclose([v.co[:] for v in me.vertices],V[idx],atol=1e-8)
uv=np.array([p.uv[:] for p in me.uv_layers.active.data]).reshape(-1,3,2)
assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
np.savez(work/f'{target}_uv.npz',uv=uv,which=which,positions=V[T[which]],tags=tag[which],weights=W[np.unique(idx)],zone=zone[which])
