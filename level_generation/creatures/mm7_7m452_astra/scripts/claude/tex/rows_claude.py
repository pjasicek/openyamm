"""rows.py of the Claude round: head turn 30/15 added. Join both actor lists to native IDs and the sprite palette table. No asset writes."""
import yaml,json,re,difflib,hashlib
import numpy as np
from pathlib import Path
from PIL import Image
P=Path(__file__).resolve().parents[3]
R=P.parents[2]
E=R/'assets_dev/engine'
O=P/'work/tex'
A=E/'rendering'
sources=json.loads((P.parent/'mm7_7m452/sources.json').read_text())
def original(info):
    p=(R/'assets_legacy/sprites_mm7_monsters_20261021' if info['path'].endswith('.bmp') else R)/info['path']
    assert hashlib.sha256(p.read_bytes()).hexdigest()==info['sha256']
    return p
def palette(n):
    p=original(sources['palette_sources'][str(n)])
    return np.frombuffer(p.read_bytes()[:768],np.uint8).reshape(256,3)
def bitmap(view=0):
    return np.array(Image.open(original(sources['sources'][f'7m452sa{view}'])))
def sprite(n,view=0):
    a=bitmap(view)
    return Image.fromarray(np.dstack([palette(n)[a],(a!=0).astype('u1')*255])).crop(Image.fromarray(a).getbbox())
def bindings(baa=False):
    d=E/'layers/rise_of_baa' if baa else E/'data_tables'
    file=(d if baa else R/'assets_dev/worlds/mm7/models')/'actors.yml'
    text=file.read_text()
    rows=yaml.load(text,Loader=yaml.CSafeLoader)['actors']
    descriptors={q[1]:q for q in (s.split('\t') for s in (d/('monster_descriptors.append.txt' if baa else 'monster_descriptors.txt')).read_text(errors='replace').splitlines()) if len(q)>18}
    records=[]
    common=(A/'sprite_frame_data_common.yml').read_text()
    for r in rows:
        if not r['model'].endswith('/mm7_7m452.glb'):continue
        q=descriptors[r['descriptor']]
        frame=q[11]
        local=A/'sprite_frames/monsters'/f'{frame[:-1]}.yml'
        source=local.read_text() if local.exists() else common
        raw=source.split(f'sprite_name: "{frame}"')[1].split('sprite_name:')[0]
        assert '7m452sa' in raw
        pal=int(re.search(r'palette_id: (\d+)',raw)[1])
        records.append(dict(row=int(q[0]),palette=pal,skin=r['skin'],sprite=frame,descriptor=q[1]))
        r['animation'].update(stride_length=1.49,run_stride_length=2.1,events=dict(attack_melee=dict(impact=.8)))
        r['animation']['look'].update(max_yaw_degrees=30,max_pitch_degrees=15)
        r['clips']['attack_melee']='Attack'
        r['attachments'][0]['model']='worlds/mm7/models/mm7_7m452_billhook_astra.glb'
    records.sort(key=lambda q:q['row'])
    assert len(records)==9
    return file,text,rows,records
def patch(baa):
    f,old,rows,meta=bindings(baa)
    def replace(m):
        block=m[0]
        if 'worlds/mm7/models/mm7_7m452.glb' not in block:return block
        if '    events:' not in block:block=block.replace('  clips:', '    events:\n      attack_melee:\n        impact: 0.8\n  clips:')
        block=block.replace('impact: 0.29','impact: 0.8').replace('stride_length: 1.957','stride_length: 1.49').replace('run_stride_length: 1.7791','run_stride_length: 2.1')
        block=block.replace('max_yaw_degrees: 45','max_yaw_degrees: 30').replace('max_pitch_degrees: 25','max_pitch_degrees: 15').replace('7m452_billhook.glb','7m452_billhook_astra.glb')
        return re.sub('attack_melee: (Standing|Jog)','attack_melee: Attack',block)
    new=re.sub(r'^- descriptor: .*?(?=^- descriptor: |\Z)',replace,old,flags=re.M|re.S).replace('on node Sword; no attack.', 'on node Sword, two-handed Attack.')
    actual=yaml.load(new,Loader=yaml.CSafeLoader)['actors']
    assert actual==rows,[a for a,b in zip(actual,rows) if a!=b][:1]
    src=yaml.load(old,Loader=yaml.CSafeLoader)['actors']
    assert sum(a!=b for a,b in zip(actual,src))==9
    path=str(f.relative_to(R))
    (P/'work'/('baa.yml' if baa else 'actors.yml')).write_text(new)
    return ''.join(difflib.unified_diff(old.splitlines(True),new.splitlines(True),'a/'+path,'b/'+path)),meta
if __name__=='__main__':
    a,normal=patch(False)
    b,rise=patch(True)
    for t in (normal,rise):
        print(*t,sep='\n')
        assert [x['palette'] for x in t]==[453,454,455,393,493,494,495,497,498]
    assert [x['row'] for x in normal]==list(range(439,448))
    assert [(x['palette'],x['skin']) for x in normal]==[(x['palette'],x['skin']) for x in rise]
    (P/'ready/actors_rows.patch').write_text(a+b)
    (O/'rows.json').write_text(json.dumps(normal+rise,indent=2))
