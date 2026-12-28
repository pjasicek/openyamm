"""onelevel.py <in.glb> <level 1..3> <out.glb>: the file with that far level in the place of the near mesh, only for pictures"""
import json,struct,sys
from pathlib import Path
d=Path(sys.argv[1]).read_bytes();n=struct.unpack('<I',d[12:16])[0];j=json.loads(d[20:20+n]);b=d[20+n:];l=int(sys.argv[2]);i=next(k for k,m in enumerate(j['meshes']) if m['name']==f'Wight_LOD{l}')
for x in j['nodes']:
    if x.get('mesh')==0:x['mesh']=i
j['meshes'][i]['name']='Wight';j['meshes'][0]['name']='near';t=json.dumps(j,separators=(',',':')).encode();t+=b' '*(-len(t)%4);Path(sys.argv[3]).write_bytes(struct.pack('<4sIII4s',b'glTF',2,20+len(t)+len(b),len(t),b'JSON')+t+b)
