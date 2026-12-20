"""Only replace the three surface PNGs per part and level, plus the two highlight fields."""
from pathlib import Path
import sys,json,hashlib,shutil
from io import BytesIO
from PIL import Image
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
from region_variants import read_glb,write_glb
source=P/'export/mm7_m362_astra.glb'
export=P/'export/mm7_m362_s5.glb'
stage=P/'work/s5'
paint=P/'textures/s5'
out=P/'review/s5'
def digest(path):return hashlib.sha256(path.read_bytes()).hexdigest()
original='03ba3699fbb2d67d34a0cc522c14ac419820ca8d4798ecfedb5a3e2c022953e3'

def content(buf,view):
    start=view.get('byteOffset',0)
    return bytes(buf[start:start+view['byteLength']])

def bitmap(level,j,kind):
    if not level:
        name=['body','head'][j]
        if kind=='mask':return P/f'textures/graded/{name}_mask.png'
        return paint/f'{name}_{"orm" if kind=="mr" else kind}.png'
    root=P/'work/s4' if kind=='mask' else stage
    return root/f'balanced/lod{level}_p{j}_{kind}.png'

def repack(src,dest,levels):
    doc,buf=read_glb(src)
    entries={}
    masks=set()
    materials=set()
    for i,mesh in enumerate(doc['meshes'][:levels]):
        for j,prim in enumerate(mesh['primitives']):
            ids=[m['material'] for m in prim['extensions']['KHR_materials_variants']['mappings']]
            assert len(ids)==9
            materials.update(ids)
            for index in ids:
                mat=doc['materials'][index]
                pbr=mat['pbrMetallicRoughness']
                assert pbr['metallicFactor']==0
                maps={'basecolor':pbr['baseColorTexture'],'mr':pbr['metallicRoughnessTexture'],
                      'normal':mat['normalTexture'],'mask':mat['extras']['openyamm_region_mask']}
                for kind,ref in maps.items():
                    view=doc['images'][doc['textures'][ref['index']]['source']]['bufferView']
                    path=bitmap(i,j,kind)
                    if kind=='mask':
                        masks.add(view)
                        assert content(buf,doc['bufferViews'][view])==path.read_bytes()
                    else:assert entries.setdefault(view,path)==path
    assert len(entries)==6*levels and len(masks)==2*levels and len(materials)==len(doc['materials'])
    assert not entries.keys()&{a['bufferView'] for a in doc['accessors']}
    for mat in doc['materials']:
        assert mat['extras']['openyamm_specular']==0
        mat['extras'].update(openyamm_specular=1.,openyamm_specular_mask=True)
    packed=bytearray()
    for i,view in enumerate(doc['bufferViews']):
        data=content(buf,view)
        if i in entries:
            png=entries[i].read_bytes()
            old=Image.open(BytesIO(data))
            im=Image.open(BytesIO(png))
            assert (old.mode,old.size)==(im.mode,im.size)
            im.verify()
            assert png!=data
            data=png
        packed.extend(bytes(-len(packed)%4))
        view.update(byteOffset=len(packed),byteLength=len(data))
        packed.extend(data)
    tmp=dest.with_suffix('.tmp')
    write_glb(tmp,doc,packed)
    saved,b=read_glb(tmp)
    before,a=read_glb(src)
    for i,(v,w) in enumerate(zip(saved['bufferViews'],before['bufferViews'],strict=True)):
        if i in entries:
            assert content(b,v)==entries[i].read_bytes()
            v['byteLength']=w['byteLength']
        else:assert content(b,v)==content(a,w)
        v.pop('byteOffset',None)
        w.pop('byteOffset',None)
    for m in saved['materials']:
        e=m['extras']
        assert e.pop('openyamm_specular_mask') is True and e['openyamm_specular']==1.
        e['openyamm_specular']=0.
    saved['buffers'][0]['byteLength']=before['buffers'][0]['byteLength']
    assert saved==before
    image_views={img['bufferView'] for img in before['images']}
    other=[content(b,v) for i,v in enumerate(doc['bufferViews']) if i not in image_views]
    info=dict(source_sha256=digest(src),sha256=digest(tmp),bytes=tmp.stat().st_size,
              non_image_views_equal=len(other),non_image_bytes=sum(map(len,other)),
              non_image_sha256=hashlib.sha256(b''.join(other)).hexdigest(),
              accessors=len(saved['accessors']),unchanged_masks=len(masks),images_updated=len(entries),
              materials=len(materials),identical_except_packing_highlights_and_images=True)
    tmp.replace(dest)
    print(info)
    return info

if __name__=='__main__':
    assert digest(source)==digest(P/'work/before_s5/mm7_m362.glb')==original
    if sys.argv[1:] == ['publish']:
        report=repack(source,export,4)
        from texture_quality import measure
        checks=measure(export)
        assert all(m['atlas_pct']>=65 and m['stretch_p90']<=1.5 and m['fragment_surface_pct']<=3
                   for m in checks['materials'][:2])
        (out/'quality.json').write_text(json.dumps(checks,indent=2))
        (out/'gate.json').write_text(json.dumps(report,indent=2))
    else:
        assert sys.argv[1:]==['near']
        repack(P/'work/s4/reduced.glb',stage/'reduced.glb',1)
        # A first-pass close view uses only the skinned near mesh.
        doc,buf=read_glb(stage/'reduced.glb')
        doc['meshes']=doc['meshes'][:1]
        del doc['meshes'][0]['extras']
        write_glb(stage/'probe.glb',doc,buf)
        (stage/'bake').mkdir(exist_ok=True)
        for i in [1,2,3]:
            shutil.copyfile(P/f'work/s4/bake/lod{i}.npz',stage/f'bake/lod{i}.npz')
