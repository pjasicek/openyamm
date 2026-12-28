"""uv_far.py: blender -b --factory-startup -P claude/uv_far.py -- <1|2|3>   one atlas for a whole far level (shared tool uv_atlas.py) -> work/claude/geo_far<l>.npz. Run once, then freeze."""
import bpy,sys,json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1];O=P/'work/claude';sys.path[:0]=[str(P/'scripts'),str(P.parent/'claude_shared')];import uv_atlas
a=sys.argv[sys.argv.index('--')+1:];l=int(a[0]);which=f'far{l}'
q=np.load(O/f'wmesh{l}.npz');V,F,M=q['v'],q['f'],q['m'].astype(str);mine=np.ones(len(F),bool);FACE=('Skull','Ear','Socket','Nose','Mouth','Eyes');D=dict(size={1:1024,2:512,3:256}[l],factor=dict(FACE=2.0,LINE=.45,TRIM=1.25),groups=dict(FACE=FACE,LINE=('Lining','Under','LInside','RInside'),TRIM=('LDigit','RDigit','LPalm','RPalm','LNail','RNail','Chest','ChestC','CollarB','StandB','CollarC','CollarA')));NB=int(q['j'].max())+1;W=np.zeros((len(V),NB));[np.add.at(W,(np.arange(len(V)),q['j'][:,k].astype(int)),q['w'][:,k]) for k in range(4)]
# the new parts lie in the body and in one another: apart for the tool
V0=V.astype(float);V=[];Fn=np.zeros_like(F);SRC=[];b=0
for i,ls in enumerate([[x for x in np.unique(M) if x not in ('Chest','ChestC','CollarA','CollarB','StandB','CollarC','Crown','Eyes')],['Chest'],['ChestC'],['CollarA'],['CollarB'],['StandB'],['CollarC'],['Crown'],['Eyes']]):
    k=np.isin(M,ls);u,inv=np.unique(F[k],return_inverse=True);Fn[k]=inv.reshape(-1,3)+b;b+=len(u);V.append(V0[u]+[2.*i,0,0]);SRC.append(u)
V=np.vstack(V);SRC=np.concatenate(SRC);F=Fn;W=W[SRC]
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def make(name,k,groups={}):
    f=F[k];u,i=np.unique(f,return_inverse=True);i=i.reshape(-1,3);me=bpy.data.meshes.new(name);me.from_pydata(V[u].tolist(),[],i.tolist());me.polygons.foreach_set('use_smooth',[True]*len(f));o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);me.attributes.new('fid','INT','FACE').data.foreach_set('value',np.flatnonzero(k).astype('i4'))
    for j in np.flatnonzero(W[u].max(0)>.004):
        g=o.vertex_groups.new(name=f'b{j}')
        for x in np.flatnonzero(W[u][:,j]>.004):g.add([int(x)],float(W[u][x,j]),'REPLACE')
    for n,l in groups.items():g=o.vertex_groups.new(name=n);g.add([int(x) for x in np.unique(i[np.isin(M[k],l)])],1.,'REPLACE')
    return o
o=make(which,mine,D['groups']);rest=None;bpy.context.view_layer.objects.active=o;o.select_set(True);fac=dict(D['factor']);kw=dict(head_groups=('FACE',),head_factor=fac.pop('FACE'))
rep=uv_atlas.unwrap(o,size=D['size'],margin_px={1:4,2:3,3:2}[l],cut_closed=True,vis_objects=[],group_factors=fac,**kw,sparrow_runs=3,sparrow_seconds=20)
(O/f'uv_{which}.json').write_text(json.dumps(rep,default=str));print('UV',which,{k:v for k,v in rep.items() if k in ('charts_used','packer_used','fallbacks','coverage','islands','fill','use')})
me=o.data;assert all(len(p.vertices)==3 for p in me.polygons);uv=np.empty(len(me.loops)*2);me.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,2);lp=np.array([list(p.loop_indices) for p in me.polygons]);fid=np.array([x.value for x in me.attributes['fid'].data]);v=np.array([x.co[:] for x in me.vertices]);f=np.array([p.vertices[:] for p in me.polygons])
src=F[fid];d=np.linalg.norm(V[src][:,:,None]-v[f][:,None],axis=3);c=d.argmin(1);assert np.take_along_axis(d,c[:,None],1).max()<3e-5;src=SRC[np.take_along_axis(src,c,1)]
np.savez(O/f'geo_{which}.npz',v=V0,f=src,uv=uv[lp],n=q['n'][src],m=M[fid],map=q['map'][fid],wear=q['wear'][fid],cut=np.take_along_axis(q['cut'][fid],c[:,:,None],1),src=src,fid=fid);print('GEO',which,len(src),'triangles')
