"""Cook only the candidate and overlay its GLB and streamed textures in the private game root."""
from surface import *
import hashlib,json,os,shutil,subprocess
repo=P.parents[2]
src=P/'export/mm6_pfem.glb';rel=Path('worlds/mm6/models/mm6_pfem.glb')
root=P/'work/game-root';staging=P/'work/cook-source';cooked=P/'work/cooked';target=staging/rel
target.parent.mkdir(parents=True,exist_ok=True)
if not target.exists():target.symlink_to(src)
subprocess.run([sys.executable,str(repo/'tools/cook_models.py'),'--profile','desktop','--source',staging,'--output',cooked,'--only',rel],check=True)
glb=Glb(cooked/rel)
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert glb.j['asset']['extras']['openyamm_cooked']['source_sha256']==sha(src)
images={Path(rel.parent)/im['uri'] for im in glb.j['images']}
for k in sorted(images|{rel}):
    f=root/k;temp=f.with_suffix('.private-tmp');shutil.copyfile(cooked/k,temp);os.replace(temp,f)
assert all(sha(root/k)==sha(cooked/k) for k in images|{rel})
(P/'review/cook.json').write_text(json.dumps(dict(source_sha256=sha(src),desktop_sha256=sha(root/rel),texture_count=len(images),texture_hashes={str(k):sha(root/k) for k in sorted(images)}),indent=2)+'\n')
