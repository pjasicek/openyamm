"""Publish only the checked candidate. Never replace the v2 archive."""
from pixels4c import *
import hashlib,shutil,zipfile,os

def read(name):
    return json.loads((proof/(name+'.json')).read_text())

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

candidate=job/'candidate.glb'
sha=digest(candidate)
gate=read('parity')
assert digest(backup)==gate['v2'] and sha==gate['sha256']
assert digest(job/'new/source/worlds/mm6/models/mm6_dru1.glb')==sha
assert len(gate['clips'])==9 and sum(r['samples'] for r in gate['clips'].values())==713
assert all(not r['problems'] for r in read('floor'))
assert (proof/'gait.txt').read_text().strip().endswith('PASSED')
assert 'inverted closed parts: 0' in (proof/'winding.txt').read_text()
assert all(record['max_channel_pct']<3 for g in read('means').values() for k,record in g.items() if k!='0')
for level in read('padding').values():
    for part in level.values():
        assert len(part['mips'])==5 and all(not bad for _,bad,_ in part['mips'])
assert len(read('contacts'))==4 and all(all(len(r)==1 for r in v.values()) for v in read('contacts').values())
pixels=read('pixels')
assert len(pixels)==180 and all(not (v['back'] or v['dark'] or v['magenta']) for v in pixels.values())
with zipfile.ZipFile(proof/'pixels.zip') as archive:
    assert set(archive.namelist())==set(pixels) and archive.testzip() is None
    for name in pixels:
        with archive.open(name) as f:assert Image.open(f).size==(1600,900)
for name in ['cloak','hairline','head_lod3','head_lod2','pixels']:
    with Image.open(proof/(name+'.png')) as im:im.verify()
temp=job/'publish.glb'
shutil.copyfile(candidate,temp)
assert digest(temp)==sha
os.replace(temp,target)
assert digest(target)==sha and digest(backup)==gate['v2']
print(target,sha)
