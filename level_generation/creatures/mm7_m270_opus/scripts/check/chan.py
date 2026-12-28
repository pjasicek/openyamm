import json,struct,sys
from collections import Counter
b=open('/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm7_m270_opus/export/mm7_m270.glb','rb').read(); n=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+n]); N=j['nodes']
for a in j['animations']:
    c=Counter((ch['target']['path'],a['samplers'][ch['sampler']].get('interpolation','LINEAR')) for ch in a['channels']); e=[(ch['target']['path'],a['samplers'][ch['sampler']].get('interpolation','LINEAR'),j['accessors'][a['samplers'][ch['sampler']]['input']]['count']) for ch in a['channels'] if N[ch['target']['node']].get('name') in('Eyes','Staff')]
    print(a['name'],dict(c),e)
par={c:i for i,x in enumerate(N) for c in x.get('children',[])}
for i,x in enumerate(N):
    if x.get('name') in('Eyes','Staff'): print(x, 'parent',N[par[i]].get('name'))
