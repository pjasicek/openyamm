#!/usr/bin/env python3
"""same_but_lods.py <old.glb> <new.glb>: counts per mesh, and proof that clips, nodes, skins, variants and the LOD0 mesh are unchanged."""
import hashlib,json,struct,sys
SZ={5120:1,5121:1,5122:2,5123:2,5125:4,5126:4}; N={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4,'MAT4':16}
def load(p):
    b=open(p,'rb').read(); n=struct.unpack('<I',b[12:16])[0]; print(p.split('/')[-1],hashlib.sha256(b).hexdigest()); return json.loads(b[20:20+n]),b[28+n:]
def acc(g,b,i):
    a=g['accessors'][i]; v=g['bufferViews'][a['bufferView']]; w=SZ[a['componentType']]*N[a['type']]; s=v.get('byteStride',w); o=v.get('byteOffset',0)+a.get('byteOffset',0)
    return hashlib.md5((b[o:o+w*a['count']] if s==w else b''.join(b[o+k*s:o+k*s+w] for k in range(a['count'])))+a['type'].encode()).hexdigest()
def clips(g,b): return {a['name']:sorted((g['nodes'][c['target']['node']].get('name'),c['target']['path'],a['samplers'][c['sampler']].get('interpolation'),acc(g,b,a['samplers'][c['sampler']]['input']),acc(g,b,a['samplers'][c['sampler']]['output'])) for c in a['channels']) for a in g.get('animations',[])}
def nodes(g): return {n.get('name'):({k:n[k] for k in ('translation','rotation','scale','matrix') if k in n},[g['nodes'][c].get('name') for c in n.get('children',[])]) for n in g['nodes'] if 'mesh' not in n}
def skins(g,b): return [([g['nodes'][j].get('name') for j in s['joints']],acc(g,b,s['inverseBindMatrices'])) for s in g.get('skins',[])]
def mesh(g,b,m): return [(acc(g,b,q['indices']),sorted((k,acc(g,b,v)) for k,v in q['attributes'].items())) for q in m['primitives']]
def imgs(g,b):
    r=set()
    for i in g.get('images',[]):
        v=g['bufferViews'][i['bufferView']]; o=v.get('byteOffset',0); r.add(hashlib.md5(b[o:o+v['byteLength']]).hexdigest())
    return r
def main():
    (g,b),(h,c)=load(sys.argv[1]),load(sys.argv[2])
    tri=lambda G,m:sum(G['accessors'][q['indices']]['count']//3 for q in m['primitives'])
    nv=lambda m:[len(q.get('extensions',{}).get('KHR_materials_variants',{}).get('mappings',[])) for q in m['primitives']]
    old={m['name']:tri(g,m) for m in g['meshes']}
    for m in h['meshes']: print('  %-32s %6s -> %6d  variant maps %s'%(m['name'],old.get(m['name'],'new'),tri(h,m),nv(m)))
    print('LOD0 mesh same  ',mesh(g,b,g['meshes'][0])==mesh(h,c,h['meshes'][0]))
    a,d=clips(g,b),clips(h,c); print('clips same      ',a==d,len(d),'added',sorted(set(d)-set(a)),'changed or lost',[k for k in a if a[k]!=d.get(k)])
    x,y=nodes(g),nodes(h); print('nodes same      ',x==y,[k for k in set(x)|set(y) if x.get(k)!=y.get(k)][:8])
    print('skins same      ',skins(g,b)==skins(h,c))
    v=lambda G:[q['name'] for q in G.get('extensions',{}).get('KHR_materials_variants',{}).get('variants',[])]; print('variants same   ',v(g)==v(h),v(h))
    i,j=imgs(g,b),imgs(h,c); print('images          ',len(i),'->',len(j),'kept',len(i&j))
main()
