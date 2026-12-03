"""Cross-check native animation groups, the nine bindings, Xeen stock rows and the actual rendered desktop cooks."""
from pathlib import Path
import csv,hashlib,json
import yaml
P=Path(__file__).resolve().parents[1];repo=P.parents[2]
world=repo/'assets_dev/worlds'
fragment=yaml.safe_load((P/'export/actors.fragment.yml').read_text())
native=repo/'assets_dev/engine/data_tables/monster_descriptors.txt'
aliases=[];table=native.read_text().splitlines()
for idx,a in enumerate(fragment,322):
    lineno,line=next((i,line) for i,line in enumerate(table,1) if line.startswith(str(idx)+'\t'));cells=line.split('\t')
    assert a['descriptor']==cells[1] and cells[12]==cells[13]==cells[14]
    aliases.append(dict(id=idx,descriptor=cells[1],native_walk_attack_shoot=cells[12],skin=a['skin'],file_line=lineno))
direct=[]
for file in sorted(world.glob('*/models/actors.yml')):
    for a in yaml.safe_load(file.read_text())['actors']:
        if a.get('model')=='worlds/mm7/models/mm7_m302.glb':direct.append([file.parts[-3],a['descriptor']])
assert sorted(direct)==sorted([['mm7',a['descriptor']] for a in fragment])
towns=(world/'xeen/source/towns/villagers.yml')
town=next(t for t in yaml.safe_load(towns.read_text())['settlements'] if t['name']=="Bosco's Hall")
palette=[r['row'] for r in town['palette']];assert set((322,325,328))<=set(palette)
scene=world/'xeen/maps/xeen_dd25.scene.yml'
def dictionaries(value):
    if isinstance(value,dict):
        yield value
        for v in value.values():yield from dictionaries(v)
    elif isinstance(value,list):
        for v in value:yield from dictionaries(v)
stock=[dict(id=e['monster_info_id'],actor_index=e['actor_index'],position=e['position']) for e in dictionaries(yaml.safe_load(scene.read_text())) if e.get('monster_info_id') in (322,325,328)]
assert {e['id'] for e in stock}=={322,325}
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
roots={}
for version in ('original','v1','candidate'):
    pair=[]
    for w in ('mm7','xeen','distance'):
        folder=P/'review/game'/version/w;receipt=json.loads((folder/'receipt.json').read_text())
        assert all(receipt['engine_open'].values()) and receipt['desktop']==receipt['rendered']
        for f,digest in receipt['rendered'].items():
            assert sha(Path(receipt['root'])/'worlds/mm7/models'/f)==digest
            assert sha(P/'work/private'/version/'cooked/worlds/mm7/models'/f)==digest
            if version=='candidate':assert sha(P/'export'/f)==receipt['source'][f]
        assert all(sha(folder/f)==h for f,h in receipt['shots'].items())
        pair.append(receipt)
    assert all(r['source']==pair[0]['source'] and r['desktop']==pair[0]['desktop'] for r in pair)
    roots[version]=dict(source=pair[0]['source'],desktop_and_rendered=pair[0]['desktop'])
assert roots['original']['desktop_and_rendered']['mm7_m302.glb']==sha(P/'work/before_rework/runtime/mm7_m302.glb')
(P/'review/contracts.json').write_text(json.dumps(dict(native=aliases,direct=direct,xeen_palette=palette,
   xeen_stock=stock,desktop_roots=roots),indent=2)+'\n')
