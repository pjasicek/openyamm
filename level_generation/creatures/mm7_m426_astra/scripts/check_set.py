"""Validate the signed UV areas and world-space stretch, including the 1:2 wand."""
import numpy as np,json,sys
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent/'claude_shared'))
from texture_quality import weighted_percentile,islands
for name,size in zip(('head','body','wand'),(1024,2048,512)):
    path=P/f'work/{name}_uv.npz'
    a=dict(np.load(path))
    v,u=a['positions'].astype(float),a['uv']
    extent=np.array([size//2 if name=='wand' else size,size])
    if name=='head' and 'seat' in sys.argv:
        # Use the empty strip left by Sparrow on the right, retaining two texels on all four sides.
        assert not (P/'work/uv.blend').exists() and 'packed' not in a
        a['packed']=u.copy()
        span=np.ptp(u,axis=(0,1))
        u[:]=(u-u.min((0,1)))/span*(1-4.1/size)+2.05/size
        np.savez(path,**a)
    U=(u[:,1:]-u[:,:1])*extent
    Q=v[:,1:]-v[:,:1]
    area=np.linalg.det(U)/2
    assert area.min()>0
    w=np.linalg.norm(np.cross(Q[:,0],Q[:,1]),axis=1)/2
    sv=np.linalg.svd(np.linalg.pinv(Q)@U,compute_uv=False)
    den=np.sqrt(area/w)
    ids=islands(u,v)
    _,inv,counts=np.unique(ids,return_counts=True,return_inverse=True)
    frag=w[counts[inv]<8].sum()/w.sum()
    report=dict(atlas_pct=area.sum()*100/extent.prod(),charts=len(counts),stretch_p90=weighted_percentile(sv[:,0]/sv[:,1],w,90),
                spread=weighted_percentile(den,w,90)/weighted_percentile(den,w,10),fragment_surface_pct=100*frag,
                median_px_m=weighted_percentile(den,w,50),minimum_area=area.min(),margin_pixels=(np.minimum(u,1-u)*extent).min())
    print(name, json.dumps(report))
    (P/f'review/s3/{name}_layout.json').write_text(json.dumps(report,indent=2))
