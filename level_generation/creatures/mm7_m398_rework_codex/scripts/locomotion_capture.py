"""Film the bound monster in native pursuit at full speed or under the native Slow spell."""
from pathlib import Path
import json,re,subprocess,sys,yaml,hashlib,os,shutil
P=Path(__file__).resolve().parents[1]
ROOT=P.parents[2]
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def shipping_stage():
    # Keep a private copy of the exact shipped cook and manifest with read-only mounts for the rest of MM7.
    stage=P/'work/review2/shipping-stage';live=ROOT/'assets_dev'
    branch=Path('worlds/mm7/models')
    for rel in (Path('.'),Path('worlds'),Path('worlds/mm7'),branch):
        here=stage/rel;here.mkdir(exist_ok=True,parents=True)
        for src in (live/rel).iterdir():
            dest=here/src.name
            if (rel/src.name) in (Path('worlds'),Path('worlds/mm7'),branch):continue
            if src.is_file() and dest.is_symlink():
                dest.unlink()  # The runtime's individual-file lookup requires a regular file.
            if dest.exists() or dest.is_symlink():continue
            if rel==branch and (src.name.startswith('mm7_m398') or src.name=='actors.yml'):shutil.copy2(src,dest)
            elif src.is_file():os.link(src,dest)
            else:dest.symlink_to(src)
    assert sha(stage/branch/'mm7_m398.glb')=='c85974ff473a80750573a9eaa01025b4fe4b02209b62a3be28521eefa11402a2'
    saved=yaml.safe_load((P/'work/before_rework/actors_entries.yml').read_text())
    actual=yaml.safe_load((stage/branch/'actors.yml').read_text())['actors']
    assert all(r in actual for r in saved)
    return stage

def capture(label,tier,role):
    dest=P/'work/review2'/label/(tier+'-'+role);dest.mkdir(parents=True,exist_ok=True)
    mid=397+'ABC'.index(tier);speed=[220,250,280][mid-397]*(2 if role=='Sprint' else 1)
    def write(name,data):
        path=dest/name;path.write_text(yaml.safe_dump(data,sort_keys=False));return str(path)
    arena=write('arena.yml',dict(name='A6_'+tier,world='mm7',map='7d05.blv',trace=True,trace_animation=True,seed=73,
        party=dict(position=[3600,4250,1],yaw_degrees=180,invulnerable=True),
        events=[dict(at=.03,party_walk=dict(to=[3600+speed*3.5,4250,1],seconds=3.5))],
        monsters=[dict(monster_id=mid,position=[3000,4250,1],yaw_degrees=0,hostile=True)]))
    duration=3.0
    camera=write('camera.yml',dict(format_version=1,kind='openyamm_cinematics',cinematics={'pass':dict(letterbox=False,shots=[
        dict(duration=duration+.6,easing='linear',keys=[dict(at=t,position=[3050+speed*t,3670,145],look_at=[3050+speed*t,4250,92],fov=40) for t in (0,duration+.6)])])}))
    movie=dest/'pass.mp4'
    commands=['arena load '+arena,'arena overlay off','render hud off','cinematic load '+camera]
    if role=='Jog':commands+=['projectile cast 35 nearest 12 1']
    commands+=['video start '+str(movie)+' 30','cinematic play pass']
    tour=write('tour.yml',dict(output_dir=str(dest),exit=True,steps=[dict(expect='gameplay'),dict(console=commands),dict(wait=duration),dict(console='video stop'),dict(wait=.6)]))
    stage=shipping_stage() if label=='shipping' else P/'work/stage'
    source=P/'work/before_rework' if label=='shipping' else P/'export'
    binding=P/'work/before_rework/actors_entries.yml' if label=='shipping' else P/'actors_entries.yml'
    mounts=sorted((stage/'worlds/mm7/models').glob('mm7_m398*.glb'))
    trace=dest/'opens.txt'
    cmd=['strace','-f','-qq','-s','400','-e','trace=openat,openat2','-o',str(trace)]
    for f in mounts:cmd+=['-P',str(stage/'worlds/mm7/models'/f.name)]
    instrument=label!='pilot'
    if instrument:cmd=[]
    cmd += [str(ROOT/'tools/run_game.sh'),'--isolated','a6-sole','--assets',str(stage),'--world','mm7','--map','7d05.blv','--warmup','0','--seconds','90',
            '--set','video.resolution=960x540','--set','debug.time_scale=1','--set','debug.actor_models=true','--set','debug.menu_input_tour_path='+tour]
    if instrument:cmd+=['--binary',str(P/'scripts/game_pose_launcher.sh')]
    with (dest/'wrapper.log').open('w') as stream: subprocess.run(cmd,stdout=stream,stderr=subprocess.STDOUT,check=True,env={**os.environ,'A6_CAPTURE_DIR':str(dest),'DEBUGINFOD_URLS':''})
    record=Path((dest/'wrapper.log').read_text().split('Run record: ')[-1].strip());run=json.loads(record.read_text())
    assert run['status']=='completed'
    for name in ['ai_trace.log','game.log']:
        (dest/name).write_bytes((record.parent/name).read_bytes())
    if instrument:
        actor=json.loads((dest/'process.json').read_text());pid=actor['pid']
        assert Path(actor['binary']).samefile(ROOT/'build/game/openyamm')
        assert len((dest/'engine-poses.csv').read_text().splitlines())>50
    else:
        lines=trace.read_text().splitlines();pid=str(run['pid'])
        for f in mounts:
            assert any(line.startswith(pid+' ') and '/work/stage/worlds/mm7/models/'+f.name+'"' in line and re.search(r'= \d+$',line) for line in lines),f.name
    assert movie.exists() and movie.stat().st_size>10000
    (dest/'receipt.json').write_text(json.dumps(dict(record=str(record.relative_to(P)),pid=pid,stage=str(stage.relative_to(P)),binary_sha256=sha(ROOT/'build/game/openyamm'),body=sha(source/'mm7_m398.glb'),
        rows=sha(binding),cooked={f.name:sha(stage/'worlds/mm7/models'/f.name) for f in mounts},video_sha256=sha(movie)),indent=2))
if __name__=='__main__':capture(*sys.argv[1:])
