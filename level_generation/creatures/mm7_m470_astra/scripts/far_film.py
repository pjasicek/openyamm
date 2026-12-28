"""Both sides of every switch in the game: far_film.py <glb> <tag> <day|dungeon> [--poses a,b] [--levels 1,2,3] [--shadow]. Private game copy only, nothing installed.
One-pose clips are added to a test copy of the model, each pose sits on a monster row of the test mount, time stands still, `render lod` picks the level. Pictures -> work/reduce/film/<tag>/shots."""
import argparse,json,math,os,re,shutil,subprocess,sys
from pathlib import Path
import numpy as np,yaml
sys.path.insert(0,str(Path(__file__).resolve().parent)); from glblib import Glb
P=Path(__file__).resolve().parents[1]; R=P.parents[2]; PRIV=P/'work/claude/private_game'; M='worlds/mm7/models'; UNIT=114.5; FOCAL=450*math.sqrt(3)
a=argparse.ArgumentParser(); a.add_argument('glb'); a.add_argument('tag'); a.add_argument('place',choices=['day','dungeon']); a.add_argument('--poses'); a.add_argument('--levels',default='1,2,3'); a.add_argument('--views'); a.add_argument('--shadow',action='store_true'); a=a.parse_args()
POSE=dict(stand=('Standing',0),walk=('Walking',.27),run=('Running',.2),raise_=('Attack',.47),strike=('Attack',.77),fall=('Death',.6),dead=('Dead',0)); poses=a.poses.split(',') if a.poses else (list(POSE) if a.place=='day' else ['stand','walk','raise_','dead'])
SPOT=dict(day=('7out01.odm',12552.,900.,193.,90.),dungeon=('7d22.blv',3560.,-16039.,-4351.,270.))[a.place]; mp,x0,y0,z0,deg=SPOT; yaw=math.radians(deg); D=P/'work/reduce/film'/a.tag
if D.exists(): D.rename(D.with_name(D.name+'_old%d'%int(D.stat().st_mtime)))
[(D/k/M).mkdir(parents=True) for k in ('source','cooked')]; (D/'shots').mkdir(); g=Glb(a.glb); size={}; mid={}
for k in POSE: c,s=POSE[k]; lo,hi=g.bounds(g.frame(c,s)); size[k]=float(np.linalg.norm(hi-lo))*UNIT; mid[k]=float(hi[1]+lo[1])/2*UNIT
g.freeze({'Fz_'+k:POSE[k] for k in POSE}); g.write(D/'source'/M/'zz_m470.glb')
subprocess.run(['python3','-B',str(R/'tools/cook_models.py'),'--profile','desktop','--source',str(D/'source'),'--output',str(D/'cooked')],check=True,stdout=subprocess.DEVNULL)
live=(P/'work/claude/cand/cooked'/M/'actors.yml').read_text(); parts=re.split(r'(?m)^(?=- descriptor: )',live); at={re.match(r'- descriptor: (.*)\n',p)[1].strip().strip('"\''):i for i,p in enumerate(parts) if p.startswith('- desc')}; ids={}
for l in (R/'assets_dev/engine/data_tables/monster_data.txt').read_text(encoding='latin1').splitlines():
    w=l.split('\t')
    if len(w)>9 and w[0].isdigit(): ids[int(w[0])]=(w[2].strip(),w[9])
base=yaml.safe_load(parts[at[ids[454][0]]])[0]; [base['animation'].pop(k,None) for k in ('look','events')]; base.pop('scale_reference',None)
hosts=[(i,n) for i,(n,fly) in sorted(ids.items()) if n in at and fly=='N' and 199<=i<=460 and i not in (454,455,456)]
need=[(k,'m470_a') for k in poses]+[(k,s) for s in ('m470_b','m470_c') for k in ('stand','walk','raise_','dead') if k in poses]; row={}
for (k,s),(i,n) in zip(need,hosts): parts[at[n]]=yaml.safe_dump([dict(base,descriptor=n,model=f'{M}/zz_m470.glb',skin=s,clips={x:'Fz_'+k for x in base['clips']},animation=dict(base['animation'],run='Fz_'+k,cast='Fz_'+k))],sort_keys=False); row[k,s]=i
(D/'cooked'/M/'actors.yml').write_text(''.join(parts)); assert len(row)==len(need)
AWAY='lua for i=0,400 do evt.SetMapActorPosition(i,-20000,20000,3000) end'; shots=[]; info=[]; reach=dict(day=1e9,dungeon=900.)[a.place]; spot=dict(day=2500.,dungeon=620.)[a.place]; EYE=160
def pose_shot(name,px,k,cmd,l):
    d=FOCAL*size[k]/px+size[k]/2; shown=px
    if d>reach: d=reach; shown=FOCAL*size[k]/(d-size[k]/2)
    s=min(spot,2500.) if a.place=='day' else 520.; tx,ty=x0+math.cos(yaw)*s,y0+math.sin(yaw)*s; dh=math.sqrt(max(d*d-(EYE-mid[k])**2,1)); shots.append(dict(name=name,commands=cmd,position=[round(tx-math.cos(yaw)*dh,2),round(ty-math.sin(yaw)*dh,2),z0],yaw=yaw,pitch=-math.atan2(EYE-mid[k],dh),settle_seconds=.3)); return tx,ty,shown
if a.place=='dungeon':     # nobody can be moved away indoors here: one run per pose, the three colours side by side, only the level changes
    assert len(poses)==1; k=poses[0]; gap=330 if k=='dead' else 175
    for l in map(int,a.levels.split(',')):
        px={1:550,2:220,3:88}[l]*(1.5 if k=='dead' else 1)
        for lod in (l-1,l):
            cmd=[f'render lod {lod}']; face=round(deg+180)%360
            if not shots:
                for j,s_ in enumerate(('m470_a','m470_b','m470_c')): sx=x0+math.cos(yaw)*520-math.sin(yaw)*(j-1)*gap; sy=y0+math.sin(yaw)*520+math.cos(yaw)*(j-1)*gap; cmd+=[f'lua local c=evt.SummonMonstersById{{monster={row[k,s_]},count=1,radius=0,x={sx:.0f},y={sy:.0f},z={z0:g},yawDegrees={face},hostile=false}} assert(c==1)','actor immobile last on']
            tx,ty,shown=pose_shot(f'S{l}_{k}_abc_{lod}',px,k,cmd,l); info.append(dict(name=f'S{l}_{k}_abc_{lod}',switch=l,pose=k,skin='abc',view='front',lod=lod,px=shown,want=px))
for l in map(int,a.levels.split(',')) if a.place=='day' else []:
    for k in poses:
        px={1:550,2:220,3:88}[l]*(1.5 if k=='dead' else 1); tx,ty,shown=pose_shot(f'S{l}_{k}_empty',px,k,[AWAY],l)
        for s in ('m470_a','m470_b','m470_c'):
            if (k,s) not in row: continue
            for view in (a.views.split(',') if a.views else (['front','side','back'] if s=='m470_a' else ['front','back'] if k=='stand' else ['front'])):
                for lod in (l-1,l):
                    face=round(deg+180+dict(front=0,side=90,back=180)[view])%360; nm=f'S{l}_{k}_{s[-1]}_{view}_{lod}'
                    pose_shot(nm,px,k,[AWAY,f'render lod {lod}',f'lua local c=evt.SummonMonstersById{{monster={row[k,s]},count=1,radius=0,x={tx:g},y={ty:g},z={z0:g},yawDegrees={face},hostile=false}} assert(c==1)','actor immobile last on'],l); info.append(dict(name=nm,switch=l,pose=k,skin=s,view=view,lod=lod,px=shown,want=px))
shots[0]['commands']=['render hud off','render grass off','render sky off','render water off','render deco_models off','render freeze on',f'render shadows {"on" if a.shadow else "off"}']+shots[0]['commands']; shots[0]['settle_seconds']=4.
for s in shots[1:4]: s['settle_seconds']=2.
tour=D/'tour.yml'; tour.write_text(yaml.safe_dump(dict(output_dir=str(D/'shots'),settle_seconds=.35,exit=True,shots=shots),sort_keys=False)); (D/'info.json').write_text(json.dumps(dict(info=info,sizes=size)))
cmd=['python3','-B',str(PRIV/'run_game.py'),'--binary',str(PRIV/'openyamm'),'--assets',str(PRIV/'assets'),'--settings',str(PRIV/'settings.ini'),f'm470-film-{a.tag}','--world','mm7','--map',mp,'--position',str(x0),str(y0),str(z0),'--yaw-radians',str(yaw),'--pitch-degrees','0','--set','debug.immortal=true','--set',f'debug.screenshot_tour_path={tour}','--warmup','2','--seconds',str(80+int(len(shots)*1.3)),'--set','video.vsync=true','--extra-mount',str(D/'cooked')]+(['--set','video.shadows=true','--set','video.model_shadow_quality=3'] if a.shadow else [])
with (D/'render.log').open('w') as o: r=subprocess.run(cmd,cwd=PRIV,env={**os.environ,'SDL_AUDIODRIVER':'dummy','OPENYAMM_START_MINIMIZED':'1'},stdout=o,stderr=o)
m=re.search(r'^Isolated run: (.+)$',(D/'render.log').read_text(),re.M); n=len(list((D/'shots').glob('*.png')))
if m and (Path(m[1])/'game.log').exists(): shutil.copy2(Path(m[1])/'game.log',D/'game.log'); print('\n'.join(sorted({x[:200] for x in (D/'game.log').read_text(errors='replace').splitlines() if re.search('model load failed|tour shot|refused|assertion|Lua error|Screenshot tour console',x)})[:8]))
print(a.tag,'exit',r.returncode,n,'of',len(shots),'pictures',{k:round(v) for k,v in size.items()})
