"""Private desktop cook and both read-through mounts; atomic replace of private files only."""
from common import *
import subprocess, yaml
live=REPO/'assets_dev'; stage=ROOT/'work/stage'; rel=Path('worlds/mm7/models')
rows=yaml.safe_load((BEFORE/'actors_entries.yml').read_text())
hits={str(p.relative_to(live)):[r for r in yaml.safe_load(p.read_text())['actors'] if r.get('model')==str(rel/BODY.name)] for p in live.glob('worlds/*/models/actors.yml')}
assert {k:v for k,v in hits.items() if v}=={str(rel/'actors.yml'):rows}
for side,master in [('before',BODY),('after',EXPORT)]:
    src=stage/side/'source';cooked=stage/side/'cooked';root=stage/'roots'/side
    (src/rel).mkdir(parents=True,exist_ok=True)
    file=src/rel/BODY.name
    if not file.exists():file.symlink_to(master)
    subprocess.run([sys.executable,REPO/'tools/cook_models.py','--source',src,'--output',cooked,'--profile','desktop','--only',str(rel/BODY.name)],check=True)
    built=cooked/rel/BODY.name
    assert Glb(built).json['asset']['extras']['openyamm_cooked']['source_sha256']==sha(master)
    if side=='before':assert sha(built)==sha(BEFORE/'runtime'/BODY.name)
    refs={im['uri'] for im in Glb(built).json['images']}
    textures={Path(uri).name:cooked/rel/uri for uri in refs}
    assert all(f.is_file() for f in textures.values())
    # The cook cache keeps old content-addressed mips. The mounted overrides contain only this revision.
    texdir=root/rel/'textures'
    if texdir.is_dir():
        for f in texdir.glob('*.oytex'):
            if f.name not in textures and not (live/rel/'textures'/f.name).exists():f.unlink()
    dirs={Path('.'),rel,rel.parent,rel.parent.parent,rel/'textures'}
    for d in sorted(dirs,key=lambda x:len(x.parts)):
        dest=root/d;assert not dest.is_symlink();dest.mkdir(parents=True,exist_ok=True)
        for name in {f.name for f in (live/d).iterdir()} | (set(textures) if d==rel/'textures' else set()):
            child=d/name
            if child in dirs:continue
            path=root/child;target=live/child
            if child==rel/BODY.name:target=built
            if d==rel/'textures' and name in textures:target=textures[name]
            if target.is_dir():
                if not path.exists():path.symlink_to(target)
            elif not (path.exists() and path.samefile(target)):
                temp=path.with_name(path.name+'.a11tmp');temp.unlink(missing_ok=True);temp.hardlink_to(target);temp.replace(path)
    save(ROOT/f'review/{side}/cook.json',dict(source=sha(master),body=sha(built),glb_bytes=built.stat().st_size,
        textures={n:sha(f) for n,f in textures.items()},oytex_bytes=sum(f.stat().st_size for f in textures.values()),rows=rows))
