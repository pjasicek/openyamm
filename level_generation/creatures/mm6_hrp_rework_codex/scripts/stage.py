from pathlib import Path
import shutil,subprocess,hashlib,json,yaml,sys,struct
P=Path(__file__).resolve().parents[1];repo=P.parents[2]
rel=Path('worlds/mm6/models/mm6_hrp.glb')
def put(src,dest):
    dest.parent.mkdir(parents=True,exist_ok=True)
    tmp=dest.with_name(dest.name+'.a10new');shutil.copyfile(src,tmp);tmp.replace(dest)
def digest(f):return hashlib.file_digest(f.open('rb'),'sha256').hexdigest()
mode=sys.argv[1]
if mode=='after':
    put(P/'export/mm6_hrp.glb',P/'work/cook_source'/rel)
    subprocess.run([sys.executable,repo/'tools/cook_models.py','--source',P/'work/cook_source','--output',P/'work/cooked','--profile','desktop','--only',str(rel)],check=True)
root=P/'work/roots'/mode;root.parent.mkdir(exist_ok=True)
if not root.exists():
    tmp=root.with_name(mode+'_building')
    subprocess.run(['cp','-al',str(repo/'assets_dev')+'/.',str(tmp)],check=True);tmp.rename(root)
source=P/'work/cooked'/rel.parent if mode=='after' else P/'work/before_rework/runtime'
asset=source/rel.name
with asset.open('rb') as f:
    length=struct.unpack('<I',f.read(20)[12:16])[0]
    images=json.loads(f.read(length))['images']
referenced={i['uri'] for i in images}
assert all(Path(uri).parent==Path('textures') and Path(uri).suffix=='.oytex' for uri in referenced)
files=[asset,*[source/uri for uri in sorted(referenced)]]
if mode=='after':
    for f in (source/'textures').glob('*.oytex'):
        relative=f.relative_to(source)
        staged=root/rel.parent/relative
        if str(relative) not in referenced and staged.exists() and not (repo/'assets_dev'/rel.parent/relative).exists():
            assert staged.stat().st_nlink==1 and staged.read_bytes()==f.read_bytes()
            staged.unlink()
for f in files:put(f,root/rel.parent/f.relative_to(source))
binding=root/rel.parent/'actors.yml';pr=P/'integration/mm6_actors.yml'
assert [r for r in yaml.safe_load(binding.read_bytes())['actors'] if r.get('model')==str(rel)]==yaml.safe_load(pr.read_bytes())
# A copied binding file keeps all other MM6 rows byte-exact and permits a later private event change.
put(repo/'assets_dev'/rel.parent/'actors.yml',binding)
assert not binding.samefile(repo/'assets_dev'/rel.parent/'actors.yml')
record={str(rel.parent/f.relative_to(source)):digest(root/rel.parent/f.relative_to(source)) for f in files}
record[str(rel.parent/'actors.yml')]=digest(binding)
record['binary']=digest(repo/'build/game/openyamm');record['root']=str(root)
record['harpy_mount_digest']=hashlib.sha256(json.dumps(record,sort_keys=True).encode()).hexdigest()
(P/f'review/game/root_{mode}.json').write_text(json.dumps(record,indent=2))
