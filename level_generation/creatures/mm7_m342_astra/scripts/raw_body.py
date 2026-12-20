"""Keep the download intact. Inspect only base color on the submitted triangles."""
import hashlib,json,shutil
from poses import P,work,folder,grid,Image,np
from uv_sample import sample
job=json.loads((P/'creature_3d_progress.json').read_text())['meshy']['jobs']['body_v1_retry']
assert job['status']=='SUCCEEDED' and len(job['downloads'])==6
raw=P/'textures/raw'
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
body=np.load(work/'body_uv.npz')
v=body['positions'].reshape(-1,3)*1000
tri=np.arange(len(v)).reshape(-1,3)
tiles=[]
for angle,label in [(0,'Front'),(35,'Three-quarter'),(90,'Left'),(180,'Back'),(-90,'Right')]:
    t,_,image,*_=sample(v,tri,body['uv'],angle,[0,0,736],1560,595,1000)
    x,y=np.floor(t*4096).astype(int).T
    tiles.append((image(m[y,x]),f'{label}   /   {angle:+}°   /   raw base color'))
grid(tiles,5,folder/'s2c/body_raw.png')
