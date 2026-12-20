"""Cross-check the final asset, archived mesh and review evidence."""
from bind import *
from PIL import Image
import hashlib,json

review=P/'review'
dest=review/'s6'
src=work/'s5/orig'
assert (work/'surface.npz').read_bytes()==(src/'surface.npz').read_bytes()
prior=np.load(src/'motion.npz')
motion=np.load(work/'motion.npz')
for field in ('names','h','b','parent'):
    assert np.array_equal(motion[field],prior[field])
bells=sum(sec['bell'][1:9],[])
changed=np.flatnonzero((motion['weights']!=prior['weights']).any(1))
assert np.array_equal(changed,np.sort(np.r_[bells,side_ids(bells,-1)]))
arms=np.zeros(nk,bool)
for d,s in sides:
    arms[keys.index(d+' UpperArm'):keys.index(d+' BellSide')+1]=True
for k in roles:
    for suffix in 'XR':
        a=motion[k+suffix][:,~arms]
        assert np.array_equal(a,prior[k+suffix][:,~arms])

for path in [dest/(name+'.png') for name in ('old_standing','outline','side_compare','hands_clips','sleeve_four','bell_paint')]+[
        review/'s2'/(k+'.png') for k in ('Standing','Walk2')]:
    with Image.open(path) as image:image.verify()

viewer=json.loads((dest/'viewer_check.json').read_text())
assert viewer['switched']==224 and not viewer['failed'] and not viewer['consoleErrors']
quality=json.loads((dest/'quality.json').read_text())[0]['materials']
assert max(a['stretch_p90'] for a in quality)<=1.5
contract=json.loads((review/'s4/contract.json').read_text())
paint=json.loads((dest/'bell_quality.json').read_text())
export=P/'export/mm7_m372_astra.glb'
assert hashlib.sha256(export.read_bytes()).hexdigest()==contract['sha256']==paint['source_sha256']
print(contract['sha256'])
