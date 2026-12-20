"""Keep the download intact. Inspect only base color on the submitted triangles."""
import hashlib,json,shutil
from poses import P,work,folder,grid,Image,np

job=json.loads((P/'creature_3d_progress.json').read_text())['meshy']['jobs']['head_v1']
assert job['status']=='SUCCEEDED' and len(job['downloads'])==6
raw=P/'textures/raw/head'
raw.mkdir(exist_ok=True)
def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
manifest=[]
for key,entry in sorted(job['downloads'].items()):
    src=P/entry['path']
    dest=raw/src.name
    assert digest(src)==entry['sha256']
    if not dest.exists():shutil.copy2(src,dest)
    assert digest(dest)==entry['sha256']
    manifest.append(f"{entry['sha256']}  {dest.name}\n")
    if key=='texture_urls_0_base_color':
        m=np.asarray(Image.open(dest))[:,:,:3]
        assert m.shape==(4096,4096,3)
(raw/'SHA256SUMS').write_text(''.join(manifest))
(raw/'job.json').write_text(json.dumps({k:job[k] for k in ('task_id','status','fingerprint','consumed_credits','downloads')},indent=2)+'\n')
