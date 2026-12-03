"""Refit the right sleeve panel against the forearm sweep and carry native texture charts over the far meshes."""
from common import *
from far_geometry import read,write
from hands import components
from merge_head_material import compact
from sleeve import patch
from review1_charts import apply
import hashlib

def finish(dest):
    g=Glb(OUT)
    receipt=json.loads((MET/'review1-lods.json').read_text())
    assert hashlib.sha256(OUT.read_bytes()).hexdigest()==receipt['output']
    apply(g,Glb(P/'work/before_review1/mm7_m242.glb'))
    for mi in [1,2,3,5,6,7]:
        mesh=g.json['meshes'][mi];lod=mi%4
        pr,a,f=read(g,mesh);v=a['POSITION'];labels=components(v,f)
        # Common rest-space vertex of the detached right sleeve panel identified by the 48 Hz BVH sweep.
        d=np.linalg.norm(v-np.array([-.497,1.134,.068]),axis=1)
        assert d.min()<.001
        panel=labels==labels[d.argmin()]
        flap=panel[f[:,0]]
        assert flap.sum()=={1:17,2:9,3:2}[lod]
        stats=receipt['meshes'][mesh['name']]
        if lod==3:
            # At 72 px this fold is two open triangles adjacent to the surviving outer sleeve.
            used,ix=np.unique(f[~flap].ravel(),return_inverse=True)
            for k,x in a.items():pr['attributes'][k]=write(g,pr['attributes'][k],x[used])
            pr['indices']=write(g,pr['indices'],ix.reshape(-1,1))
            stats['body']-=int(flap.sum())
        else:
            amount=patch(v,panel)
            v[:,0]+=amount*.025
            v[:,2]-=amount*.075
            pr['attributes']['POSITION']=write(g,pr['attributes']['POSITION'],v)
        stats['sleeve_panel_faces']=int(flap.sum())
    g.json,g.bin=compact(g.json,g.bin);g.json['buffers'][0]['byteLength']=len(g.bin)
    g.write(dest)
    receipt['output']=hashlib.sha256(dest.read_bytes()).hexdigest()
    receipt['far_paint']='Continuous coordinates on the original distant atlas charts, separate cowl and skull islands.'
    if dest==OUT:save('review1-lods.json',receipt)
    else:dest.with_suffix('.json').write_text(json.dumps(receipt,indent=2)+'\n')

if __name__=='__main__':finish(Path(sys.argv[1]) if len(sys.argv)>1 else OUT)
