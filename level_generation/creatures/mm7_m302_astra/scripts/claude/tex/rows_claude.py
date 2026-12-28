"""Generate review diffs only, preserving every field outside the dwarf bindings."""
import sys; from pathlib import Path; sys.path.insert(0, str(Path(__file__).resolve().parents[2])); from common import *; model = P/'ready/mm7_m302.glb'; club = P/'ready/mm7_m302_club.glb'
from palettes import looks,swatches,base,descriptors,engine
import re,difflib,hashlib,yaml
out=P/'ready'
out.mkdir(exist_ok=True)
g=G('',model)
clips={a['name'] for a in g.j['animations']}
patch=[]
for layer,file in [('mm7','worlds/mm7/models/actors.yml'),('rise_of_baa','engine/layers/rise_of_baa/actors.yml')]:
    path='assets_dev/'+file
    raw=(repo/path).read_text()
    original=raw.splitlines(True)
    rows=[]
    def change(m):
        block=m.group()
        if 'model: worlds/mm7/models/mm7_m302.glb' not in block:return block
        assert 'stride_length: 1.22' in block and 'run_stride_length: 1.7295' in block
        block=re.sub(r'(?<!run_)stride_length: 1\.22\b','stride_length: 1.0354',block).replace('run_stride_length: 1.7295','run_stride_length: 1.6052')
        block=re.sub('max_pitch_degrees: 25','max_pitch_degrees: 15',block).replace('max_yaw_degrees: 45','max_yaw_degrees: 30')
        block=re.sub(r'    events:\n      attack_melee:\n        impact: [\d.]+\n','',block)
        block=block.replace('  clips:', '    events:\n      attack_melee:\n        impact: 0.667\n  clips:')
        block=re.sub('    attack_melee: (Standing|Jog)','    attack_melee: Attack',block)
        rows.append(block.split('\n#')[0].rstrip())
        return block
    new=re.sub(r'^- descriptor:.*?(?=^- descriptor:|\Z)',change,raw,flags=re.M|re.S)
    new=re.sub(r'(club attachment on node Sword\.) Peasant: no attack clip.*',r'\1 Step and overhead club strike.',new)
    assert len(rows)==9
    private=W/'cand/cooked'/file
    private.parent.mkdir(parents=True,exist_ok=True)
    assert not private.exists() or private.stat().st_nlink==1
    private.write_text(new)
    data='actors:\n'+'\n'.join(rows)+'\n'
    actors=yaml.safe_load(data)['actors']
    assert [a['skin'] for a in actors]==looks
    table=base if layer=='mm7' else descriptors(engine/'layers/rise_of_baa/monster_descriptors.append.txt')
    by_name={name:(number,sprite) for number,(name,sprite) in table.items()}
    for mid,(actor,pid) in enumerate(zip(actors,swatches),322):
        number,sprite=by_name[actor['descriptor']]
        assert sprite==base[mid][1]
        print(layer,number,actor['skin'],sprite,'palette',pid)
    for a in actors:
        anim=a['animation']
        assert set(a['clips'].values())|{anim['cast'],anim['run']}==clips
        assert a['clips']['attack_melee']=='Attack' and anim['events']['attack_melee']['impact']==.667
        assert anim['stride_length']==1.0354 and anim['run_stride_length']==1.6052
        assert anim['look']['max_pitch_degrees']==15 and anim['look']['max_yaw_degrees']==30
        assert all(x in g.name for x in [anim['upper_body_root'],*anim['look']['nodes'],a['attachments'][0]['node']])
    (out/(layer+'.rows.yml')).write_text(data)
    patch.extend(difflib.unified_diff(original,new.splitlines(True),'a/'+path,'b/'+path))
    print(layer,len(actors),'all clip names and nodes checked')
(out/'actors_rows.patch').write_text(''.join(patch))
for p in (model,club,out/'actors_rows.patch'):
    print(hashlib.sha256(p.read_bytes()).hexdigest(),p)
