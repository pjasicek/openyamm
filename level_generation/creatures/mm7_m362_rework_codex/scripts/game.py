"""Photograph each stock skin in the actual game at the same three camera marks."""
from common import *
import subprocess,os,json,yaml
revision,place=sys.argv[1:3]
if place=='in' and len(sys.argv)==3:
    for family in (367,370,373):
        subprocess.run([sys.executable,__file__,revision,place,str(family)],check=True)
    sys.exit(0)
family=int(sys.argv[3]) if len(sys.argv)>3 else None
suffix=f'-{family}' if family is not None else ''
if revision=='candidate':
    subprocess.run(['sha256sum','-c','review/gates/dense-source.sha256'],cwd=P,check=True)
    assert 'REFUSED Peasant Human2' not in (P/'review/gates/validator.log').read_text(), 'Candidate validation pending'
base=P/'review/game'/revision/place
base.mkdir(parents=True,exist_ok=True)
root=P/'work'/('runtime_root' if revision=='candidate' else 'before_root')
if revision=='before' and not root.exists():
    import shutil
    subprocess.run(['cp','-al',P/'work/runtime_root',root],check=True)
    for src,dst in [(P/'work/before_rework/runtime/mm7_m362.glb',root/'worlds/mm7/models/mm7_m362.glb'),
                    (ROOT/'assets_dev/worlds/mm7/models/actors.yml',root/'worlds/mm7/models/actors.yml')]:
        tmp=dst.with_suffix('.private-tmp');shutil.copyfile(src,tmp);os.replace(tmp,dst)
if place=='out':
    mapfile='7out01.odm';camera=[15696,7460,96];yaw=np.pi/2
    spots=[[15563,7860,96],[15696,7860,96],[15829,7860,96]]
else:
    mapfile='7d28.blv';camera=[752,2229,1];yaw=np.pi
    spots=[[362,2097,1],[362,2229,1],[362,2361,1]]
steps=[dict(wait=.25),dict(console='render hud off'),dict(console='render lod 0')]
if place=='out':
    # This map has roaming villagers. Park the stock population before placing the family at its camera marks.
    steps.append(dict(console='lua for i=0,399 do if (evt.GetMapActorMonsterId(i) or 0)>0 then evt.SetMapActorPosition(i,-12000,-12000+4*i,128) evt.SetMonsterBit(i,65536,true) end end'))
if place=='in':
    steps.extend([dict(console='actor kill 12000'),dict(console='lua for i=0,399 do if (evt.GetMapActorMonsterId(i) or 0)>0 then evt.SetMonsterBit(i,65536,true) end end'),dict(console='lua evt.ApplyPartyBuff([[TorchLight]],3600)')])
rows=yaml.safe_load((P/('integration/mm7_actors.yml' if revision=='candidate' else 'work/before_rework/actors_entries.yml')).read_text())
for first in ([family] if family is not None else [367,370,373]):
    def each(cmd):
        return f'lua local seen={{}} for i=399,0,-1 do local n=evt.GetMapActorMonsterId(i) if n and n>={first} and n<={first+2} and not seen[n] then seen[n]=true {cmd} end end assert(seen[{first}] and seen[{first+1}] and seen[{first+2}])'
    for k,pos in enumerate(spots):
        n=first+k
        steps.extend([dict(console=f'actor spawn {n} 1 '+ ' '.join(map(str,pos))+' friendly'),dict(console='actor immobile last on'),
            dict(console=f'lua for i=399,0,-1 do if evt.GetMapActorMonsterId(i)=={n} then evt.SetMapActorPosition(i,{pos[0]},{pos[1]},{pos[2]}) break end end')])
    for role,delay in [('standing',0),('walking',0),('attack_melee',.14),('attack_ranged',.32),('hit',0)]:
        clip=rows[first-367]['clips'][role]
        assert all(r['clips'][role]==clip for r in rows[first-367:first-364])
        steps.append(dict(console=each(f'assert(not evt.IsMapActorDead(i)) evt.FaceActorTo(i,{camera[0]},{camera[1]},0) evt.PlayActorClip(i,[[{clip}]],true)')))
        if delay: steps.append(dict(wait=delay))
        steps.append(dict(capture=f'{first}_{role}'))
    if revision=='candidate' and place=='out':
        steps.append(dict(console=each('evt.PlayActorClip(i,[[Standing]],true)')))
        for lod in range(4):
            steps.extend([dict(console=f'render lod {lod}'),dict(capture=f'{first}_lod{lod}')])
        steps.append(dict(console='render lod 0'))
    park='evt.SetMapActorPosition(i,1250,1800+n,1)' if place=='in' else 'evt.SetMapActorPosition(i,15500+n,6800,96)'
    steps.append(dict(console=each(park)))
tour=base/f'tour{suffix}.yml';tour.write_text(yaml.safe_dump(dict(output_dir=str(base),exit=True,steps=steps),sort_keys=False))
args=[ROOT/'tools/run_game.sh','--isolated',f'm362-{revision}-{place}{suffix}','--world','mm7','--map',mapfile,'--assets',root,'--position',*map(str,camera),'--yaw-radians',str(yaw),'--pitch-degrees','-1','--set','debug.actor_models=true','--set','debug.immortal=true','--set','gameplay.enemy_health_bars=off','--set','debug.menu_input_tour_path='+str(tour),'--warmup','2','--seconds','130']
with (base/f'launch{suffix}.log').open('w') as log:
    subprocess.run(args,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,check=True)
run=Path((base/f'launch{suffix}.log').read_text().split('Isolated run: ')[1].splitlines()[0])
assert run.is_relative_to(P)
log=(run/'game.log').read_text()
assert 'Lua failed' not in log and log.count('Menu tour: saved screenshot:')==sum('capture' in x for x in steps), str(run)
for step in steps:
    if 'capture' in step: assert (base/(step['capture']+'.png')).stat().st_size>10000
(base/f'run{suffix}.json').write_bytes((run/'run.json').read_bytes())
(base/f'captures{suffix}.log').write_text('\n'.join(l for l in log.splitlines() if 'Menu tour:' in l or 'lua failed' in l.lower())+'\n')
