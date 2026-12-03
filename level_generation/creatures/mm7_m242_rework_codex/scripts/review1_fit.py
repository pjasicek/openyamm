"""Fit simplified free cloth where the new triangle edges bridge between separate tatters."""
from common import *
from far_geometry import read,write
from hands import components
from hem import separate
from merge_head_material import compact
import hashlib

def fit():
    g=Glb(OUT);rows={}
    rollback=Glb(P/'work/before_review1/mm7_m242.glb')
    receipt=json.loads((MET/'review1-lods.json').read_text())
    from review1_cowl import restore
    for mi in (2,3,6,7):
        row=receipt['meshes'][g.json['meshes'][mi]['name']]
        row['body']+=restore(g,rollback,mi)
        assert row['body']+row['protected_arm']<=row['cap']
    receipt['cowl_paint']='Cowl, lining and skull projected separately. LOD3 uses the pilot skull triangles and UVs.'
    for mi in (1,2,3,5,6,7):
        mesh=g.json['meshes'][mi];pr,a,f=read(g,mesh);v=a['POSITION']
        dz,residual=separate(v,f,components(v,f))
        assert residual<.00012,(mesh['name'],residual)
        v[:,2]+=dz
        pr['attributes']['POSITION']=write(g,pr['attributes']['POSITION'],v)
        rows[mesh['name']]=dict(maximum_depth_adjustment_mm=round(float(abs(dz).max())*1000,3),
            moved_vertices=int(np.count_nonzero(abs(dz)>1e-6)),residual_m=residual)
    g.json,g.bin=compact(g.json,g.bin);g.json['buffers'][0]['byteLength']=len(g.bin)
    g.write(OUT)
    receipt['output']=hashlib.sha256(OUT.read_bytes()).hexdigest()
    receipt['free_hem_fit']=rows;save('review1-lods.json',receipt)
if __name__=='__main__':fit()
