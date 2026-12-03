"""Install a private desktop cook and the four handoff rows using replacement of private entries."""
from common import *
import os, shutil, subprocess, yaml, hashlib
rel=Path('worlds/mm8/models/mm8_wolf.glb')
def put(src,dest):
    dest.parent.mkdir(parents=True,exist_ok=True)
    temp=dest.with_name(dest.name+'.a17')
    shutil.copyfile(src,temp); os.replace(temp,dest)
def stage(side):
    live=REPO/'assets_dev';root=P/'work/roots'/side;root.parent.mkdir(exist_ok=True)
    if not root.exists():subprocess.run(['cp','-al',live,root],check=True)
    for world in ('mm8','xeen'):
        f=f'{world}-actors.yml'; ref=OLD.parent/f; selected=yaml.safe_load(ref.read_text())
        binding=Path('worlds')/world/'models/actors.yml';data=yaml.safe_load((live/binding).read_text())
        assert [r for r in data['actors'] if r.get('model')==str(rel)]==selected
        if world=='xeen':assert [r['model'] for r in data['actors'] if r['descriptor']=='Xeen Wolf B']==['worlds/xeen/models/xeen_saber.glb']
        shutil.copyfile(ref,P/'integration'/f)
        # Exact rows are retained. The whole private manifest is an independent byte-exact copy.
        put(live/binding,root/binding)
        assert not os.path.samefile(live/binding,root/binding)
    if side=='before':put(OLD.parent/'runtime/mm8_wolf.glb',root/rel)
    else:
        source=P/'work/cook-source';cooked=P/'work/cooked';put(OUT,source/rel)
        subprocess.run([sys.executable,REPO/'tools/cook_models.py','--profile','desktop','--source',source,
                       '--output',cooked,'--only',str(rel)],check=True)
        for f in (cooked/rel.parent).rglob('*'):
            if f.is_file():put(f,root/f.relative_to(cooked))
    model=Glb(root/rel);sourcepath=OLD if side=='before' else OUT
    assert model.json['asset']['extras']['openyamm_cooked']['source_sha256']==hashlib.sha256(sourcepath.read_bytes()).hexdigest()
    assert all((root/rel.parent/i['uri']).is_file() for i in model.json['images'])
    save(P/'review'/side/'cook.json',dict(asset=model.json['asset'],textures=[i['uri'] for i in model.json['images']],
         staged_sha256=hashlib.sha256((root/rel).read_bytes()).hexdigest()))
if __name__=='__main__':stage(sys.argv[1])
