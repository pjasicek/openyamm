"""Rebuild one near atlas per material; identical reverse faces share the recto UVs."""
from pathlib import Path
import sys,json,bpy,numpy as np
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P/'scripts'),str(P.parent/'claude_shared')]
from glb import Glb
import uv_atlas
g=Glb(P/'work/reduced.glb')
levels=[int(x) for x in sys.argv[sys.argv.index('--')+1:] if x.isdigit()] if '--' in sys.argv else [0]
for lod in levels:
 for k,pr in enumerate(g.doc['meshes'][lod]['primitives']):
    if sys.argv[-1]=='refine' and (lod,k) not in [(0,0),(0,2),(2,0),(3,0)]:continue
    if sys.argv[-1]=='finish' and (lod,k) not in [(0,0),(0,2),(2,0),(2,2),(3,0),(3,1),(3,2)]:continue
    if sys.argv[-1].startswith('wing') and (lod,k)!=(2,2):continue
    extra=1 if sys.argv[-1]=='wing1' else 2 if sys.argv[-1]=='wing2' else 0
    compact=sys.argv[-1].startswith('body3')
    if compact and (lod,k)!=(3,0):continue
    bpy.ops.wm.read_factory_settings(use_empty=True)
    attrs=pr['attributes'];pos=g.accessor(attrs['POSITION']);tri=g.accessor(pr['indices']).reshape(-1,3)
    v,vi,idx=np.unique(pos,axis=0,return_index=True,return_inverse=True)
    faces=idx[tri];_,first,fi=np.unique(np.sort(faces,axis=1),axis=0,return_index=True,return_inverse=True)
    unique=faces[first]
    me=bpy.data.meshes.new('near');me.from_pydata(v.tolist(),[],unique.tolist());me.update()
    ob=bpy.data.objects.new('Harpy',me);bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active=ob;ob.select_set(True)
    joints=g.accessor(attrs['JOINTS_0'])[vi];weights=g.accessor(attrs['WEIGHTS_0'])[vi]
    for j in np.unique(joints):
        vg=ob.vertex_groups.new(name=g.doc['nodes'][g.doc['skins'][0]['joints'][j]]['name'])
        rows,cols=np.where((joints==j)&(weights>0))
        for row,col in zip(rows,cols):vg.add([int(row)],float(weights[row,col]),'REPLACE')
    size=1024 if lod<2 else (256 if lod==2 else 128) if k==1 else (512 if lod==2 else 256)
    report=uv_atlas.unwrap(ob,size=size,margin_px=(1.5 if lod<2 else .85),weld=0,cut_closed=True,merge_below=18,
        seam_rounds=(3 if compact else 14+extra*6 if lod>=2 else 4),seam_stretch=(1.35 if compact else 2.0+extra*.3 if lod>=2 else 1.25),max_stretch=(1.35 if compact else 1.9+extra*.2 if lod>=2 else 1.25),partuv_threshold=(1.25 if compact else 1.6+extra*.08 if lod>=2 else 1.25),sparrow_seconds=20 if compact else 12 if lod==0 else 6,sparrow_runs=2)
    uv=np.array([v.uv[:] for v in me.uv_layers.active.data]).reshape(-1,3,2)
    uv[...,1]=1-uv[...,1]
    sel=(faces[:,:,None]==unique[fi][:,None,:]).argmax(2)
    np.save(P/(f'work/chart{k}.npy' if lod==0 else f'work/chart{lod}_{k}.npy'),uv[fi[:,None],sel])
    (P/(f'review/chart{k}.json' if lod==0 else f'review/chart{lod}_{k}.json')).write_text(json.dumps(report,indent=2,default=str))
