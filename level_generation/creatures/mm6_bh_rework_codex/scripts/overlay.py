"""Private PhysFS mount and complete, reviewable binding records."""
from pathlib import Path
import copy, difflib, json, shutil, subprocess
import numpy as np
import yaml
P=Path(__file__).resolve().parents[1]; repo=P.parents[2]
A=repo/'assets_dev'; rel=Path('worlds/mm6/models/mm6_bh.glb')
def put(path,data):
    temp=path.with_name(path.name+'.a15-new')
    temp.write_bytes(data); temp.replace(path)
def world_doc(world):
    original=(A/f'worlds/{world}/models/actors.yml').read_text()
    whole=yaml.safe_load(original)['actors']
    base=(P/f'work/before_rework/{world}_actors.yml').read_text()
    rows=yaml.safe_load(base)
    assert [r for r in whole if r.get('model')==str(rel)]==rows
    if world=='xeen': assert next(r for r in whole if r['descriptor']=='Xeen Eye C')['model'].endswith('/xeen_hyd.glb')
    # Preserve all surrounding comments and the exact installed formatting.
    import re
    def patch(block):
        block=re.sub(r'offset: \[-0.0081, 0.2761, -0.1613\]', 'offset: [-0.002000, 0.325824, 0.075077]',block)
        block=re.sub(r'(?m)^([ ]*)- -0.0081\n\1- 0.2761\n\1- -0.1613',r'\g<1>- -0.002000\n\g<1>- 0.325824\n\g<1>- 0.075077',block)
        return re.sub(r'(?m)^    events:\n', '    events:\n      attack_melee: {impact: 0.421}\n',block)
    staged=patch(base); newrows=yaml.safe_load(staged)
    for r in newrows:
        assert r['animation']['sockets']['head']['offset']==[-.002,.325824,.075077]
    out=P/'integration'; (out/f'{world}_actors.yml').write_text(staged)
    for r,n in zip(rows,newrows):
        good=copy.deepcopy(r); good['animation']['sockets']['head']['offset']=[-.002,.325824,.075077]
        good['animation']['events']['attack_melee']={'impact':.421}
        assert good==n
    pattern=r'(?ms)^- descriptor: (?:'+'|'.join(re.escape(r['descriptor']) for r in rows)+r')\n.*?(?=^- descriptor: |\Z)'
    modified,count=re.subn(pattern,lambda m:patch(m.group()),original); assert count==len(rows)
    assert [r for r in yaml.safe_load(modified)['actors'] if r.get('model')==str(rel)]==newrows
    name=f'assets_dev/worlds/{world}/models/actors.yml'
    (out/f'{world}.patch').write_text(''.join(difflib.unified_diff(original.splitlines(True),modified.splitlines(True),'a/'+name,'b/'+name)))
    return modified.encode()
bindings={w:world_doc(w) for w in ('mm6','xeen')}
source=P/'work/cook_source'; (source/rel.parent).mkdir(exist_ok=True,parents=True)
put(source/rel,(P/'export/mm6_bh.glb').read_bytes())
subprocess.run(['python3',str(repo/'tools/cook_models.py'),'--source',str(source),'--output',str(P/'work/cooked'),'--profile','desktop','--only',str(rel)],check=True)
for version in ('after','before'):
    root=P/'work/roots'/version; root.parent.mkdir(parents=True,exist_ok=True)
    if not root.exists():
        temp=root.with_name(version+'.new')
        subprocess.run(['cp','-al',str(A),str(temp)],check=True); temp.rename(root)
    cooked=P/'work/cooked'/rel.parent if version=='after' else P/'work/before_rework/runtime'
    for f in [cooked/'mm6_bh.glb',*sorted((cooked/'textures').glob('*.oytex'))]:
        put(root/rel.parent/f.relative_to(cooked),f.read_bytes())
    if version=='after':
        for w,data in bindings.items(): put(root/f'worlds/{w}/models/actors.yml',data)
    print(root,flush=True)
