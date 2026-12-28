"""shoot.py <run> [side]: isolated game, three zombies cough, pictures every 0.07 s"""
import sys,os,subprocess,yaml,math
R='/home/pjasicek/github/OpenYAMM'; W=R+'/level_generation/creatures/mm7_m438_astra/work/spit'; run=sys.argv[1]; o=W+'/'+run; os.makedirs(o,exist_ok=True)
[os.remove(o+'/'+f) for f in os.listdir(o) if f.endswith('.png')]
x0,y0,z0=12552,900,193; side='side' in sys.argv; live='live' in sys.argv
st=[{'wait':2},{'console':'render hud off'},{'key':'`'},{'wait':.25}]
for k,m in enumerate((427,428,429)):
    st+=[{'text':f'lua local c=evt.SummonMonstersById{{monster={m},count=1,radius=0,x={x0+(k-1)*95},y={y0+(190 if not "far" in sys.argv else 600)},z={z0},yawDegrees={(200 if side else 270)},hostile=false}} assert(c==1)'},{'key':'Return'},{'wait':.2},{'text':'actor immobile last on'},{'key':'Return'},{'wait':.2}]
st+=[{'text':'lua for i=0,600 do evt.PlayActorClip(i,"fidget",true) end'},{'key':'Return'},{'key':'`'},{'wait':.3}]
for k in range(26): st+=[{'capture':f'c_{k:02d}'},{'wait':.03}]
t=o+'/tour.yml'; yaml.safe_dump(dict(output_dir=o,exit=True,steps=st),open(t,'w'),sort_keys=False)
c=[R+'/tools/heavy.sh','6',R+'/tools/run_game.sh','--isolated','leadf-spit-'+run,'--world','mm7','--map','7out01.odm','--position',str(x0),str(y0),str(z0),'--yaw-radians',str(math.pi/2),'--pitch-degrees','-9','--set','debug.immortal=true','--set','debug.menu_input_tour_path='+t,'--warmup','2','--seconds','60','--set','video.vsync=true']
if not live: c+=['--extra-mount',W+('/loop' if 'loop' in sys.argv else '/mount')]
r=subprocess.run(c,cwd=R,env={**os.environ,'SDL_AUDIODRIVER':'dummy'},stdout=open(o+'/log','w'),stderr=subprocess.STDOUT); print('exit',r.returncode,len([f for f in os.listdir(o) if f.endswith('.png')]))
