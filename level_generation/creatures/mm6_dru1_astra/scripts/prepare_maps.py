"""Replace only the embedded images. All animation and geometry come from the frozen review file."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parents[1]
w=P/'work'
sys.path.insert(0,str(P.parent/'lod_repair_claude/scripts'))
from build_lods import read_glb,compact,write_glb
doc,b=read_glb(w/'geometry4.glb')
b=bytearray(b)
for image in doc['images']:
    name=image['name']+'.png'
    data=(P/'textures'/name).read_bytes()
    if name not in ('dru1_basecolor.png','dru1_normal.png','dru1_head_basecolor.png','dru1_head_normal.png'):
        assert data==(w/'s3b/textures'/name).read_bytes()
    view=doc['bufferViews'][image['bufferView']]
    view.update(byteOffset=len(b),byteLength=len(data))
    b.extend(data)
write_glb(w/'reduced.glb',doc,bytes(compact(doc,b)))
