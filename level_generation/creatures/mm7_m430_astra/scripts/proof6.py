"""Compare S5 and S6 byte ranges, including every embedded PNG and non-image buffer."""
from pathlib import Path
from hashlib import sha256
from copy import deepcopy
from fk import G

P=Path(__file__).resolve().parents[1]
old=P/'work/s6'
new=P/'ready'
manifest=old/'sha256.txt'
assert manifest.read_bytes()==(P/'review/stopB2/package.sha256').read_bytes()
for line in manifest.read_text().splitlines():
    digest,path=line.split()
    file=Path(path).name
    data=(old/file).read_bytes()
    assert sha256(data).hexdigest()==digest
    print('S5',file,digest)
    if file!='mm7_m430.glb':
        assert data==(new/file).read_bytes()
        print('S6 byte-identical',file)
a,b=[G('',folder/'mm7_m430.glb') for folder in (old,new)]
def payload(g,i):
    v=g.j['bufferViews'][i]
    start=v.get('byteOffset',0)
    return g.b[start:start+v['byteLength']]
images={t['bufferView']:t['name'] for t in a.j['images']}
assert a.j['images']==b.j['images']
changed=[]
for i in range(len(a.j['bufferViews'])):
    u,v=payload(a,i),payload(b,i)
    if u!=v:changed.append(i)
    if i in images:
        print(images[i],'unchanged' if u==v else 'changed',sha256(v).hexdigest())
        if images[i]=='Head_BaseColor':
            assert u==(old/'Head_BaseColor.png').read_bytes()
            assert v==(P/'textures/Head_BaseColor.png').read_bytes()
            print('previous',sha256(u).hexdigest())
assert len(changed)==1 and images[changed[0]]=='Head_BaseColor'
i=changed[0]
# Ignore only the changed image span, its alignment padding and the resulting offsets.
doc=deepcopy(a.j)
start=doc['bufferViews'][i]['byteOffset']
end=doc['bufferViews'][i+1]['byteOffset']
delta=len(b.b)-len(a.b)
assert a.b[:start]==b.b[:start] and a.b[end:]==b.b[end+delta:]
for g in (a,b):
    data=payload(g,i)
    stop=g.j['bufferViews'][i+1]['byteOffset']
    assert g.b[start+len(data):stop]==bytes(-len(data)%4)
doc['buffers'][0]['byteLength']+=delta
doc['bufferViews'][i]['byteLength']=len(payload(b,i))
for item in doc['bufferViews'][i+1:]:item['byteOffset']+=delta
assert doc==b.j
print('Identical binary outside aligned head image (including padding):',start,'prefix bytes,',len(a.b)-end,'suffix bytes')
print('JSON identical after accounting for PNG length, buffer length and subsequent offsets. Aligned size delta',delta)
print('Verified',len(a.j['accessors']),'accessors,',len(a.j['animations']),'clips,',len(images)-1,'other body images')
print('PASS: only Head_BaseColor changed')
