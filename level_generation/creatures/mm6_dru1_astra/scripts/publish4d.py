"""Summarise the light checks and replace only the local candidate after final verification."""
import csv,os,shutil,zipfile
from roll4d import *

def read(name):
    return json.loads((review/name).read_text())

gate=read('parity.json')
sha=gate['sha256']
assert sha==digest(candidate)==digest(work/'new/source/worlds/mm6/models/mm6_dru1.glb')
assert digest(v3)==gate['v3_sha256']==digest(job/'new/source/worlds/mm6/models/mm6_dru1.glb')
assert digest(backup)==digest(job/'old/source/worlds/mm6/models/mm6_dru1.glb')
assert digest(target) in (sha,digest(v3))
assert (review/'gait.txt').read_text().strip().endswith('PASSED')
assert 'inverted closed parts: 0' in (review/'winding.txt').read_text()
assert gate['mean_max_percent']<3
for name in ['roll.png','roll_lod1.png']:
    with Image.open(review/name) as im:im.verify()
for tier in 'abc':
    folder=Path('tier_'+tier)
    pixels=read(folder/'pixels.json')
    assert len(pixels)==180 and all(not (v['back'] or v['dark'] or v['magenta']) for v in pixels.values())
    with zipfile.ZipFile(review/folder/'pixels.zip') as archive:
        assert set(archive.namelist())==set(pixels) and archive.testzip() is None
        for name in pixels:
            with archive.open(name) as f:assert Image.open(f).size==(1600,900)
    if tier!='a':
        raw=read(folder/'raw.json')['frames']
        assert raw.keys()==pixels.keys()
        for row in raw.values():
            assert not row['back'] and not row['magenta']
            assert all(p['rgb']==p['v3'] and max(p['rgb'])>25 for p in row['candidate'])

light=read('light.json')
with (review/'measurements.csv').open('w',newline='') as f:
    tab=csv.writer(f,lineterminator='\n')
    tab.writerow(['version','lod','strip','tier','key','world_segment_pct','world_triangle_pct',
                  'world_within_triangle_pct','local_segment_pct','local_triangle_pct'])
    for version in versions:
        for lod in ['0','1']:
            level=light[version][lod]
            assert set(rolls)<=level.keys()
            for tag,stats in level.items():
                if tag=='caps':continue
                for i,tier in enumerate('ABC'):
                    for j,key in enumerate(['left','right','front']):
                        world=stats['world'][i][j]
                        local=stats['local'][i][j]
                        if version=='4d' and tag in rolls:assert world[0]<=4 and world[1]<=2
                        values=[*world,stats['within_triangle'][i][j],*local]
                        tab.writerow([version,lod,tag,tier,key,*[f'{v:.6f}' for v in values]])

temp=work/'publish.glb'
shutil.copyfile(candidate,temp)
assert digest(temp)==sha
os.replace(temp,target)
assert digest(target)==sha and digest(v3)==gate['v3_sha256']
print(target,sha)
