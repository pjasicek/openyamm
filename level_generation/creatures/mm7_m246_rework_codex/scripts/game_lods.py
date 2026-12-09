"""Show all three real bindings at forced mesh levels with fixed indoor-arena cameras and shadows."""
from common import *
from PIL import Image,ImageDraw,ImageFont
import os,subprocess,yaml,fcntl
side=sys.argv[1];dest=ROOT/'review/game'/side/'lod';dest.mkdir(parents=True,exist_ok=True)
lock=(ROOT/'work'/('range-'+side+'.lock')).open('a')
fcntl.flock(lock,fcntl.LOCK_EX)
receipt=dest/'capture.json'
source=sha(BODY if side=='before' else EXPORT)
mount_hash=sha(ROOT/'work/stage/roots-mounted'/side/'worlds/mm7/models/actors.yml')
if receipt.exists():
    prior=json.loads(receipt.read_text())
    if prior.get('camera_axis')=='+X' and prior['source']==source and prior['bound_manifest']==mount_hash and (dest/'sheet.jpg').exists():
        sys.exit(0)
def write(name,data):
    f=dest/name;f.write_text(yaml.safe_dump(data,sort_keys=False));return str(f)
ys=[4400,4250,4100];x=4850;y=4250
arena=write('arena.yml',dict(name='A12 forced detail',world='mm7',map='7d05.blv',party=dict(position=[4150,4250,1],invulnerable=True),
    monsters=[dict(monster_id=271+i,hostile=False,position=[x,actor_y,1]) for i,actor_y in enumerate(ys)]))
cams={};distances={}
for px in (450,180,72):
    d=float(1.706*110*720/(2*px*np.tan(np.deg2rad(25))));distances[px]=d
    key=dict(at=0,position=[x-d,y,102],look_at=[x,y,95],fov=50)
    cams['at'+str(px)]=dict(letterbox=False,shots=[dict(duration=60,keys=[key,dict(key,at=60)])])
camera=write('cameras.yml',dict(format_version=1,kind='openyamm_cinematics',cinematics=cams))
setup=['arena load '+arena,'arena overlay off','render hud off','render shadows on','cinematic load '+camera]
setup+=['actor immobile '+str(i)+' on' for i in range(3)]
pose='lua local n=0 for i=0,399 do local id=evt.GetMapActorMonsterId(i) if id and id>=271 and id<=273 then evt.FaceActorTo(i,4150,4640,0) evt.PlayActorClip(i,[[Standing]],true) n=n+1 end end assert(n>=3)'
steps=[dict(expect='gameplay'),dict(console=setup)]
for px in (450,180,72):
    steps.append(dict(console='cinematic play at'+str(px)))
    for lod in range(4):steps.extend([dict(console=[f'render lod {lod}',pose]),dict(capture=f'p{px}-lod{lod}')])
tour=write('tour.yml',dict(output_dir=str(dest),exit=True,steps=steps))
args=[REPO/'tools/run_game.sh','--isolated','a12-lod-'+side,'--assets',ROOT/'work/stage/roots-mounted'/side,'--world','mm7','--map',
      '7d05.blv','--warmup','0','--seconds','90','--set','video.resolution=1280x720','--set','video.shadows=true','--set',
      'debug.actor_models=true','--set','debug.menu_input_tour_path='+tour]
with (dest/'launch.log').open('w') as log:
    subprocess.run(args,cwd=REPO,stdout=log,stderr=subprocess.STDOUT,check=True,env={**os.environ,'TMPDIR':str(ROOT/'work/tmp')})
run=Path((dest/'launch.log').read_text().split('Isolated run: ')[1].splitlines()[0]);log=(run/'game.log').read_text()
assert 'Lua failed' not in log and log.count('Menu tour: saved screenshot:')==12
sheet=Image.new('RGB',(1280,3*205),'#24292c');draw=ImageDraw.Draw(sheet)
for j,px in enumerate((450,180,72)):
    for lod in range(4):
        f=dest/f'p{px}-lod{lod}.png';im=Image.open(f).convert('RGB');jpg=f.with_suffix('.jpg');im.save(jpg,quality=92)
        assert Image.open(jpg).size==im.size;f.unlink();im.thumbnail((320,180));sheet.paste(im,(320*lod,j*205+23))
        draw.text((320*lod+5,j*205+5),f'{side} | nominal {px} px | LOD {lod}',fill='white')
sheet.save(dest/'sheet.jpg',quality=90)
save(dest/'capture.json',dict(run=str(run),source=sha(BODY if side=='before' else EXPORT),camera_axis='+X',camera_distances_world_units=distances,
    bound_manifest=sha(ROOT/'work/stage/roots-mounted'/side/'worlds/mm7/models/actors.yml'),log_lines=[l for l in log.splitlines() if 'model LOD' in l or 'screenshot:' in l or 'Cinematic' in l][-65:]))
