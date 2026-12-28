"""uv_extra.py: blender -b --factory-startup -P scripts/uv_extra.py   one 1K atlas for the new parts (collars, crown, chest, eyes), shared tool uv_atlas.py -> work/claude/geo_Extra.npz. Run once, then freeze."""
import bpy,sys,json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1];O=P/'work/claude';sys.path[:0]=[str(P/'scripts'),str(P.parent/'claude_shared')];import sets,uv_atlas
which='Extra'
q=np.load(O/'extra.npz');V0,F,M=q['v'],q['f'],q['m'].astype(str);V=V0.copy();mine=np.ones(len(F),bool)
# the parts lie in one another, and rings waste the atlas: cut into arcs and set apart for the tool
c_=V0[F].mean(1);az=np.degrees(np.arctan2(c_[:,0],-(c_[:,1]+.02)));cuts_=dict(CollarA=(-60,0,60),CollarB=(-105,0,105,179.9),CollarC=(-105,0,105,179.9),StandB=(-70,70),Crown=(0,179.9));arc=np.array([sum(a>x for x in cuts_.get(l,())) %max(1,len(cuts_.get(l,())) if 179.9 in cuts_.get(l,()) else 99) for a,l in zip(az,M)])
pieces=sorted(set(zip(M,arc)));V=[];Fc=np.zeros_like(F);SRC=[]
for i,(l,a) in enumerate(pieces):
    k=(M==l)&(arc==a);u,inv=np.unique(F[k],return_inverse=True);Fc[k]=inv.reshape(-1,3)+sum(map(len,V));V.append(V0[u]+[1.5*i,0,0]);SRC.append(u)
V=np.vstack(V);SRC=np.concatenate(SRC);F0,F=F,Fc
D=dict(size=1024,factor=dict(FACE=1.0,CHEST=1.15,SMALL=1.3,EYES=.8),groups=dict(FACE=('CollarA','CollarB','CollarC','StandB'),CHEST=('Chest','ChestC'),SMALL=('Crown','Stud'),EYES=('Eyes',)));NB=int(q['j'].max())+1;W=np.zeros((len(V),NB));[np.add.at(W,(np.arange(len(V)),q['j'][SRC,k].astype(int)),q['w'][SRC,k]) for k in range(4)]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def make(name,k,groups={}):
    f=F[k];u,i=np.unique(f,return_inverse=True);i=i.reshape(-1,3);me=bpy.data.meshes.new(name);me.from_pydata(V[u].tolist(),[],i.tolist());me.polygons.foreach_set('use_smooth',[True]*len(f));o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);me.attributes.new('fid','INT','FACE').data.foreach_set('value',np.flatnonzero(k).astype('i4'))
    for j in np.flatnonzero(W[u].max(0)>.004):
        g=o.vertex_groups.new(name=f'b{j}')
        for x in np.flatnonzero(W[u][:,j]>.004):g.add([int(x)],float(W[u][x,j]),'REPLACE')
    for n,l in groups.items():g=o.vertex_groups.new(name=n);g.add([int(x) for x in np.unique(i[np.isin(M[k],l)])],1.,'REPLACE')
    return o
o=make(which,mine,D['groups']);rest=None;bpy.context.view_layer.objects.active=o;o.select_set(True);fac=dict(D['factor']);kw=dict(head_groups=('FACE',),head_factor=fac.pop('FACE'))
rep=uv_atlas.unwrap(o,size=D['size'],margin_px=4,cut_closed=True,vis_objects=[],group_factors=fac,**kw,sparrow_runs=4,sparrow_seconds=20,sparrow_fill=.70)
(O/f'uv_{which}.json').write_text(json.dumps(rep,default=str));print('UV',which,{k:v for k,v in rep.items() if k in ('charts_used','packer_used','fallbacks','coverage','islands','fill','use')})
me=o.data;assert all(len(p.vertices)==3 for p in me.polygons);uv=np.empty(len(me.loops)*2);me.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,2);lp=np.array([list(p.loop_indices) for p in me.polygons]);fid=np.array([x.value for x in me.attributes['fid'].data]);v=np.array([x.co[:] for x in me.vertices]);f=np.array([p.vertices[:] for p in me.polygons])
src=F[fid];d=np.linalg.norm(V[src][:,:,None]-v[f][:,None],axis=3);c=d.argmin(1);assert np.take_along_axis(d,c[:,None],1).max()<3e-5;src=SRC[np.take_along_axis(src,c,1)]
np.savez(O/f'geo_{which}.npz',v=V0,f=src,uv=uv[lp],n=q['n'][src],m=M[fid],map=q['map'][fid],cut=q['uv'][src],src=src,fid=fid);print('GEO',which,len(src),'triangles')
