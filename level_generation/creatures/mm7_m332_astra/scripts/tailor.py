"""Keep the automatic charts on small parts, cut the prominent panels along their construction seams."""
import bpy,numpy as np,sys,json
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
import uv_atlas as atlas
work=P/'work'
part=sys.argv[sys.argv.index('--')+1]
assert not (work/'uv.blend').exists()
d=dict(np.load(work/f'base_{part}.npz'))
source=np.load(work/'surface.npz')
V=source['v']/1000
T=source['tri'][d['which']]
tag=d['tags']
original=d['island']
q=V[T].astype(float)
x,y,z=q.mean(1).T*1000
groups=original+1000
cuts=set()
def cut(seq):
    for i,j in zip(seq,seq[1:]):cuts.add(tuple(sorted((i,j))))
def assign(k,labels):
    groups[np.isin(tag,labels.split())]=k
spec=json.loads((work/'sections.json').read_text())
if part=='head':
    assign(1,'Face Eye Pupil Iris Limbus Lash Brow Lip')
    assign(2,'Neck')
    cut([828,836,844]+[r[16] for r in spec['neck']])
    assign(3,'Hair')
    # The fall opens along its two narrow sides.
    r=spec['tail']
    assign(4,'Tail')
    for f in (0,.5):cut([a[int(f*len(a))] for a in r[3:]])
    assign(5,'Tie')
    cut([a[0] for a in r[:4]])
    cut([828,820,812,876,908,940,972,1004])
else:
    assign(10,'Trousers')
    for n,start in enumerate((3596,3965)):
        cut([3496+24*j+(6 if n==0 else 18) for j in range(4)]+[start+4+14*j for j in range(14)])
        cut([3593]+[start+10+14*j for j in range(14)])
    # Keep the sewn front and back panels continuous to their side seams.
    groups[(T.max(1)<3292)&(tag!='Lace')&(tag!='Brass')&(tag!='Chest')]=11
    cut([2559,2601,2580,2525])
    cut([2847,2885,2866,2539])
    cut([2622+39*j for j in range(6)]+[3274])
    cut([2904+37*j for j in range(6)]+[3286])
    for n,(s,e,rows) in enumerate(spec['arms']):
        groups[(T.max(1)>=s)&(T.max(1)<=rows[-1][-1])&(tag!='Brass')]=12
        cut([spec['armholes'][n][9]]+[a[8] for a in rows])
bpy.ops.wm.read_factory_settings(use_empty=True)
me=bpy.data.meshes.new(part)
idx,t=np.unique(T,return_inverse=True)
t=t.reshape(-1,3)
me.from_pydata(V[idx].tolist(),[],t.tolist())
me.update()
ob=bpy.data.objects.new(part,me)
bpy.context.collection.objects.link(ob)
ob.select_set(True)
bpy.context.view_layer.objects.active=ob
border={}
for f in me.polygons:
    for edge in f.edge_keys:border.setdefault(edge,set()).add(groups[f.index])
missing=cuts.copy()
for e in me.edges:
    edge=tuple(idx[list(e.key)])
    missing.discard(edge)
    e.use_seam=len(border[e.key])>1 or edge in cuts
assert not missing,sorted(missing)
me.uv_layers.new(name='Map')
bpy.ops.object.mode_set(mode='EDIT')
bpy.ops.mesh.select_all(action='SELECT')
bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',iterations=30,fill_holes=True,correct_aspect=False,margin=0.)
bpy.ops.object.mode_set(mode='OBJECT')
uv=np.array([p.uv[:] for p in me.uv_layers.active.data]).reshape(-1,3,2)
uv[groups>=100]=d['uv'][groups>=100]
# Separate the two folded thumb webs and the return behind the left helix.
for vertex in ([737] if part=='head' else [4750,5604]):
    f=(T==vertex).any(1)&(groups>=100)
    uv[f,:,0]+=10
islands=atlas._islands(uv,t)
area=np.linalg.norm(np.cross(q[:,1]-q[:,0],q[:,2]-q[:,0]),axis=1)*.5
for i in np.unique(islands):
    k=islands==i
    sign=atlas._signed(uv[k])
    if sign.sum()<0:
        uv[k,:,1]*=-1
        sign=-sign
    uv[k]*=np.sqrt(area[k].sum()/max(1e-12,abs(sign).sum()))
    ratio=atlas._stretch_ratio(uv[k],q[k],area[k])
    if (k.sum()>=100 and min(groups[k])<100) or sign.min()<=0:
        print(i,groups[k][0],k.sum(),np.unique(tag[k]).tolist(),round(ratio,2),'flips',(sign<=0).sum(),flush=True)
print('total',len(np.unique(islands)),atlas._stretch_ratio(uv,q,area),atlas._density_ratio(uv,area))
d.update(uv=uv,island=islands,group=groups)
np.savez(work/('flat_head.npz' if part=='head' else 'cut_body.npz'),**d)
