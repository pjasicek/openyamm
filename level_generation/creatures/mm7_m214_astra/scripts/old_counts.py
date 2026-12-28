"""Count original source meshes, without modifying or unpacking runtime files."""
from pathlib import Path
import struct,json
p=Path(__file__).resolve().parents[4]/'assets_source/worlds/mm7/models'
for suffix in ['','_bow','_arrow']:
    path=p/f'mm7_m214{suffix}.glb'
    with path.open('rb') as f:
        assert f.read(4)==b'glTF'
        f.seek(12)
        length,kind=struct.unpack('<I4s',f.read(8))
        assert kind==b'JSON'
        j=json.loads(f.read(length))
    for mesh in j['meshes']:
        n=sum(j['accessors'][prim['indices']]['count'] for prim in mesh['primitives'])
        assert n%3==0
        print(path.name,mesh.get('name'),n//3)
