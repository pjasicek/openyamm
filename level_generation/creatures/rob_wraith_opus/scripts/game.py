"""game.py <run> [--fight|--corpse]: the painted near model in the private game copy (work/private_game, candidate from work/cand/cooked), isolated, minimized, silent.
run day* = Emerald Island, dungeon* = the dungeon of scripts/ingame.py. Default: the wraiths A, B, C stand still; pictures from the front, from both quarters and from behind (there are no sprites of these monsters in the game).
Pictures: review/game/<run>/. Start it through opus_wave/leadf_heavy.sh rob_wraith 6 with LOCAL=1."""
import math,os,re,subprocess,sys
from pathlib import Path
import yaml
P=Path(__file__).resolve().parents[1];R=P.parents[2];run=sys.argv[1];o=P/'review/game'/run;o.mkdir(parents=True,exist_ok=True);G=P/'work/private_game'
mp,x0,y0,z0,deg=('7d29.blv',-5169.,-2600.,0.,90.) if run.startswith('dungeon') else ('7out01.odm',12552.,900.,193.,90.);yaw=math.radians(deg);ids=(14113,14114,14115)
ID=next((int(a[5:]) for a in sys.argv if a.startswith('--id=')),14113)   # the look for --fight and --lod=
at=lambda d,s=0.:(round(x0+math.cos(yaw)*d-math.sin(yaw)*s),round(y0+math.sin(yaw)*d+math.cos(yaw)*s))
C=520;spawn=['render hud off']
if '--fight' in sys.argv:
    x,y=at(560);st=[{'wait':4},{'console':'render hud off'},{'wait':.3},{'console':f'actor spawn {ID} 1 {x} {y} {z0:g} friendly'},{'wait':1.},{'console':'actor damage last 99999'},{'wait':.05}]
    for k in range(12):st+=[{'capture':f'death_{k+1:02d}'},{'wait':.08}]
    for i,s in zip(ids,(-200,0,200)):
        x,y=at(700,s);st+=[{'console':f'actor spawn {i} 1 {x} {y} {z0:g}'},{'wait':.2}]
    for k in range(12):st+=[{'capture':f'approach_{k+1:02d}'},{'wait':.12}]
    st+=[{'wait':1.}]
    for k in range(14):st+=[{'capture':f'fight_{k+1:02d}'},{'wait':.18}]
    data,key=dict(output_dir=str(o),exit=True,steps=st),'debug.menu_input_tour_path';n=38
elif '--corpse' in sys.argv:
    st=[{'wait':4},{'console':'render hud off'},{'wait':.3}]
    for i,s in zip(ids,(-190,0,190)) if '--one' not in sys.argv else ((ID,0),):
        x,y=at(620,s);st+=[{'console':f'actor spawn {i} 1 {x} {y} {z0:g} friendly'},{'wait':.15},{'console':'actor damage last 99999'},{'wait':.05}]
    for k in range(6):st+=[{'capture':f'fall_{k+1:02d}'},{'wait':.1}]
    st+=[{'wait':1.5},{'capture':'corpse'}];data,key=dict(output_dir=str(o),exit=True,steps=st),'debug.menu_input_tour_path';n=7
elif any(a.startswith('--lod=') for a in sys.argv):   # one level forced, at the sizes where the levels change: 450, 200 and 80 pixels
    LOD=next(a[6:] for a in sys.argv if a.startswith('--lod='));x,y=at(C);shots=[]
    spawn+=[f'lua local c=evt.SummonMonstersById{{monster={ID},count=1,radius=0,x={x},y={y},z={z0},yawDegrees={round((deg+180)%360)},hostile=false}} assert(c==1)','actor immobile last on']
    for nme,az,d in (('near',30,360),('near_back',200,360),('mid',30,820),('mid_back',200,820),('small',30,2000),('small_back',200,2000)):
        a=math.radians(az);X_,Y_=at(C-d*math.cos(a),d*math.sin(a));shots.append(dict(name=nme,commands=[] if shots else spawn,position=[X_,Y_,z0],yaw=yaw-a,pitch=-.05 if d<500 else -.02,settle_seconds=1.2 if shots else 3.))
    data,key=dict(output_dir=str(o),settle_seconds=1.5,exit=True,shots=shots),'debug.screenshot_tour_path';n=len(shots)
else:
    ONLY=next((a[7:] for a in sys.argv if a.startswith('--only=')),'abc')
    for i,s in [(i,s) for t,i,s in zip('abc',ids,(-150,0,150)) if t in ONLY]:
        x,y=at(C,s);spawn+=[f'lua local c=evt.SummonMonstersById{{monster={i},count=1,radius=0,x={x},y={y},z={z0},yawDegrees={round((deg+180)%360)},hostile=false}} assert(c==1)','actor immobile last on']
    shots=[]
    def cam(name,az,dist,side=0,pitch=-.05):
        a=math.radians(az);x,y=at(C-dist*math.cos(a),side+dist*math.sin(a));shots.append(dict(name=name,commands=[] if shots else spawn,position=[x,y,z0],yaw=yaw-a,pitch=pitch,settle_seconds=3. if not shots else 1.2))
    LV=next((a[8:] for a in sys.argv if a.startswith('--level=')),None)      # all three with one level forced, close and at the distance where the game uses it
    if LV:
        LOD=LV;D_={'0':520,'1':700,'2':1300,'3':2400}[LV]
        for v,az,d in (('front',0,330),('behind',180,330),('real',0,D_)):cam(v,az,d)
    else:
        for v,az,d in (('front',0,330),('quarter',35,330),('behind',180,330),('back34',145,330),('far',0,520)):cam(v,az,d)
    if '--heads' in sys.argv:
        for t,sd in [(t,s) for t,s in zip('abc',(-150,0,150)) if t in ONLY]:cam(t+'_head',0,120,sd,0.);cam(t+'_head34',38,120,sd,0.);cam(t+'_back',180,150,sd,0.)
    data,key=dict(output_dir=str(o),settle_seconds=1.5,exit=True,shots=shots),'debug.screenshot_tour_path';n=len(shots)
t=o/'tour.yml';t.write_text(yaml.safe_dump(data,sort_keys=False))
cmd=['python3','-B',str(G/'run_game.py'),'--binary',str(G/'openyamm'),'--assets',str(G/'assets'),'--settings',str(G/'settings.ini'),f'rob_wraith-{run}','--ruleset','mmerge:rise_of_baa','--world','mm7','--map',mp,'--position',*map(str,at((430 if '--one' in sys.argv else 330) if '--corpse' in sys.argv else 0)),str(z0),'--yaw-radians',str(yaw),'--pitch-degrees','-14' if '--fight' in sys.argv else ('-42' if '--one' in sys.argv else '-32') if '--corpse' in sys.argv else '0','--set','debug.immortal=true','--set',f'{key}={t}','--warmup','2','--seconds','90','--set','video.vsync=true','--set',f'debug.model_lod={globals().get("LOD",0)}','--set','video.keep_corpses=true']+([] if '--old' in sys.argv else ['--extra-mount',str(P/'work/cand/cooked')])      # --old: the installed model
with (o/'render.log').open('w') as f:r=subprocess.run(cmd,cwd=R,env={**os.environ,'SDL_AUDIODRIVER':'dummy'},stdout=f,stderr=f)
m=re.search(r'^Isolated run: (.+)$',(o/'render.log').read_text(),re.M)
if m and (Path(m[1])/'game.log').exists():
    for l in (Path(m[1])/'game.log').read_text(errors='replace').splitlines():
        if re.search(r'tour console|model.*(refus|fail|error)|\berror\b|sprites',l,re.I):print(l[:220])
new=[p for p in o.glob('*.png') if p.stat().st_mtime>t.stat().st_mtime];print('exit',r.returncode,len(new),'of',n,'pictures in',o);sys.exit(r.returncode or len(new)!=n)
