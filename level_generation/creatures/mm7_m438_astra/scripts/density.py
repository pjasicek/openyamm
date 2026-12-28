"""Only the bracketing keys differ. Interpolate joint locals and measure the entire planted sole at 240 Hz."""
from motion import *
from scipy.spatial.transform import Slerp
def trial(role,N,stride,duty):
    pp,rr=solve(role,N,stride,4)
    t=np.arange(8*N+1)
    for step in (4,2,1):
        keys=t[::step*2]
        p=np.stack([np.interp(t,keys,q) for q in pp[::step,0].T],axis=1)
        def rotation(name):
            j=idx(name);r=rr[::step,j]
            if j:r=rr[::step,bind['parent'][j]].transpose(0,2,1)@r
            return Slerp(keys,Rotation.from_matrix(r))(t).as_matrix()
        root=rotation('Pelvis')
        floors=[];errors=[]
        for s in 'LR':
            phase=(t/(8*N)-(.5 if s=='L' else 0)+duty/2)%1
            q=p.copy();r=root
            for key in ['Thigh','Calf','Foot']:
                k=s+'_'+key
                q+=r@offset[idx(k)]
                r=r@rotation(k)
            sole=body['v'][np.isin(body['part'],[s+' heel',s+' foot',s+' toes'])]-bind['p'][idx(k)]
            pts=sole[None]@r.transpose(0,2,1)+q[:,None]
            floors.append(pts[:,:,2].min())
            on=phase<duty-1.e-6
            plant=pts[on]-(phase[on,None,None]-duty/2)*stride*Y
            err=np.ptp(plant,axis=0)
            errors.append(np.max(err,axis=0))
        print(role,120//step,'Hz  worst stance range XYZ mm',np.round(np.max(errors,0)*1000,3),
              'floor minimum mm',round(float(1000*min(floors)),3),flush=True)
for args in [('walk',36,1.6091,.50),('run',24,2.2022,.25),('sprint',18,3.5625,.205)]:trial(*args)
