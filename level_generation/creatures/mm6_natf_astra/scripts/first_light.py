"""One private in-engine comparison at New Sorpigal. Leave the installed B row intact."""
from pathlib import Path
import math,os,subprocess,yaml
P=Path(__file__).resolve().parents[1]
G=P/'work/private_game'
out=P/'work/tmp'
models=G/'assets/worlds/mm6/models'
actors=models/'actors.yml'
text=(P.parents[2]/'assets_dev/worlds/mm6/models/actors.yml').read_text()
a=text.index('- descriptor: PeasantF4 A\n')
b=text.index('- descriptor: PeasantF4 B\n',a)
row=text[a:b].replace('  skin: natf_a\n','')
for name in ['mm6_natf','mm6_natf_blade_astra','mm6_natf_shield_astra']:
    target=models/(name+'_clay.glb')
    part=G/'model.glb'
    part.write_bytes((P/f'export/{name}.glb').read_bytes())
    part.replace(target)
    row=row.replace('/'+name.removesuffix('_astra')+'.glb','/'+target.name)
assert row.count('_clay.glb')==3
# Replace the link atomically. No write opens a linked data file.
copy=G/'private.yml'
copy.write_text(text[:a]+row+text[b:])
copy.replace(actors)
yaw=math.radians(192.456)
def pos(d,s):
    return [round(-3718+math.cos(yaw)*d-math.sin(yaw)*s),round(3246+math.sin(yaw)*d+math.cos(yaw)*s),1]
setup=['render hud off']
shots=[]
for j,key in enumerate(['old','clay','old_q','clay_q']):
    offset=(j-1.5)*134
    x,y,z=pos(520,offset)
    setup.extend([f'lua local c=evt.SummonMonstersById{{monster={605-j%2},count=1,radius=0,x={x},y={y},z=1,yawDegrees={12+43*(j//2)},hostile=false}} assert(c==1)','actor immobile last on'])
    shots.append(dict(name=key,commands=setup if j==0 else [],position=pos(421,offset),yaw=yaw,pitch=-.015,settle_seconds=3.0 if not j else 1.5))
tour=out/'light.yml'
tour.write_text(yaml.safe_dump(dict(output_dir=str(out),exit=True,shots=shots),sort_keys=False))
args=['python3','-B',str(G/'run_game.py'),'--binary',str(G/'openyamm'),'--assets',str(G/'assets'),'--settings',str(G/'settings.ini'),
      'natf-astra-light','--world','mm6','--map','oute3.odm','--position','-3718','3246','1','--yaw-radians',str(yaw),'--pitch-degrees','0',
      '--set','debug.immortal=true','--set','video.vsync=true','--set','debug.model_lod=0',
      '--set',f'debug.screenshot_tour_path={tour}','--warmup','2','--seconds','65']
with (out/'light.log').open('w') as log:
    subprocess.run(args,cwd=G,env=dict(os.environ,SDL_AUDIODRIVER='dummy',OPENYAMM_START_MINIMIZED='1'),stdout=log,stderr=log,check=True)

# Match crown to chin. Keep the same field of view below the chin on every crop.
from review import Image,board,A,sprite_head,fill
pictures=[]
for i in range(2):
    for j,height in enumerate([210,242]):
        name=shots[2*i+j]['name']
        src=Image.open(out/f'{2*i+j+1:02d}-{name}.png').convert('RGB')
        assert src.size==(1600,900)
        k=height/210
        x=800 if not i else 795
        area=(x-275*k,398-22*k,x+275*k,398+368*k)
        pictures.append(src.resize((550,390),Image.Resampling.LANCZOS,box=area))
    pictures.append(fill(sprite_head(i,210,True),390,550))
board(pictures,3,A/'24_first_glance.png',
      ['Installed   /   PeasantF4 B','STOP A4   /   clay','natfsta0   /   796',
       'Installed   /   PeasantF4 B','STOP A4   /   clay','natfsta1   /   796'])
