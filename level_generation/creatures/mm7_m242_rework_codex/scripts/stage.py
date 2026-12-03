"""Private cooked export and two read-through asset roots for matched engine captures."""
from common import *
import subprocess,shutil,yaml,os,hashlib
rel=Path('worlds/mm7/models'); body=OUT.name
stage=P/'work/stage';source=stage/'source';cooked=stage/'cooked';live=REPO/'assets_dev'
(source/rel).mkdir(parents=True,exist_ok=True)
shutil.copyfile(OUT,source/rel/body)
subprocess.run([sys.executable,str(REPO/'tools/cook_models.py'),'--source',str(source),'--output',str(cooked),
                '--profile','desktop','--only',str(rel/body)],check=True)
rows=yaml.safe_load((OLD.parent/'mm7_actors.yml').read_text())
assert [r for r in yaml.safe_load((live/rel/'actors.yml').read_text())['actors'] if r.get('model')==str(rel/body)]==rows
for version,override in [('before',OLD.parent/'runtime'/body),('candidate',cooked/rel/body)]:
    dst=stage/'roots'/version
    files={rel/body:override}
    if version=='candidate':
        files.update({rel/'textures'/t.name:t for t in (cooked/rel/'textures').iterdir()})
    dirs={Path('.')}
    for file in files:dirs.update(file.parents)
    for d in sorted(dirs,key=lambda d:len(d.parts)):
        target=dst/d
        assert not target.is_symlink()
        target.mkdir(parents=True,exist_ok=True)
        for k in {a.name for a in (live/d).iterdir()}|{a.name for a in files if a.parent==d}:
            sub=d/k
            if sub in dirs:continue
            local=files.get(sub,live/sub);dest=dst/sub
            if local.is_dir():
                if not dest.exists():dest.symlink_to(local)
            elif not dest.exists() or not dest.samefile(local):
                tmp=dest.with_name(k+'.private');tmp.unlink(missing_ok=True)
                os.link(local,tmp);tmp.replace(dest)
    assert (dst/rel/body).samefile(override)
receipt=Glb(cooked/rel/body).json['asset']['extras']['openyamm_cooked']
assert receipt['source_sha256']==hashlib.sha256(OUT.read_bytes()).hexdigest()
save('cook.json',receipt)
