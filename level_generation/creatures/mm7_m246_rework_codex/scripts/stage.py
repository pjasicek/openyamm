"""Private desktop cook plus replace-only model overlays, independent of the installed asset inodes."""
from common import *
import os,subprocess,shutil,yaml,hashlib
side=sys.argv[1]
stage=ROOT/'work/stage'
rel=Path('worlds/mm7/models')
live=REPO/'assets_dev'
root=stage/'roots-mounted'/side
def put(source,target):
    target.parent.mkdir(parents=True,exist_ok=True)
    temp=target.with_name(target.name+'.a12tmp')
    shutil.copyfile(source,temp);os.replace(temp,target)
# PhysFS refuses symlink escapes. Mount each private root from regular files using the pilots' hard-link snapshot.
if not root.exists():
    root.parent.mkdir(parents=True,exist_ok=True)
    subprocess.run(['cp','-al',live,root],check=True)
selected=yaml.safe_load((ROOT/'integration/mm7-actors.yml').read_text())
installed=yaml.safe_load((live/rel/'actors.yml').read_text())['actors']
assert selected==[a for a in installed if a['model']==str(rel/BODY.name)]==yaml.safe_load((BEFORE/'actors_entries.yml').read_text())
manifest=live/rel/'actors.yml'
data=manifest.read_text()
if side=='candidate':
    # Runtime includes every descendant in the mask. LoMM parents both thighs to its lowest spine joint.
    def branch(f,name):
        rig=gg.Glb(f);ids=[rig.names[name]]
        for i in ids:ids.extend(rig.nodes[i].get('children',[]))
        return {rig.nodes[i]['name'] for i in ids}
    old=branch(BODY,'B_Spine');fitted=branch(EXPORT,'B_Spine1')
    assert old-fitted=={'B_Spine'} and not fitted-old
    assert len(branch(EXPORT,'B_Spine')-old)==8
    for row in selected:
        marker='- descriptor: '+row['descriptor']+'\n'
        start=data.index(marker);end=data.find('\n- descriptor:',start+len(marker))
        if end<0:end=len(data)
        block=data[start:end];assert block.count('upper_body_root: B_Spine\n')==1
        data=data[:start]+block.replace('upper_body_root: B_Spine\n','upper_body_root: B_Spine1\n')+data[end:]
        row['animation']['upper_body_root']='B_Spine1'
    expected={row['descriptor']:row for row in selected}
    assert [expected.get(r['descriptor'],r) for r in installed]==yaml.safe_load(data)['actors']
    (ROOT/'integration/mm7-fit-actors.yml').write_text(yaml.safe_dump(selected,sort_keys=False))
private_manifest=root/rel/'actors.yml'
tmp=private_manifest.with_suffix('.a12tmp')
tmp.write_text(data);os.replace(tmp,private_manifest)
if '--rows-only' in sys.argv:
    receipt=stage/side/'receipt.json';r=json.loads(receipt.read_text())
    r.update(rows=selected,manifest=sha(private_manifest),input_manifest=sha(manifest));save(receipt,r)
    sys.exit(0)
src=stage/side/'source'; cooked=stage/side/'cooked'
for asset in (BODY,SWORD):
    source=EXPORT if asset==BODY and side=='candidate' else asset
    put(source,src/rel/asset.name)
subprocess.run([sys.executable,REPO/'tools/cook_models.py','--profile','desktop','--source',src,'--output',cooked],check=True)
receipt={}
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
for asset in (BODY,SWORD):
    built=cooked/rel/asset.name
    if asset==SWORD or side=='before':
        reference=BEFORE/'runtime'/asset.name
        if sha(built)!=sha(reference):
            print('Using immutable desktop control',asset.name,flush=True)
            built=reference
    put(built,root/rel/asset.name)
    receipt[str(src/rel/asset.name)]=sha(src/rel/asset.name)
    receipt[str(built)]=sha(root/rel/asset.name)
for f in (cooked/rel/'textures').iterdir():
    put(f,root/rel/'textures'/f.name);receipt[str(f)]=sha(f)
save(stage/side/'receipt.json',dict(hashes=receipt,rows=selected,manifest=sha(root/rel/'actors.yml'),input_manifest=sha(manifest)))
