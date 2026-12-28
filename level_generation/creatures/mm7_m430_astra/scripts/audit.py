from pathlib import Path
import json,re,subprocess,hashlib
from PIL import Image
P=Path(__file__).resolve().parents[1]
B=P/'review/stopB'
doc=(B/'REPORT.md').read_text()
exported=max(p.stat().st_mtime for p in (P/'export').glob('*.glb'))
for name in 'a3 coverage nape nape_detail wrists anchors arm arm_other check cloth_motion contacts energy measures motion rays robe_wobble roots sample2 scan sculpt spare spin stride sway turns wax winding'.split():
    f=B/(name+'.txt')
    assert f.stat().st_size and f.stat().st_mtime>=exported,f
for f in [*B.glob('*.png'),*B.glob('*.jpg'),B/'attack.mp4',P/'work/wight.blend',P/'work/sculpt.blend']:
    if not f.name.startswith('audition'):assert f.stat().st_mtime>=exported,f
for label in ['head','turnaround','sleeve','Attack','Death','corpse']:
    assert (B/('a3_'+label+'.png')).stat().st_size>10000
assert (B/'wrists.txt').read_text().count('faces [] clear of inner []')==20
assert (B/'a3.txt').read_text().count('keys, seam')==10
assert len((B/'coverage.txt').read_text().splitlines())==40
assert (B/'sway.txt').read_text().count('  ok')==4
assert (B/'winding.txt').read_text().count('inverted closed parts: 0')==2
hand=re.search(r'hand top speed ([\d.]+)',(B/'motion.txt').read_text())
assert hand and float(hand[1])>=7
cloth=(B/'cloth_motion.txt').read_text().split('== m430 ')[1:]
assert len(cloth)==50
for section in cloth:
    rows=section.strip().splitlines()
    assert max(float(row.split('|')[1]) for row in rows[2:])<=10,rows[0]
for row in (B/'sample2.txt').read_text().splitlines():
    if ' reversals ' in row:assert float(row.split()[-3])<=10,row
arm=''.join((B/file).read_text() for file in ('arm.txt','arm_other.txt'))
assert arm.count('mesh nodes')==10 and len(re.findall(r'^ *\d+ +\d+\.\d+[* ]*\|',arm,re.M))==414
for row in arm.splitlines():
    if re.match(r'^ *\d+ +\d+\.\d+[* ]*\|',row):
        assert int(row.split('|')[7].split()[0])==0,row
for line in doc.splitlines():
    if line.startswith('/home/'):assert Path(line).is_file() and Path(line).stat().st_size>10000,line
for name in re.findall(r'`([a-zA-Z0-9_]+\.(?:jpg|png|txt))`',doc):
    assert (B/name).is_file() and (B/name).stat().st_size,name
for im in [*B.glob('*.png'),*B.glob('*.jpg')]:
    with Image.open(im) as picture:picture.verify()
for name in ['contacts.txt','turns.txt']:
    rows=(B/name).read_text().splitlines()
    assert len(rows)==(11 if name=='contacts.txt' else 32)
    assert not re.search(r'=[0-9.]*[1-9][0-9.]*@', '\n'.join(rows))
assert (B/'anchors.txt').read_text().count('misses []')==10
assert (B/'rays.txt').read_text().count('holes 0')==4
assert 'RESULT no FAIL' in (B/'check.txt').read_text()
assert (B/'stride.txt').read_text().strip().endswith('PASSED')
assert (B/'spare.txt').read_text().strip().endswith('PASSED')
assert len(list(B.glob('clip_*.jpg')))==10
assert not list((P/'work').rglob('*.blend1'))
for im in B.glob('clip_*.jpg'):
    with Image.open(im) as picture:
        assert (1500 if im.stem=="clip_Dead" else 8*368)<=picture.width<=3456 and picture.height>=3*368
assert len([l for l in (B/'roots.txt').read_text().splitlines() if '1 components 0 nonmanifold edges' in l])==4
assert len(list((P/'export').glob('*.glb')))==2
assert sum(int(l.split()[2]) for l in (B/'contacts.txt').read_text().splitlines() if 'None' in l)==414
assert sum(int(l.split('floor')[0].split()[-1]) for l in (B/'turns.txt').read_text().splitlines())==1352
rest=float(re.search('lower bound ([0-9.]+)',(B/'nape_detail.txt').read_text())[1])
print('Standing nape at frame 0, mm',rest,'HOLD UV' if rest>20 else 'review all three conditions')
print(len(list(B.glob('*.jpg'))),'boards')
for p in (P/'export').glob('*.glb'):print(hashlib.sha256(p.read_bytes()).hexdigest(),p.name)
file=B/'attack.mp4'
d=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',str(file)]))
a=d['streams'][0]
print(a['codec_name'],a['width'],a['height'],a['duration'],a['nb_frames'],a['r_frame_rate'])
assert len(d['streams'])==1 and a['nb_frames']=='43'
