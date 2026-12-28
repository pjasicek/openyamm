"""prep.py: geo_Head/geo_Body of the wight -> the wraiths' body (parts.py: moved points, faces left out, the V as cut map). Rerun after parts.py; the wight's own files stay in work/claude/wight/."""
import numpy as np,shutil
from parts import W
B=W/'wight';B.mkdir(exist_ok=True);N=np.load(W/'near.npz')
for w in ('Head','Body'):
    if not (B/f'geo_{w}.npz').exists():shutil.copy2(W/f'geo_{w}.npz',B/f'geo_{w}.npz')
    q=dict(np.load(B/f'geo_{w}.npz'));k=N['keep'][q['fid']];mp=q['map'].astype('U10');c=q['cut'].copy();vee=N['vee'][q['fid']];x=N['v'][q['src']];mp[vee]='vee';c[vee]=x[vee][:,:,[0,2]]
    n=N['n'][q['src']];q.update(v=N['v'],f=q['src'][k],n=n[k],uv=q['uv'][k],m=q['m'][k],map=mp[k],cut=c[k],src=q['src'][k],fid=q['fid'][k]);np.savez(W/f'geo_{w}.npz',**q);print(w,int(k.sum()),'of',len(k));(W/f'paint/raster_{w}.npz').unlink(missing_ok=True)
(W/'paint/raster_Extra.npz').unlink(missing_ok=True)
