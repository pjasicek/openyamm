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
assert target in ('head','body') and not (work/'uv.blend').exists()
size=2048 if target=='body' else 1024
bpy.ops.wm.read_factory_settings(use_empty=True)
d=np.load(work/'bound.npz')
V,T,tag,W=[d[k] for k in ('v','tri','tag','W')]
keys=np.load(work/'motion.npz')['names'].tolist()
head=d['head']
def make(part):
    which=np.where(head==(part=='head'))[0]
    idx,t=np.unique(T[which],return_inverse=True)
    t=t.reshape(-1,3)
    me=bpy.data.meshes.new(part)
    me.from_pydata(V[idx].tolist(),[],t.tolist())
    me.update()
    assert not me.validate(verbose=True)
    obj=bpy.data.objects.new(part,me)
    bpy.context.collection.objects.link(obj)
    for k,w in zip(keys,W[idx].T):
        group=obj.vertex_groups.new(name=k)
        for i in np.flatnonzero(w): group.add([int(i)],float(w[i]),'REPLACE')
    return obj,which,idx,t
other=make('head' if target=='body' else 'body')[0]
obj,which,idx,t=make(target)
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
# Keep PartUV on the complex shapes (especially the fingers). Re-flatten the
# portrait, sleeves and flat panels between their authored borders.
me=obj.data
cache=work/f'{target}_charts.npz'
if not cache.exists() or cache.stat().st_mtime<(work/'bound.npz').stat().st_mtime:
    report=uv_atlas.unwrap(obj,size=size,vis_objects=[other],partuv_threshold=1.22,
                           seam_rounds=4,packer='sparrow',sparrow_seconds=2,sparrow_runs=2,sparrow_fill=.46)
    assert not report['fallbacks'] and report['charts_used']=='partuv'
    np.savez(cache,uv=np.array([p.uv[:] for p in me.uv_layers.active.data]).reshape(-1,3,2),report=json.dumps(report))
cached=np.load(cache)
report=json.loads(str(cached['report']))
if not me.uv_layers:me.uv_layers.new()
def put(u):me.uv_layers.active.data.foreach_set('uv',u.astype('f').ravel())
def get():return np.array([p.uv[:] for p in me.uv_layers.active.data]).reshape(-1,3,2)
u=cached['uv']
put(u)
labels=tag[which]
pos=V[idx]
adj={}
for f,q in enumerate(t):
    for i in range(3):
        j,k=sorted([i,(i+1)%3],key=lambda j:q[j])
        adj.setdefault((q[j],q[k]),[]).append((f,u[f,[j,k]]))
portrait='Face Brow Eye Iris Limbus Lash Pupil Lip Neck'.split()
groups={k:'Skin' for k in portrait}
guides=['Band','Crown','Skin','Apron','Apron back','Sleeve','Collar']
for name in guides:groups[name]=name
label=[groups.get(k) for k in labels]
inner=set()
if target=='body':
    for side in (-1,1):
        ids=np.unique(t[labels=='Sleeve'])
        ids=ids[pos[ids,0]*side>0]
        assert len(ids)==188
        for n in [16]*5+[12]*9:
            inner.add(ids[n//2])
            ids=ids[n:]
sys.path.insert(0,str(P/'scripts'))
from texels import tier
for e in me.edges:
    pair=adj[e.key]
    if len(pair)!=2:continue
    (a,c),(b,h)=pair
    g=label[a]
    if g!=label[b] or (labels[a] in tier)!=(labels[b] in tier):
        cut=True
    elif g=='Sleeve':
        cut=all(i in inner for i in e.key)
    elif g:
        x,y,z=pos[list(e.key)].mean(0)
        cut=g in ('Skin','Band','Collar','Sash') and y>0 and np.max(np.abs(pos[list(e.key),0]))<1e-6
    else:
        cut=not np.array_equal(c,h)
    e.use_seam=bool(cut)
bpy.ops.object.mode_set(mode='EDIT')
bpy.context.scene.tool_settings.use_uv_select_sync=True
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',correct_aspect=False,margin=0,iterations=25)
bpy.ops.object.mode_set(mode='OBJECT')
u=get()
# The original parameterisation is better for deep folds on the hands and feet.
keep=np.isin(labels,['Calf','Lining','Shoe','Foot','Sole','Cuff','Cuff edge','Button','Hand','Nail','Skirt','Hem'])
u[keep]=cached['uv'][keep]
island=uv_atlas._islands(u,t)
xyz=pos[t]
area=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=-1)*.5
for i in np.unique(island):
    m=island==i
    ar=uv_atlas._signed(u[m])
    print(i,m.sum(),','.join(np.unique(labels[m])),np.round(area[m].sum()*100/area.sum(),2),int((ar<=0).sum()),flush=True)
    u[m]*=np.sqrt(area[m].sum()/max(1e-12,np.abs(ar).sum()))
if target=='body':
    # Ease the two banks of the cut between adjacent fingers apart before packing.
    for i,dy in [(3213,-.0017),(3378,.0027)]:
        tip=(t==i)&(np.isin(t,[3224,3378,3213]).sum(1)>=2)[:,None]
        assert tip.any()
        p=u[tip][0]
        u[(t==i)&(u==p).all(-1),1]+=dy
np.savez(work/f'{target}_flat.npz',uv=u,island=island,t=t,labels=labels,area=area)
packed,k=uv_atlas._sparrow(u,island,size,1.,4,6 if target=='head' else 12,4,.65)
put(packed)
report.update(final_islands=len(set(island)),final_sparrow_scale=k)
(P/f'review/s3/{target}_pack.json').write_text(json.dumps(report,indent=2))
assert np.array_equal([p.vertices[:] for p in me.polygons],t)
assert np.allclose([v.co[:] for v in me.vertices],V[idx],atol=1e-8)
uv=np.array([p.uv[:] for p in me.uv_layers.active.data]).reshape(-1,3,2)
assert np.isfinite(uv).all() and uv.min()>=0 and uv.max()<=1
np.savez(work/f'{target}_uv.npz',uv=uv,which=which,positions=V[T[which]],tags=tag[which],weights=W[idx])
