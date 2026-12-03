"""Measure UV coverage and fragmented surface for each drawn colour mesh, including shared-atlas LOD1."""
from pathlib import Path
import sys,json
import numpy as np
P=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(P.parent/'claude_shared'),str(P.parent/'mm7_m398_rework_codex/scripts')]
import review_mesh as mesh
from texture_quality import raster_union,islands
out={}
for version,folder in [('original','work/before_rework'),('v1','work/review1_before/export'),('candidate','export')]:
    g=mesh.Glb(P/folder/'mm7_m302.glb');rows=[]
    for level,me in enumerate(g.json['meshes'][:4]):
        a,f=mesh.geom(g,me);xyz=a['POSITION'][f];uv=a['TEXCOORD_0'][f]
        areas=np.linalg.norm(np.cross(xyz[:,1]-xyz[:,0],xyz[:,2]-xyz[:,0]),axis=1)
        _,idx,num=np.unique(islands(uv,xyz),return_inverse=True,return_counts=True)
        rows.append(dict(level=level,triangles=len(f),coverage_pct=round(100*raster_union(uv).mean(),1),
            fragment_surface_pct=round(100*areas[num[idx]<8].sum().item()/areas.sum().item(),2)))
    out[version]=rows
(P/'review/texture_lods.json').write_text(json.dumps(out,indent=2))
