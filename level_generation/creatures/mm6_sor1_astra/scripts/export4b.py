"""Rebuild from the approved project's frozen layout, retaining all splits, masks and animation bytes."""
import sys
from pathlib import Path
import numpy as np
from paint4b import adjust,necklace_specular
from far_maps import balance,tex,P,json
sys.path.insert(0,str(P.parent/'claude_shared/floor'))
from glb_pose import Glb
from splice_lods import compact

work=P/'work'
source=work/'pre4b'
out=P/'review/s4b'
old=np.load(source/'s2/rig.npz')
new=np.load(work/'s2/rig.npz')
for field in old.files:
    if field!='v':assert np.array_equal(old[field],new[field]),field
tips=np.array(json.loads((work/'sections.json').read_text())['collar'])[[0,7]][:,[0,-1]].flatten()
assert np.array_equal(np.flatnonzero(np.any(old['v']!=new['v'],1)),tips)
def xyz(points):return (points[:,[0,2,1]]*[.001,.001,-.001]).astype('f')
before,after=[xyz(data['v'][tips]) for data in (old,new)]

def positions(pos,reference=None):
    ref=pos if reference is None else reference
    result=pos.copy()
    for a,b in zip(before,after):
        match=np.linalg.norm(ref-a,axis=-1)<1e-6
        if reference is not None:assert match.any()
        result[match]+=b-a
    return result

def collar(g):
    # The unwrapped colour meshes split vertices. The merged casters retain pre-unwrap
    # order, so apply the same displacement to them while keeping their inward offsets.
    reduced=Glb(source/'reduced.glb')
    for level,mesh in enumerate(g.json['meshes']):
        pr=mesh['primitives'][0]
        k=pr['attributes']['POSITION']
        prev=g.accessor(k)
        if level<4:
            ref=prev
        else:
            ref=np.vstack([reduced.accessor(p['attributes']['POSITION'])
                for p in reduced.json['meshes'][level-4]['primitives']])
            assert ref.shape==prev.shape and np.linalg.norm(ref-prev,axis=1).max()<.0071
        val=positions(prev,ref)
        assert np.allclose(prev.min(0),val.min(0)) and np.allclose(prev.max(0),val.max(0))
        dst=g.json['accessors'][k]
        view=g.json['bufferViews'][dst['bufferView']]
        assert view['byteLength']==val.nbytes and not dst.get('byteOffset')
        start=view.get('byteOffset',0)
        g.bin[start:start+val.nbytes]=val.tobytes()

def build(file,staff):
    g=Glb(source/'export'/file)
    if not staff:collar(g)
    ramps=json.loads((tex/'sor1_ramps.json').read_text())['materials']
    doc=g.json
    paths={}
    for lv,mesh in enumerate(doc['meshes'][:4]):
        for i,p in enumerate(mesh['primitives']):
            part='staff' if staff else ['body','head'][i]
            dest=tex/f'sor1_{part}_basecolor.png' if not lv or staff else work/f's4b/lod{lv}_p{i}_basecolor.png'
            for mapping in p['extensions']['KHR_materials_variants']['mappings']:
                mat=doc['materials'][mapping['material']]
                tier='sor1_'+'abc'[mapping['variants'][0]]
                cfg=next(row for row in ramps if row['name']==part)['ramps'][tier]
                if tier!='sor1_c' or staff:assert cfg==mat['extras']['openyamm_region_ramps']
                mat['extras']['openyamm_region_ramps']=cfg
                paths[mat['pbrMetallicRoughness']['baseColorTexture']['index']]=dest
                if part=='body':
                    spec=mat['pbrMetallicRoughness']['metallicRoughnessTexture']['index']
                    paths[spec]=tex/'sor1_body_orm.png' if not lv else work/f's4b/lod{lv}_p0_mr.png'
                if staff:paths[mat['normalTexture']['index']]=tex/'sor1_staff_normal.png'
    for k,path in paths.items():
        image=doc['images'][doc['textures'][k]['source']]
        blob=path.read_bytes()
        g.bin.extend(bytes(-len(g.bin)%4))
        image['bufferView']=len(doc['bufferViews'])
        doc['bufferViews'].append(dict(buffer=0,byteOffset=len(g.bin),byteLength=len(blob)))
        g.bin.extend(blob)
    g.bin=compact(doc,g.bin)
    doc['buffers'][0]['byteLength']=len(g.bin)
    g.write(P/'export'/file)
    print(file,len(g.bin),flush=True)

if __name__=='__main__':
    balance(work,out/'means.json',sys.modules[__name__])
    build('mm6_sor1_astra.glb',False)
    build('mm6_sor1_staff_astra.glb',True)
