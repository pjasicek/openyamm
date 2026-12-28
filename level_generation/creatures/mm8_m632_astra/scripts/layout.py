"""Generate per-corner trial UVs from the accepted bind geometry. Run in Blender once per set."""
from pathlib import Path
import bpy, sys, json
import numpy as np
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P/'scripts'),str(P/'scripts/checks')]
import uv_atlas
from read import V,F,bow,names,bones,J,W
out=P/'work/uv'
out.mkdir(exist_ok=True)
assert not (out/'FROZEN').exists()
q=sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
head='Face Nose Nostril Eye Iris Pupil Spark Lid Cheek Brow Moustache Temple Mouth Lip Hair Helm Rim Comb Guard Boss Socket Horn Beard Plait Tie Tail'.split()
sets=np.where(F[:,0]>=len(V),'Bow',np.where(np.isin(names[F[:,0]],head),'Head','Body'))
v=np.vstack([V,bow])[:,[0,2,1]]*[1,-1,1]
def make(name):
    ix=np.flatnonzero(sets==name)
    if name=='Bow':
        # The uncut tiller fills the entire diagonal. Place a transverse seam under the gold band.
        p=F[ix]
        piece=names[p[:,0]]
        center=v[p].mean(1)
        cut=((piece=='Stock')&(center[:,1]<-.093))|((piece=='Limb')&(abs(center[:,0])>.14))
        rows,tri=np.unique(p+cut[:,None]*len(v),return_inverse=True)
        rows%=len(v)
    else:rows,tri=np.unique(F[ix],return_inverse=True)
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(v[rows].tolist(),[],tri.reshape(-1,3).tolist())
    obj=bpy.data.objects.new(name,mesh)
    bpy.context.scene.collection.objects.link(obj)
    if name!='Bow':
        for j,key in enumerate(bones):
            k,t=np.where((J[rows]==j)&(W[rows]>0))
            if len(k):
                group=obj.vertex_groups.new(name=key)
                for i,l in zip(k,t):group.add([int(i)],float(W[rows[i],l]),'REPLACE')
    return obj,ix
obj,ix=make(q)
other=[make('Head' if q=='Body' else 'Body')[0]] if q!='Bow' else []
bpy.context.view_layer.objects.active=obj
obj.select_set(True)
report=uv_atlas.unwrap(obj,vis_objects=other,cut_closed=True,weld=0 if q=='Bow' else 1e-5,margin_px=2,size=2048,
    sparrow_fill=.646,sparrow_runs=4,sparrow_seconds=18 if q!='Bow' else 6,
    max_stretch=1.38,seam_stretch=1.38,retry_stretch=2.0)
assert not report['fallbacks'],report
me=obj.data
verify=np.array([me.vertices[k].co[:] for poly in me.polygons for k in poly.vertices])
assert abs(verify-v[F[ix]].reshape(-1,3)).max()<1.1e-5
uv=np.empty(2*len(me.loops))
me.uv_layers.active.data.foreach_get('uv',uv)
uv=uv.reshape(-1,3,2)
uv[:,:,1]=1-uv[:,:,1]
area=np.abs(np.linalg.det(uv[:,1:]-uv[:,:1]))
print(q,len(ix),'coverage',area.sum()/2,'min',area.min(),flush=True)
assert area.min()>0 and np.isfinite(uv).all()
np.savez(out/(q+'.npz'),ix=ix,uv=uv.astype('f4'),f=F[ix],v=v[F[ix]])
(out/(q+'.json')).write_text(json.dumps(report,indent=2,default=str))
for ob in other:bpy.data.objects.remove(ob,do_unlink=True)
bpy.ops.wm.save_as_mainfile(filepath=str(out/(q+'.blend')),compress=True)
