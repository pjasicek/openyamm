"""Inspect sampled charts, authored maps and the first four padding texels for every role and tier."""
import hashlib
import json
import sys
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
from scipy.ndimage import distance_transform_edt
p=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(p/'scripts'))
from glb import Glb
def materials(pr):
    rows=[pr['material']]*3
    for m in pr.get('extensions',{}).get('KHR_materials_variants',{}).get('mappings',[]):
        for v in m['variants']:rows[v]=m['material']
    return rows
def maps(m):
    pbr=m['pbrMetallicRoughness']
    return {k:x['index'] for k,x in [('base',pbr['baseColorTexture']),('mr',pbr['metallicRoughnessTexture']),('normal',m['normalTexture']),('mask',m['extras'].get('openyamm_region_mask'))] if x}
def mask_values(im):return np.unique(np.ascontiguousarray(im).view(np.uint32))
g=Glb(p/'export/mm6_hrp.glb')
rows=[]
for level in range(4):
 for part,(near,prim) in enumerate(zip(g.doc['meshes'][0]['primitives'],g.doc['meshes'][level]['primitives'])):
    tri=g.accessor(prim['indices']).reshape(-1,3)
    uv=g.accessor(prim['attributes']['TEXCOORD_0'])[tri]
    for tier,(base,mat) in enumerate(zip(materials(near),materials(prim))):
        m=g.doc['materials'][mat];n=g.doc['materials'][base]
        images={key:g.image(g.doc['textures'][tex]['source']) for key,tex in maps(m).items()}
        size=images['base'].width
        atlas=Image.new('1',(size,size));draw=ImageDraw.Draw(atlas)
        for corners in uv*size:draw.polygon([tuple(pt) for pt in corners],fill=1)
        used=np.asarray(atlas);dist,index=distance_transform_edt(~used,return_indices=True)
        gutter=(dist>0)&(dist<=4)
        drifts={}
        for key,image in images.items():
            a=np.asarray(image.convert('RGBA' if key=='mask' else 'RGB'),dtype=int)
            assert a.shape[:2]==used.shape
            drifts[key]=round(float(np.abs(a-a[tuple(index)])[gutter].mean()),2)
        normal=np.asarray(images['normal'].convert('RGB'))/127.5-1
        entry=dict(level=level,part=part,skin=tier+556,material=m['name'],size=size,alpha=m.get('alphaMode','OPAQUE'),
                   culling=not m.get('doubleSided',False),gutter_rgb_mae=drifts,
                   normal_length_p01_p99=np.percentile(np.linalg.norm(normal[used],axis=1),[1,99]).tolist(),
                   hemisphere_negative_pct=float((normal[used,2]<-.01).mean()*100),
                   ramps_equal=m.get('extras',{}).get('openyamm_region_ramps')==n.get('extras',{}).get('openyamm_region_ramps'))
        if 'mask' in images:
            source=g.image(g.doc['textures'][maps(n)['mask']]['source'])
            entry['invalid_mask_values']=len(np.setdiff1d(mask_values(np.asarray(images['mask'].convert('RGBA'))),mask_values(np.asarray(source.convert('RGBA')))))
            entry['ramps']=len(m['extras']['openyamm_region_ramps'])
            current_mask=np.asarray(images['mask'].convert('RGBA'));near_mask=np.asarray(source.convert('RGBA'))
            inactive=slice(entry['ramps'],4)
            entry['unused_channels_match']=(current_mask[:,:,inactive].min(axis=(0,1)).tolist()==near_mask[:,:,inactive].min(axis=(0,1)).tolist() and current_mask[:,:,inactive].max(axis=(0,1)).tolist()==near_mask[:,:,inactive].max(axis=(0,1)).tolist())
        rows.append(entry)
out=p/'review/review1/materials.json';out.write_text(json.dumps(rows,indent=2))
# The playbook's palette-membership gate applies to the two rebuilt far maps. Signed LOD1
# interpolates the strength of the single active red channel when downsampling its own UV set.
assert all(r['ramps_equal'] and r['alpha']=='OPAQUE' and r.get('unused_channels_match',True) for r in rows)
assert all(not r.get('invalid_mask_values') for r in rows if r['level']>=2)
