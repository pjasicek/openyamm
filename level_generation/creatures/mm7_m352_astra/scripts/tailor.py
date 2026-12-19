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
if part=='head':
    assign(1,'Face Eye Pupil Iris Limbus Lash Brow')
    assign(2,'Beard Lip')
    groups[(tag=='Face')&(z<1475)]=2
    groups[groups==2]=1
    assign(3,'Neck')
    assign(4,'Hair')
    groups[np.isin(tag,['Forelock','Ear'])]=100+original[np.isin(tag,['Forelock','Ear'])]
    # Open only the hidden rear of the neck.
    neck=json.loads((work/'sections.json').read_text())['neck']
    cut([812,820,828,836,844]+[r[16] for r in neck])
    # Never cut the visible back. The two sides of the fall separate along the thin rim.
    outside=set(range(898,909))|set(range(1995,2005))
    inside=set(range(866,877))|set(range(1965,1975))
    for j in range(5):
        h=2240+42*j
        outside.update(range(h,h+21))
        inside.update(range(h+21,h+42))
    outside.update(range(2450,2606,2))
    inside.update(range(2451,2606,2))
    groups[(tag=='Hair')&np.isin(T,list(inside)).any(1)]=5
    rim=(groups==5)&np.isin(T,list(outside)).any(1)
    groups[rim]=100+original[rim]
else:
    # Front and back stitched at the sides and over the shoulder, and below the belt.
    assign(10,'Tunic')
    assign(11,'Skirt')
    assign(12,'Trousers')
    assign(13,'Sleeve')
    assign(14,'Cuff')
    groups[(tag=='Brass')&(abs(x)>185)]=13
    # Separate forearms from the hands along the wrist loop.
    assign(15,'Arm')
    sections=json.loads((work/'sections.json').read_text())
    shift=(len(V)-sections['arms'])//2
    for side in [0,1]:
        a=sections['armholes'][side]
        b=a[0]
        cut([b,b+(30 if side else 34),b+(15 if side else 17),2742+(7 if side==0 else 21)])
        cut([a[9]]+[3038+side*16+8+32*j for j in range(3)]+[3134+(5 if side==0 else 15)])
        s=sections['sleeve']
        cut([a[9]]+[r[len(r)//2]+side*shift for r in s[:10]])
        start=s[-1][-1]+1+side*shift
        cut([s[-1][6]+side*shift]+[start+i*12+6 for i in range(5)]+[start+68,start+84])
        cut([3668+side*353+11+14*j for j in range(14)])
        cut([3450+(5 if not side else 15)]+[3470+(8 if not side else 24)+j*32 for j in range(3)])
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
