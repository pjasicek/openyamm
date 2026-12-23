"""shadow_doubles.py <name>...: read only. Installed models: triangles and vertices per level, and how many shadow vertices are doubles (same position, joints and weights)."""
import json,struct,glob,os,sys
import numpy as np
R='/home/pjasicek/github/OpenYAMM/assets_dev/'
CT={5120:('i1',1),5121:('u1',1),5122:('i2',2),5123:('u2',2),5125:('u4',4),5126:('f4',4)}; NC={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}
def acc(j,b,o,i):
    a=j['accessors'][i]; v=j['bufferViews'][a['bufferView']]; t,s=CT[a['componentType']]; n=NC[a['type']]; st=v.get('byteStride',s*n); q=np.frombuffer(b,'u1',count=st*(a['count']-1)+s*n,offset=o+v.get('byteOffset',0)+a.get('byteOffset',0))
    return np.lib.stride_tricks.as_strided(q,(a['count'],s*n),(st,1)).copy()
for n in sys.argv[1:]:
    ps=glob.glob(R+f'worlds/*/models/{n}.glb')+glob.glob(R+f'engine/models/{n}.glb')
    if not ps: print(n,'not installed'); continue
    b=open(ps[0],'rb').read(); k=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+k]); o=28+k
    for nd in j['nodes']:
        if 'mesh' not in nd: continue
        m=j['meshes'][nd['mesh']]; e=m.get('extras') or {}; L=[nd['mesh']]+e.get('openyamm_lods',[]); S=e.get('openyamm_shadow_lods',[])
        tri=lambda i:sum(j['accessors'][p['indices']]['count']//3 for p in j['meshes'][i]['primitives'])
        V=[]
        for i in S:
            tot=u=0
            for p in j['meshes'][i]['primitives']:
                A=p['attributes']; cols=[acc(j,b,o,A[x]) for x in sorted(A) if x=='POSITION' or x.startswith(('JOINTS','WEIGHTS'))]; q=np.concatenate(cols,1); tot+=len(q); u+=len(np.unique(q,axis=0))
            V.append((tot,u))
        print(f'{n:24}{nd.get("name","")[:14]:15} colour {[tri(i) for i in L]} shadow {[tri(i) for i in S]} shadow vertices now>merged {[f"{a}>{c}" for a,c in V]}')
