"""Cross-check the STOP C files, including all of the proof paths, after the report is written."""
import hashlib
import json
from ast import literal_eval
from pathlib import Path
import struct
review=Path(__file__).resolve().parents[1]/'review/stop_b'
def read(name): return (review/name).read_text()
glb=review.parents[1]/'ready/mm7_m214.glb'
archive=review.parents[1]/'work/ready_stop_b3'
for entry in (archive/'sha256.txt').read_text().splitlines():
    expected,original=entry.split(maxsplit=1)
    assert hashlib.sha256((archive/Path(original).name).read_bytes()).hexdigest()==expected
assert (archive/'actors_rows.patch').read_bytes()==glb.with_name('actors_rows.patch').read_bytes()
data=glb.read_bytes()
digest=hashlib.sha256(data).hexdigest()
length=struct.unpack_from('<I',data,12)[0]
asset=json.loads(data[20:20+length])
assert len(asset['images'])==32 and len(asset['meshes'])==8
prims=asset['meshes'][0]['primitives']
assert all('TEXCOORD_0' in p['attributes'] for p in prims)
count=sum(asset['accessors'][p['indices']]['count'] for p in prims)
assert 0<count<=3*12000
assert str(count//3) in read('measures.txt')
assert f'edges times used Counter({{2: {count//2}}})' in read('measures.txt')
assert len(asset['skins'][0]['joints'])==68
clips={row['name'] for row in asset['animations']}
assert len(clips)==10
report=read('REPORT.md')
assert digest in report and digest in read('measures.txt') and 'PENDING' not in report
assert digest in read('cooked_from.txt')
assert '651 descriptors on 189 models, 0 refused' in read('bindings.txt')
assert read('audit.txt').count('retained UV corners match B3')==2
assert 'Nodes, clips and samplers match B3' in read('audit.txt')
assert 'over 35 0' in read('shape.txt')
assert digest in read('gates.txt') and 'exit 0 at ' in read('gates.txt')
assert 'finite, noncollapsed and welded 411 keys x 8 meshes' in read('audit.txt')
for tour in (review/'game').iterdir():
    log=(tour/'game.log').read_text()
    assert 'vsync=true' in log and 'hud=off' in log,tour
    assert ('/work/cand/cooked/worlds/mm7' in log)==(not tour.name.startswith('old')),tour
    shots=list(tour.glob('*.png'))
    assert shots and len(shots)==log.count('saved screenshot:'),tour
    for shot in shots:
        assert str(shot) in log,shot
        with shot.open('rb') as stream:
            assert struct.unpack_from('>II',stream.read(24),16)==(1280,720),shot
proofs=set(review.rglob('*.png'))
for item in report.splitlines():
    if item.startswith('/'):
        path=Path(item)
        assert path.is_file() and path.stat().st_size>0,path
        proofs.discard(path)
assert not proofs,proofs
for level in (1,2,3):
    with (review/f'motion_{level}.png').open('rb') as film:
        assert struct.unpack_from('>II',film.read(24),16)==(1992,1992)
for name in clips:
    png=review/f'{name}_full.png'
    w,h=struct.unpack_from('>II',png.read_bytes(),16)
    assert h%664==0 and w<=3200,(name,w,h)
    assert name+' ' in read('touch.txt')
contacts=read('touch.txt').splitlines()
grip=[row for row in contacts if row.startswith('handL on bow')]
assert len(grip)==len(clips) and sum(int(row.split()[-1]) for row in grip)==411
assert not any(row.startswith(('turn','q-upper','q-head','q-neck','q-leg','q-hip','trim-','s-','bow-','armL-','armR-')) for row in contacts)
for check in ('string samples to head surface mm', 'L to head surface mm', 'R to head surface mm'):
    gaps=[literal_eval(row.split('mm ')[1]) for row in contacts if row.startswith(check)]
    assert len(gaps)==1 and gaps[0][1]>=80,gaps
assert read('touch.txt').count('quiver to vest mm')==len(clips)
assert read('touch.txt').count('quiver inside closed shell mm')==len(clips)
assert read('touch.txt').count('distal to chest mm')==len(clips)*2
assert not any(row.startswith(('upperL-chest','upperR-chest','upperL-roll','upperR-roll')) for row in contacts)
assert read('touch.txt').count('quiver to right upper arm mm')==2
widths=[line.split('rest and posed mm ')[1] for line in read('measures.txt').splitlines() if 'min arm width' in line]
assert len(widths)==len(clips)
for row in widths:
    left,right=literal_eval(row.replace(') (','), ('))
    assert min(left[0],right[0])>=80,row
assert '<<SPIN' not in read('scan.txt')
assert all((review/name).is_file() for name in ['back.png','death_pairs.png','compare_profile.png'])
assert 'RESULT no FAIL' in read('check_glb.txt')
assert 'PASSED' in read('post_gait.txt')
assert read('gait_gate.txt').count(' ok')==4
assert read('see_through.txt').count('holes 0')==4
assert f"{int(read('see_through.txt').split('rays ')[1].split()[0]):,} rays" in report
assert 'frames 411' in read('measures.txt')
assert len(read('aim.txt').splitlines())==55
assert read('summary.txt').count('flagged frames')==2*len(clips)
print('Verified',digest,len(clips),'clips',len(list(review.rglob('*.png'))),'proofs, 8 meshes')
