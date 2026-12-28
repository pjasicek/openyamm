import json,struct
b=open('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m628_opus/ready/mm8_m628.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; d=json.loads(b[20:20+n]); print('tris',sum(d['accessors'][p['indices']]['count']//3 for m in d['meshes'] for p in m['primitives']),'joints',len(d['skins'][0]['joints']),'clips',[a['name'] for a in d['animations']],len(b))
