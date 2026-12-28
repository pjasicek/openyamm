"""Cross-check the delivered comparison boards, private screenshots and measurements."""
from common import *
from glblib import Glb
from PIL import Image
import re, hashlib, subprocess

def widths(path):
    model=Glb(path)
    spans=[]
    for i in range(8):
        v=model.verts(i,np.repeat(np.eye(4)[None],len(model.d['skins'][0]['joints']),axis=0))
        ear=v[(v[:,1]>1.50)&(v[:,1]<1.68)]
        spans.append(round(np.ptp(ear[:,0])*1000,3))
    return spans

old=widths(W/'before_b2'/MODEL.name)
new=widths(MODEL)
assert len(set(new))==1 and new[0]==old[0]
rows=[line.split() for line in (OUT/'far_check.tsv').read_text().splitlines()[1:]]
rays=re.findall(r'LOD(\d) .*? (\d+) tris, (\d+) frames, see-through (\d+) of (\d+) pixels .*? shows in (\d+)',(OUT/'allframes.txt').read_text())
assert len(rays)==8 and len(rows)==63
with (OUT/'reduced.tsv').open('w') as stream:
    print('mesh triangles keys poses contacts min_mm ear_tip_max_delta_mm previous_span_mm span_mm depth_flags rays through gait measured_strides_m',file=stream)
    for i in range(1,8):
        stem=('lod' if i<4 else 'shadow')+str(i%4)
        checks=A([c[2:] for c in rows if c[0]==stem],float)
        keys,poses,hits=checks[:,:3].sum(0).astype(int)
        assert keys==430 and poses==1854 and not checks[:,5].max()
        idx,tris,frames,flags,total,opens=map(int,rays[i])
        assert idx==i and frames==keys and opens==0
        logs=(OUT/f'gait_mesh{i}.txt').read_text()
        assert logs.count('exit 0')==2 and '\nPASSED' in logs and 'FAIL' not in logs
        strides=re.findall(r'measured ([\d.]+) feet',logs)
        assert len(strides)==3
        print(stem,tris,keys,poses,hits,checks[:,3].min(),checks[:,5].max(),old[i],new[i],flags,total,opens,'pass',*strides,file=stream)

with (OUT/'capture.tsv').open('w') as stream:
    print('folder pictures runtime_errors',file=stream)
    for run,n in zip('day dungeon lod2 lod3 switch fight look corpse'.split(),[6,3,3,3,13,44,4,3]):
        folder=OUT/'game'/run
        pics=list(folder.glob('*.png'))
        assert len(pics)==n,(run,len(pics))
        for path in pics:
            assert path.stat().st_mtime>MODEL.stat().st_mtime,path
            with Image.open(path) as im:
                assert im.size==(1600,900)
                im.verify()
        issues=re.findall(r'(?im)^.*(?:model.*(?:refus|fail|error)|\berror\b).*$',(folder/'game.log').read_text(errors='replace'))
        print(run,n,len(issues),file=stream)
        if issues:print(issues[:3])
for board in 'sprite tiers faces_1m faces_3m hands levels game_day game_dungeon game_far switches shadows game_switches details paint'.split():
    path=OUT/(board+'.png')
    assert path.stat().st_mtime>MODEL.stat().st_mtime,path
    with Image.open(path) as im:im.verify()
diff=[r.split() for r in (OUT/'differences.tsv').read_text().splitlines()[1:]]
for i in '123':
    old,current,across=[np.array([r[-3:] for r in diff if r[:2]==[label,i]],float) for label in ('old','new','old-to-new')]
    assert len(old)==len(current)==len(across)==6
    print(i,np.round([old[:,0].mean(),current[:,0].mean(),current[:,1].max(),current[:,2].min(),across[:,0].mean()],3))
base=ROOT/'assets_dev/worlds/mm7/models/actors.yml'
patched=subprocess.check_output(['patch','-s','-o','-',base,P/'ready/actors_rows.patch'])
assert patched==(W/'cand/cooked/worlds/mm7/models/actors.yml').read_bytes()
print('Scratch patch matches the mounted rows.')
for line in (P/'ready/sha256.txt').read_text().splitlines():
    sha,name=line.split()
    assert hashlib.sha256((P/'ready'/name).read_bytes()).hexdigest()==sha
    print(sha,name)
