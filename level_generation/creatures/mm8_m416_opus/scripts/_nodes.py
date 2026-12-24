import json,struct,sys
b=open(sys.argv[1],'rb').read(); n=struct.unpack('<I',b[12:16])[0]; d=json.loads(b[20:20+n]); par={c:i for i,x in enumerate(d['nodes']) for c in x.get('children',[])}
for i,x in enumerate(d['nodes']):
    if x['name'].startswith(('Socket','Bolt','String','Crossbow','Quiver','Pirate')): print(x['name'],'<-',d['nodes'][par[i]]['name'] if i in par else None,{k:v for k,v in x.items() if k not in('name','children')})
