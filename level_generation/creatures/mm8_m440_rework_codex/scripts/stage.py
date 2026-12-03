"""Cook privately and overlay only the Ogre and its three entries over the development assets."""
from fit import P, REPO, B, OUT, Glb
from pathlib import Path
import difflib, hashlib, json, os, re, shutil, subprocess, sys, yaml
live=REPO/'assets_dev'
stage=P/'work/stage'
rel=Path('worlds/mm8/models')
source=stage/'source'
cooked=stage/'cooked'
(source/rel).mkdir(parents=True,exist_ok=True)
shutil.copyfile(OUT,source/rel/OUT.name)
subprocess.run([sys.executable,REPO/'tools/cook_models.py','--source',source,'--output',cooked,'--profile','desktop',
                '--only',str(rel/OUT.name)],check=True)
# Keep this single-model cook usable as a standalone proof after trying another far atlas.
body_images={im['uri'] for im in Glb(cooked/rel/OUT.name).json['images']}
for tex in (cooked/rel/'textures').glob('*.oytex'):
    relative=tex.relative_to(cooked/rel)
    if relative.as_posix() in body_images:continue
    archive=P/'work/far/rejected-textures'
    archive.mkdir(exist_ok=True)
    tex.replace(archive/tex.name)
    prior=stage/'roots/candidate'/rel/relative
    if prior.is_file() and not (live/rel/relative).exists():prior.unlink()
original=(live/rel/'actors.yml').read_text()
rows=yaml.safe_load((B/'mm8_actors.yml').read_text())
after=yaml.safe_load((P/'integration/mm8_actors.yml').read_text())
installed=yaml.safe_load(original)['actors']
assert rows==[a for a in installed if a['descriptor'] in {r['descriptor'] for r in rows}]
text=original
for old,new in zip(rows,after):
    start=text.index('- descriptor: '+old['descriptor']+'\n')
    end=text.index('\n- descriptor:',start)
    block=text[start:end]
    assert yaml.safe_load(block)==[old]
    for k in ('scale','stride_length','run_stride_length','sprint_stride_length','upper_body_root'):
        v=(new if k=='scale' else new['animation'])[k]
        block,n=re.subn(r'(?m)^(\s*'+k+r': )\S+$',lambda m:m[1]+str(v),block)
        assert n==1
    block=block.replace('nodes: [B_Neck, B_Head]','nodes: [B_Head]')
    assert yaml.safe_load(block)==[new]
    text=text[:start]+block+text[end:]
(stage/'actors.yml').write_text(text)
(stage/'actors-before.yml').write_text(original)
(P/'integration/actors.patch').write_text(''.join(difflib.unified_diff(original.splitlines(True),text.splitlines(True),
    fromfile='a/assets_dev/worlds/mm8/models/actors.yml',tofile='b/assets_dev/worlds/mm8/models/actors.yml')))
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
club='mm8_m440_club.glb'
for side,body,master in [('before',B/'runtime'/OUT.name,B/OUT.name),('candidate',cooked/rel/OUT.name,OUT)]:
    overrides={rel/OUT.name:body,rel/club:B/'runtime'/club,rel/'actors.yml':stage/'actors-before.yml'}
    if side=='candidate':
        overrides[rel/'actors.yml']=stage/'actors.yml'
        overrides.update({rel/'textures'/t.name:t for t in (cooked/rel/'textures').glob('*.oytex')})
    root=stage/'roots'/side
    folders={d for f in overrides for d in f.parents}
    for d in sorted(folders,key=lambda d:len(d.parts)):
        dest=root/d
        assert not dest.is_symlink()
        dest.mkdir(parents=True,exist_ok=True)
        for name in {f.name for f in (live/d).iterdir()} | {f.name for f in overrides if f.parent==d}:
            child=d/name
            if child in folders:continue
            local=root/child
            target=overrides.get(child,live/child)
            if child not in overrides:
                if target.is_dir():
                    if not os.path.lexists(local):local.symlink_to(target,target_is_directory=True)
                else:
                    if local.is_symlink():local.unlink()
                    if not local.exists():os.link(target,local)
            else:
                temp=local.with_suffix(local.suffix+'.new')
                shutil.copyfile(target,temp);temp.replace(local)
    receipt=Glb(root/rel/OUT.name).json['asset']['extras']['openyamm_cooked']
    assert receipt['source_sha256']==sha(master)
    tex={}
    for file in [body,root/rel/club]:
        for image in Glb(file).json['images']:
            path=root/rel/image['uri'];tex[image['uri']]=sha(path)
    (stage/f'{side}.json').write_text(json.dumps(dict(body_source=sha(master),body_runtime=sha(body),
        club_source=sha(B/club),club_runtime=sha(root/rel/club),manifest=sha(root/rel/'actors.yml'),textures=tex),indent=2))
