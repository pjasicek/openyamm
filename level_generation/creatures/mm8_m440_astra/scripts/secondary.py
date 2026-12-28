"""Evaluate motion and material continuity independently of the representative ray poses."""
from view import *
from PIL import Image
import csv
with (OUT/'support.csv').open('w') as stream:
    writer=csv.writer(stream)
    writer.writerow(['lod','clip','keys','lowest_body_mm','lowest_club_mm','wrist_link_error_mm','min_face_area_mm2'])
    for lod in range(4):
        q=Model(new,lod,textures=False)
        for clip in [a['name'] for a in q.g.j['animations']]:
            t,W,M=q.world(clip)
            wrist=0
            for side in ('R','L'):
                v=W['B_'+side+'_Hand'][:,:3,3]-W['B_'+side+'_Forearm'][:,:3,3]
                wrist=max(wrist,np.ptp(np.linalg.norm(v,axis=1))*1000)
            assert wrist<.001
            low=[]
            for k in range(len(t)):
                v=q.pose(clip,k)[0]*1000
                a,b,c=v[q.f].transpose(1,0,2)
                area=np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
                assert np.isfinite(v).all() and np.min(area)>0
                low.append([v[:q.count,1].min(),v[q.count:,1].min(),np.min(area)])
            y,u,r=np.min(low,0)
            writer.writerow([lod,clip,len(t),round(y,3),round(u,3),round(wrist,7),round(r,6)])
for name in ['head','body']:
    samples=np.load(P/('work/'+name+'_samples.npz'))
    f=samples['face']
    use=(samples['mat'][f]=='Skin')&(samples['level'][f]==0)
    # A palm-sized window covers several triangular samples. Test it in model coordinates across UV seams.
    points=samples['xyz'][use]
    rgb=np.asarray(Image.open(P/f'work/paint/{name}_color.png')).reshape(-1,3)[samples['pixel'][use]]
    luma=rgb@[.2126,.7152,.0722]
    sd=[]
    for offset in [0,35]:
        u=np.floor((points+offset)/70).astype(int)
        code=u[:,0]+u[:,1]*128+u[:,2]*16384
        code-=code.min()
        pop=np.bincount(code)
        valid=pop>150
        def avg(x):return np.bincount(code,x)[valid]/pop[valid]
        sd.extend(np.sqrt(avg(luma**2)-avg(luma)**2))
    print(name,len(sd),'populated 70 mm skin bins, luma sigma min / p50 / max',np.round(np.percentile(sd,[0,50,100]),2))
    assert min(sd)>4
