"""UVs of the sets Body and Head (sets.py) with the shared tool (claude_shared/uv_atlas.py). PREPARED, NOT RUN: it needs the word "go", and that only after lead F has accepted stop A4.
blender -b --factory-startup -P claude/uv.py -- <Body|Head> go [quick]   reads work/claude/mesh0.npz, writes work/claude/uv_<set>.json and geo_<set>.npz
geo: v, f, uv, n per corner, m = label, map and cut = alpha map and the place in it (the cut of the grey model stays), src = vertex of mesh0 per corner. Packing differs from run to run: run once, then freeze."""
import bpy,sys,json
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parents[1];O=P/'work/claude';sys.path[:0]=[str(P/'claude'),str(P.parent/'claude_shared')];import sets,uv_atlas
a=sys.argv[sys.argv.index('--')+1:];which=a[0];assert 'go' in a,'prepared only: stop A4 is not accepted yet';assert not (O/f'geo_{which}.npz').exists(),'frozen'
q=np.load(O/'mesh0.npz');V,F,M=q['v'],q['f'],q['m'].astype(str);D=sets.UV[which];head=np.isin(M,sets.HEAD);mine=head if which=='Head' else ~head;NB=int(q['j'].max())+1;W=np.zeros((len(V),NB));np.put_along_axis(W,q['j'].astype(int),q['w'],1)
bpy.ops.wm.read_factory_settings(use_empty=True);sc=bpy.context.scene
def make(name,k,groups={}):
    f=F[k];u,i=np.unique(f,return_inverse=True);i=i.reshape(-1,3);me=bpy.data.meshes.new(name);me.from_pydata(V[u].tolist(),[],i.tolist());me.polygons.foreach_set('use_smooth',[True]*len(f));o=bpy.data.objects.new(name,me);sc.collection.objects.link(o);me.attributes.new('fid','INT','FACE').data.foreach_set('value',np.flatnonzero(k).astype('i4'))
    for j in np.flatnonzero(W[u].max(0)>.004):
        g=o.vertex_groups.new(name=f'b{j}')
        for x in np.flatnonzero(W[u][:,j]>.004):g.add([int(x)],float(W[u][x,j]),'REPLACE')
    for n,l in groups.items():g=o.vertex_groups.new(name=n);g.add([int(x) for x in np.unique(i[np.isin(M[k],l)])],1.,'REPLACE')
    return o
o=make(which,mine,D['groups']);rest=make('Rest',~mine);bpy.context.view_layer.objects.active=o;o.select_set(True);fac=dict(D['factor']);kw=dict(head_groups=('FACE',),head_factor=fac.pop('FACE')) if which=='Head' else dict(head_groups=())
rep=uv_atlas.unwrap(o,size=D['size'],margin_px=4 if which=='Body' else 3,cut_closed=True,vis_objects=[rest],group_factors=fac,**kw,**(dict(sparrow_runs=1,sparrow_seconds=20) if 'quick' in a else {}))
(O/f'uv_{which}.json').write_text(json.dumps(rep,default=str));print('UV',which,{k:v for k,v in rep.items() if k in ('charts_used','packer_used','fallbacks','coverage','islands','fill','use')})
me=o.data;assert all(len(p.vertices)==3 for p in me.polygons);uv=np.empty(len(me.loops)*2);me.uv_layers.active.data.foreach_get('uv',uv);uv=uv.reshape(-1,2);lp=np.array([list(p.loop_indices) for p in me.polygons]);fid=np.array([x.value for x in me.attributes['fid'].data]);v=np.array([x.co[:] for x in me.vertices]);f=np.array([p.vertices[:] for p in me.polygons])
src=F[fid];d=np.linalg.norm(V[src][:,:,None]-v[f][:,None],axis=3);c=d.argmin(1);assert np.take_along_axis(d,c[:,None],1).max()<3e-5;src=np.take_along_axis(src,c,1)
np.savez(O/f'geo_{which}.npz',v=V,f=src,uv=uv[lp],n=q['n'][src],m=M[fid],map=q['map'][fid],cut=q['uv'][src],src=src,fid=fid);print('GEO',which,len(src),'triangles')
