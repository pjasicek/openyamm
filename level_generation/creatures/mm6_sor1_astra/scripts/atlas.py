"""Temporary triangle copies with explicit seam edges, preserving the bind and corner order."""
import bpy, json, numpy as np, sys, tempfile
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
sys.dont_write_bytecode=True
import uv_atlas
work=P/'work'
out=P/'review/s3'
out.mkdir(exist_ok=True)
tempfile.tempdir=str(work)
target=sys.argv[sys.argv.index('--')+1]
assert target in ('head','body') and not (work/'uv.blend').exists()
s=json.loads((work/'sections.json').read_text())
d=np.load(work/'s2/rig.npz')
v=d['v']*.001
tri=d['tri']
tags=d['tags']
head=(tri.max(1)<=s['neck'][-1][-1]) | (tags=='Neck')
hand=np.isin(tags,['Hand','Nail'])
which=np.flatnonzero(head if target=='head' else ~head & (tags!='Brocade'))
bpy.ops.wm.read_factory_settings(use_empty=True)
def obj(name,pos,f):
    me=bpy.data.meshes.new(name)
    me.from_pydata(pos.tolist(),[],f.tolist())
    me.update()
    assert not me.validate()
    obj=bpy.data.objects.new(name,me)
    bpy.context.collection.objects.link(obj)
    return obj
def edges(row):
    return {tuple(sorted(pair)) for pair in zip(row,row[1:])}
cuts=set()
if target=='body':
    for i in [0,1]:
        arm_off=(s['armEnd']-s['arms'])//2*i
        leg_off=(s['legEnd']-s['leg'][0][0])//2*i
        cuts.update(edges([r[4 if len(r)==16 else 3]+arm_off for r in s['sleeve']]))
        cuts.update(edges([r[9 if len(r)==12 else 7]+leg_off for r in s['leg']]))
    for row in [s['chest'][8],s['inner'][0],s['outer'][0]]:
        cuts.update(edges(row+[row[0]]))
# Union triangle corners across each uncut shared edge. No vertex welding after this step.
T=tri[which]
edge={}
parent=list(range(T.size))
def root(i):
    while parent[i]!=i:
        parent[i]=parent[parent[i]]
        i=parent[i]
    return i
seams=[]
for j,row in enumerate(T):
    for k,b in enumerate(row):
        a=row[k-1]
        key=tuple(sorted((a,b)))
        ends={a:j*3+(k-1)%3,b:j*3+k}
        if key in edge:
            i,other=edge[key]
            if key in cuts or hand[which[j]]!=hand[which[i]]:
                seams.append([int(a),int(b)])
                continue
            for n in ends:parent[root(ends[n])]=root(other[n])
        edge[key]=(j,ends)
indices,faces=np.unique([root(i) for i in range(T.size)],return_inverse=True)
old=T.ravel()[indices]
faces=faces.reshape(-1,3)
assert np.array_equal(old[faces],T)
if target=='body':assert len(seams)>100
remaining=np.setdiff1d(np.arange(len(tri)),which)
other=obj('occlusion',v,tri[remaining])
part=obj(target,v[old],faces)
for k,name in enumerate(d['names']):
    group=part.vertex_groups.new(name=str(name))
    for i,j in zip(*np.where(d['joints'][old]==k)):
        weight=d['weights'][old[i],j]
        if weight:group.add([int(i)],float(weight),'REPLACE')
if target=='body':
    group=part.vertex_groups.new(name='Gloveless')
    group.add(np.unique(faces[hand[which]]).tolist(),1.,'REPLACE')
bpy.context.view_layer.objects.active=part
part.select_set(True)
body=target=='body'
report=uv_atlas.unwrap(part,size=2048 if body else 1024,vis_objects=[other],weld=0,
    group_factors={'Gloveless':1.5},partuv_threshold=1.25 if body else 1.105,
    height_share=.951 if body else 1,seam_rounds=6 if body else 2,
    sparrow_seconds=32 if body else 11,sparrow_runs=5)
report['forced_borders']=seams
(out/(target+'_pack.json')).write_text(json.dumps(report,indent=2))
assert report['charts_used']=='partuv' and report['packer_used']=='sparrow',report['fallbacks']
assert np.array_equal([p.vertices[:] for p in part.data.polygons],faces)
uv=np.array([p.uv[:] for p in part.data.uv_layers.active.data]).reshape(-1,3,2)
assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
print(target,report['fallbacks'],len(seams),np.linalg.det(uv[:,1:]-uv[:,:1]).sum()/2)
np.savez(work/(target+'_packed.npz'),which=which,uv=uv)
