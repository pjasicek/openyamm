"""Check the S5 packet before handing it to the lead."""
from pathlib import Path
import hashlib,subprocess,re
from PIL import Image
P=Path(__file__).resolve().parents[1]
B=P/'review/stopB'
D=P/'review/stopB2'
W=P/'work'
ready=P/'ready'
def data(key):return (D/(key+'.txt')).read_text()
def digest(file):return hashlib.sha256(file.read_bytes()).hexdigest()
files=[ready/name for name in ['mm7_m430.glb','mm7_m430_dagger_astra.glb','actors_rows.patch']]
for f in files[:2]:
    assert f.is_file() and digest(f)==digest(W/'cand/source/worlds/mm7/models'/f.name)
for f in ['frozen','paint']:
    subprocess.run(['sha256sum','-c',str(B/(f+'.sha256'))],check=True)
raw=P.parents[2]/'assets_dev/worlds/mm7/models/actors.yml'
copy=W/'tmp/patchbase.yml'
copy.write_bytes(raw.read_bytes())
result=subprocess.run(['patch','--batch','--silent','-o','-',str(copy),str(files[-1])],cwd=copy.parent,check=True,capture_output=True)
assert result.stdout==(W/'cand/cooked/worlds/mm7/models/actors.yml').read_bytes()
print('Candidate actor rows verified in memory')
assert files[-1].read_bytes()==(W/'s5'/files[-1].name).read_bytes()
assert data('frozen').count('identical accessors')==2
assert data('strands').count('1656 tests')==2
assert 'wet' in data('paint_checks') and 'hem' in data('colours')
assert 'RESULT no FAIL' in data('check')
assert all(data(k).strip().endswith('PASSED') for k in ['stride','spare'])
assert data('rays').count('holes 0')==4
assert data('coverage').count('keys')==40
assert data('turns').count('floor')==32
assert data('contacts').count('floor')==10
assert 'samples 414' in data('measures')
assert data('winding').count('parts: 0')==2
assert data('skin').count('mask errors 0')==2
assert (D/'scene.log').read_text().count('socket error')==5
for model,n in [('mm7_m430',5),('mm7_m430_dagger_astra',4)]:
    assert len(re.findall(r'escaping +0 ',data('uv_'+model)))==n
for name in ['levels','switch','reference','tiers','sprite','sleeve','day','dungeon','game_approach','game_death','game_lod','game_fight','details','visibility','paths','rest','victim','head_1m','head_3m','hands']:
    assert (D/(name+'.jpg')).is_file()
for clip in ['Standing','Walking','Jog','Sprint','Running','Fidget','Attack','Hit','Death','Dead']:
    for prefix in ['clip_','hair_']+(['wrist_R_','wrist_L_'] if clip in ['Attack','Hit','Death'] else []):
        assert (D/(prefix+clip+'.jpg')).is_file()
for f in D.glob('*.jpg'):
    assert f.stat().st_mtime_ns>max(g.stat().st_mtime_ns for g in files[:2]),f
    with Image.open(f) as im:im.verify()
for g in (D/'game').iterdir():
    if g.name=='dungeon_before':continue
    assert min(f.stat().st_mtime_ns for f in g.glob('*.png'))>max(f.stat().st_mtime_ns for f in files[:2]),g
    assert 'vsync=true' in (g/'game.log').read_text(errors='replace')
print('Game screenshots',len(list((D/'game').glob('*/*.png'))))
receipt=''.join(f'{digest(f)}  {f}\n' for f in files)
assert receipt==(D/'package.sha256').read_text()
(ready/'sha256.txt').write_text(receipt)
print(receipt,end='')
