"""same_as.py <old.glb> <new.glb>: proof that only pictures changed: every accessor (all levels, shadows, skins, clips) byte for byte, and the whole document without images, views and buffer length"""
import json,struct,sys,hashlib
def rd(p):
    b=open(p,'rb').read();n=struct.unpack('<I',b[12:16])[0];return json.loads(b[20:20+n]),b[28+n:]
def view(g,b,i):v=g['bufferViews'][i];o=v.get('byteOffset',0);return b[o:o+v['byteLength']]
(A,a),(B,b)=rd(sys.argv[1]),rd(sys.argv[2]);bad=0
if len(A['accessors'])!=len(B['accessors']):bad+=1;print('FAIL number of accessors')
for i,(x,y) in enumerate(zip(A['accessors'],B['accessors'])):
    k=lambda d:{q:v for q,v in d.items() if q!='bufferView'}
    if k(x)!=k(y) or view(A,a,x['bufferView'])!=view(B,b,y['bufferView']):bad+=1;print('FAIL accessor',i)
s=lambda g:json.dumps({k:v for k,v in g.items() if k not in('bufferViews','buffers','images','accessors')},sort_keys=True)
if s(A)!=s(B):bad+=1;print('FAIL document (nodes, meshes, skins, clips, materials, extras)')
im=[(x.get('name',i),view(A,a,x['bufferView'])!=view(B,b,y['bufferView'])) for i,(x,y) in enumerate(zip(A['images'],B['images']))]
print(len(A['accessors']),'accessors,',len(A['meshes']),'meshes,',len(A['animations']),'clips compared; pictures changed:',[n for n,c in im if c],'of',len(im));print('PASS' if not bad else f'FAIL {bad}');sys.exit(bad>0)
