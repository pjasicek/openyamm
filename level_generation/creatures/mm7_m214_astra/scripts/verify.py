"""Cross-check the STOP A files, including all of the proof paths, after the report is written."""
import hashlib
import json
from ast import literal_eval
from pathlib import Path
import struct
review=Path(__file__).resolve().parents[1]/'review/stop_a'
def read(name): return (review/name).read_text()
glb=review/'mm7_m214_astra.glb'
data=glb.read_bytes()
digest=hashlib.sha256(data).hexdigest()
length=struct.unpack_from('<I',data,12)[0]
asset=json.loads(data[20:20+length])
assert 'images' not in asset
prims=asset['meshes'][0]['primitives']
assert all('TEXCOORD_0' not in p['attributes'] for p in prims)
count=sum(asset['accessors'][p['indices']]['count'] for p in prims)
assert 0<count<=3*12000
assert str(count//3) in read('measures.txt')
assert f'edges times used Counter({{2: {count//2}}})' in read('measures.txt')
assert len(asset['skins'][0]['joints'])==68
clips={row['name'] for row in asset['animations']}
assert len(clips)==10
report=read('REPORT.md')
assert digest in report and digest in read('measures.txt') and 'PENDING' not in report
proofs=set(review.glob('*.png'))
for item in report.splitlines():
    if item.startswith('/'):
        path=Path(item)
        assert path.is_file() and path.stat().st_size>0,path
        proofs.discard(path)
assert not proofs,proofs
for path in review.iterdir():
    # Auditions and the shoulder weight solve are inputs to the GLB.
    if path.name.startswith('audition_') or path.name=='weight_solve.txt':
        assert path.stat().st_size and path.stat().st_mtime<=glb.stat().st_mtime,path
        continue
    assert path.stat().st_size and path.stat().st_mtime>=glb.stat().st_mtime,path
for name in clips:
    for side in ['full','hands']:
        png=review/f'{name}_{side}.png'
        w,h=struct.unpack_from('>II',png.read_bytes(),16)
        assert h%(896 if side=='full' else 320)==0 and w<=2560,(name,w,h)
    assert name+' ' in read('touch.txt')
contacts=read('touch.txt').splitlines()
grip=[row for row in contacts if row.startswith('handL on bow')]
assert len(grip)==len(clips) and sum(int(row.split()[-1]) for row in grip)==411
assert not any(row.startswith(('turn','q-upper','q-head','q-neck','q-leg','q-hip','trim-','s-','bow-','armL-','armR-')) for row in contacts)
assert read('touch.txt').count('quiver to vest mm')==len(clips)
assert read('touch.txt').count('quiver inside closed shell mm')==len(clips)
assert read('touch.txt').count('distal to chest mm')==len(clips)*2
assert not any(row.startswith(('upperL-chest','upperR-chest')) for row in contacts)
assert read('touch.txt').count('quiver to right upper arm mm')==2
widths=[line.split('rest and posed mm ')[1] for line in read('measures.txt').splitlines() if 'min arm width' in line]
assert len(widths)==len(clips)
for row in widths:
    left,right=literal_eval(row.replace(') (','), ('))
    assert min(left[0],right[0])>=80,row
assert '<<SPIN' not in read('scan.txt')
assert all((review/name).is_file() for name in ['back.png','death_pairs.png','detailed.png'])
assert 'RESULT no FAIL' in read('check_glb.txt')
assert 'PASSED' in read('post_gait.txt')
assert read('gait_gate.txt').count(' ok')==4
assert 'holes 0' in read('see_through.txt')
assert f"{int(read('see_through.txt').split('rays ')[1].split()[0]):,} rays" in report
assert 'frames 411' in read('measures.txt')
assert len(read('aim.txt').splitlines())==55
assert read('summary.txt').count('flagged frames')==2*len(clips)
print('Verified',digest,len(clips),'clips',len(list(review.glob('*.png'))),'proofs, no UV channel or images')
