"""onelook.py: work/tmp/look_{a,b,c}.glb, the exported file with the parts of one wraith only, for gates that know no material variants."""
import json,struct
from pathlib import Path
P=Path(__file__).resolve().parents[1];b=(P/'work/claude/rob_wraith.glb').read_bytes();n=struct.unpack('<I',b[12:16])[0]
for i,t in enumerate('abc'):
    d=json.loads(b[20:20+n]);hid=next(k for k,m in enumerate(d['materials']) if m['name']=='Hidden')
    for m in d['meshes']:
        for p in m['primitives']:
            e=p.pop('extensions',None)
            if e:p['material']=next(x['material'] for x in e['KHR_materials_variants']['mappings'] if i in x['variants'])
        m['primitives']=[p for p in m['primitives'] if p['material']!=hid]
    d.pop('extensions');d['extensionsUsed']=[];j=json.dumps(d).encode();j+=b' '*(-len(j)%4);r=b[20+n:];(P/f'work/tmp/look_{t}.glb').write_bytes(struct.pack('<4sII',b'glTF',2,20+len(j)+len(r))+struct.pack('<I4s',len(j),b'JSON')+j+r)
