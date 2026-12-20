"""Only the albedo and normal image buffer views may change in this revision."""
from pathlib import Path
import sys,hashlib,shutil,json
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
from region_variants import read_glb,write_glb
from texture_quality import measure
stage=P/'work/s5'
out=P/'review/s5'
source=stage/'installed.glb'
export=P/'export/mm7_m342.glb'
assert hashlib.sha256(source.read_bytes()).hexdigest()=='3096f67e7939e5bd47594d360fa13987c81926636663326718e1de5d2940cc17'

def content(b,view):
    start=view.get('byteOffset',0)
    return b[start:start+view['byteLength']]

def pack(before,after,levels):
    doc,buf=read_glb(before)
    entries={}
    for i,mesh in enumerate(doc['meshes'][:levels]):
        for j,prim in enumerate(mesh['primitives']):
            mat=doc['materials'][prim['material']]
            for kind,key in [('basecolor',mat['pbrMetallicRoughness']['baseColorTexture']),('normal',mat['normalTexture'])]:
                view=doc['images'][doc['textures'][key['index']]['source']]['bufferView']
                file=stage/'graded'/f'{["body","head"][j]}_{kind}.png' if i==0 else stage/f'balanced/lod{i}_p{j}_{kind}.png'
                entries[view]=file.read_bytes()
    assert len(entries)==4*levels
    packed=bytearray()
    for i,v in enumerate(doc['bufferViews']):
        data=entries.get(i,content(buf,v))
        packed.extend(bytes(-len(packed)%4))
        v.update(byteOffset=len(packed),byteLength=len(data))
        packed.extend(data)
    write_glb(after,doc,packed)
    saved,b=read_glb(after)
    orig,a=read_glb(before)
    for k in orig.keys()-{'buffers','bufferViews'}:assert saved[k]==orig[k],k
    for i,(v,w) in enumerate(zip(saved['bufferViews'],orig['bufferViews'],strict=True)):
        if i not in entries:assert content(b,v)==content(a,w)
        else:assert content(b,v)==entries[i] and content(b,v)!=content(a,w)
    print(after.name,len(entries),'updated images. All other views identical.')

if __name__=='__main__':
    if sys.argv[1:] == ['publish']:
        pack(source,export,4)
        checks=measure(export)
        assert all(m['atlas_pct']>=65 and m['stretch_p90']<=1.5 and m['fragment_surface_pct']<=3 for m in checks['materials'][:2])
        checks.update(sha256=hashlib.sha256(export.read_bytes()).hexdigest(),changed_images=16)
        (out/'quality.json').write_text(json.dumps(checks,indent=2))
    else:
        pack(source,stage/'preview.glb',1)
        pack(P/'work/s4/reduced.glb',stage/'reduced.glb',1)
        for level in (1,2,3):
            shutil.copyfile(P/f'work/s4/bake/lod{level}.npz',stage/f'bake/lod{level}.npz')
