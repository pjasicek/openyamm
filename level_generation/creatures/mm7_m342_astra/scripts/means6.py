"""Refresh area-weighted means on the new triangles. The unchanged far bakes retain their Stage 5 readings."""
from reduce6 import export, Glb, P, out, image
import json,numpy as np
import balance4 as bal
from crops5 import decode, check_dyes

g = Glb(export)
check_dyes(decode(P/'work/s5/installed.glb'),decode(export),out)
assert (out/'dyes.json').read_bytes()==(P/'review/s5/dyes.json').read_bytes()
before = json.loads((P/'review/s5/means.json').read_text())
result = {}
for i,p in enumerate(g.json['meshes'][0]['primitives']):
    mat=g.json['materials'][p['material']]
    bal.ramps=bal.cfg['materials'][i]['ramps']
    def pixels(ref):return np.array(image(g.json,g.bin,ref['index']))
    base=pixels(mat['pbrMetallicRoughness']['baseColorTexture'])
    mask=pixels(mat['extras']['openyamm_region_mask'])
    assert base.shape[:2]==mask.shape[:2]
    tri=g.accessor(p['indices']).astype(int).reshape(-1,3)
    uv=g.accessor(p['attributes']['TEXCOORD_0'])[tri].astype(float)
    xyz=g.accessor(p['attributes']['POSITION'])[tri].astype(float)
    t,x,y,b=bal.rasterize(uv,len(base))
    v=np.einsum('ij,ijk->ik',b,xyz[t])[:,[0,2,1]]*[1000,-1000,1000]
    rgb,dye=base[y,x,:3],mask[y,x]
    labels=bal.group(rgb,dye,v,i)
    weight=bal.density(xyz,uv)[t]
    for k in np.unique(labels):
        sel=labels==k
        name=bal.names[k]
        ref=bal.measures(rgb[sel],weight[sel],dye[sel])
        row=result[name]={'0':ref.round(4).tolist()}
        for level in ('1','2','3'):
            row[level]=before[name][level]
            row['worst_'+level]=float(abs(np.array(row[level])/ref-1).max()*100)
        print(name,[round(row['worst_'+k],3) for k in ('1','2','3')],flush=True)
(out/'means.json').write_text(json.dumps(result,indent=2))
assert max(v[k] for v in result.values() for k in v if k.startswith('worst_'))<3
