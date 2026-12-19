"""Cross-check the plate set, gate outputs and half-frame sample counts."""
from audit import *
import csv
records=json.loads((out/'measurements.json').read_text())
assert 'PASSED' in (out/'gait.txt').read_text()
assert 'FAIL' not in (out/'wrist.txt').read_text()
assert max(json.loads((W/'reopened.json').read_text()).values())<.1
strength=json.loads((out/'strength.json').read_text())
grip=json.loads((out/'grip.json').read_text())
rest=np.array(grip['rest_hip_mm'])
n=0
for role,(src,count) in clips.items():
    record=records[role]
    contact=json.loads((W/(role+'.contacts.json')).read_text())
    assert contact['samples']==count*2+1 and not contact['hits'] and not record['contacts'],role
    n+=contact['samples']
    assert min(record['min_z'])>=0
    if role=='Jog':
        floor=np.array([skinning(g,np.concatenate(legs))[:,2].min() for g in load_clip(role)])
        assert np.count_nonzero(np.diff((floor>20).astype(int))==1)==2
        assert (floor<2).mean()>.5
    else:assert record['support']<20
    assert record['hand_max']<=4.5 and record['arm_p99']<=2,role
    assert record['grip_error']<.1 and record['min_slit']>0
    assert record['wing_max']<4
    if role!='Dead':assert min(strength[role]['ratios'])>.85
    if role in walks:assert (np.array(record['hip_mm'])-rest).max()<=10
    if role in ('Attack','Cast'):assert record['clear']>=.8*contact['samples']
    for file,size in [(role,(12*344,7*385)),('look_'+role,(1280,960))]:
        with Image.open(out/(file+'.png')) as im:
            assert im.size==size,(file,im.size)
            im.verify()
assert records['Standing']['max_knee']<=8
assert records['Walking']['back']-records['Standing']['back']<=200
assert len(list(csv.DictReader((out/'wrist.csv').open())))==2*n
for name in ['donors','side_outline','hands','turntable','wings_Attack','wings_Strike','floor_Death','floor_Dead','../head_game']:
    with Image.open(out/(name+'.png')) as im:im.verify()
print('Validated',n,'poses across',len(records),'actions.')
