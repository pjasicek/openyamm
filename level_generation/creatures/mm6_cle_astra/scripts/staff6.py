"""Lighter staff LOD2/LOD3 from the finished staff; everything else unchanged. staff6.py <out.glb> <ratio2> <ratio3>"""
import sys
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P.parent/'lod_repair_claude/scripts'),str(P.parent/'claude_shared')]
import build_lods as lod
from region_variants import _compact
import copy
doc,buf=lod.read_glb(P/'work/s6/staff_now.glb')
buf=bytearray(buf)
names=[m['name'] for m in doc['meshes']]
assert names==['Staff','Staff_LOD1','Staff_LOD2','Staff_LOD3'],names
prim,=doc['meshes'][0]['primitives']
for i,ratio in zip((2,3),map(float,sys.argv[2:4])):
    p=lod.subset_primitive(doc,buf,prim,*lod.decimate_primitive(doc,buf,prim,ratio))
    p['extensions']=copy.deepcopy(prim['extensions'])
    doc['meshes'][i]['primitives']=[p]
    v=lod.floats(doc,buf,p['attributes']['POSITION'])
    print('Staff LOD',i,len(lod.source_faces(doc,buf,p)),'triangles',v.min(0),v.max(0))
    assert abs(v[:,1].min()+1.082)<.006 and abs(v[:,1].max()-.520)<.006
doc,buf=_compact(doc,buf)
lod.write_glb(Path(sys.argv[1]),doc,buf)
