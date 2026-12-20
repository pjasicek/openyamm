"""Replace only the selected paint maps, preserving every other buffer view verbatim."""
import hashlib
import json
import sys
from texels import P
sys.path.insert(0,str(P.parent/'claude_shared'))
from region_variants import read_glb, write_glb

eyes = 's4c' in sys.argv
previous,revision = ('s4b','s4c') if eyes else ('s4','s4b')
source = P/'work'/previous/'reviewed.glb'
stage,dst,out = [P/f/revision for f in ('work','textures','review')]
maps = ('m406_head_basecolor','m406_head_orm') if eyes else ('m406_orm','m406_basecolor','m406_head_basecolor')
target = P/'export'/(P.name+'.glb')
def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def payload(blob,view):
    start = view.get('byteOffset',0)
    return blob[start:start+view['byteLength']]

def export(probe):
    assert digest(source)==json.loads((P/'review'/previous/'receipt.json').read_text())['sha256']
    doc, old = read_glb(source)
    updated = {}
    for image in doc['images']:
        stem,_,level = image['name'].partition('_LOD')
        if stem not in maps or (probe and level):
            continue
        folder = stage/('lod'+level) if level else dst
        updated[image['bufferView']] = (folder/(stem+'.png')).read_bytes()
    assert len(updated)==len(maps)*(1 if probe else 3)
    data = bytearray()
    for i,view in enumerate(doc['bufferViews']):
        buf = updated[i] if i in updated else payload(old,view)
        data.extend(bytes(-len(data)%4))
        view.update(byteOffset=len(data),byteLength=len(buf))
        data.extend(buf)
    path = stage/'probe.glb' if probe else target
    write_glb(path,doc,data)
    result, binary = read_glb(path)
    original, old = read_glb(source)
    for k in ('bufferViews','buffers'):
        original.pop(k)
    assert original=={k:result[k] for k in result if k not in ('bufferViews','buffers')}
    views = read_glb(source)[0]['bufferViews']
    assert len(result['bufferViews'])==len(views)
    for i,(before,after) in enumerate(zip(views,result['bufferViews'])):
        assert payload(binary,after)==updated.get(i,payload(old,before))
        if eyes and i in updated:
            assert updated[i]!=payload(old,before)
        assert dict(before,byteOffset=0,byteLength=0)==dict(after,byteOffset=0,byteLength=0)
    record = dict(sha256=digest(path),source=digest(source),replaced=len(updated),identical=len(views)-len(updated))
    print(record)
    if not probe:
        (out/'export.json').write_text(json.dumps(record,indent=2))
if __name__=='__main__':
    export('probe' in sys.argv)
