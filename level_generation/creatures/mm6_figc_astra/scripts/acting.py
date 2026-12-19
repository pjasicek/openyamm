"""Lead gates. Positive pitch faces down. Measure the profile at the front of each knee."""
from motion import *
m=np.load(work/'motion.npz')
ix=keys.index
def deg(a,b):return np.degrees(np.arctan2(a,b))
def angles(r):return Rotation.from_matrix(r).as_euler('xyz',degrees=True).T
def peak(a):return float(np.max(np.abs(a)))
def first(z):return float(ts[np.flatnonzero(z<.1)[0]])
out={}
for k in roles:
    q=np.load(work/(k+'_skin.npy'),mmap_mode='r')
    ts=timekeys(k)
    X,R=m[k+'X']*1000,m[k+'R']
    C=R[:,ix(chest)]
    lean,_,turn=angles(C)
    hips=angles(R[:,ix(pelvis)])[2]
    eyes=peak(np.degrees(np.arccos(np.clip(R[:,ix('B_Head'),1,1],-1,1))))
    hem=q[:,5223:5607].reshape(len(q),4,8,6,2,3)
    a=hem[:,:,-1,[0,5]]
    u=hem[:,:,-2,[0,5]]-a
    v=hem[:,:,-1,[1,4]]-a
    corner=np.degrees(np.arccos(dot(u,v)/mag(u)/mag(v))).min()
    step=peak(np.diff(hem[:,:,-1,:,:,2],axis=2))
    r=out[k]=dict(hem_step_mm=step,corner_deg=float(corner))
    if k in ['Standing','Attack','Fidget','Hit']:
        back=hem[:,2:,3].mean((2,3))-hem[:,2:,-1].mean((2,3))
        r['back_deg']=peak(deg(back[:,:,1],back[:,:,2]))
        gaps=[]
        for s,(lo,hi) in enumerate([(3369,3848),(3892,4371)]):
            edge=hem[:,1-s,-1]
            leg=q[:,lo:hi]
            # Distance between profile outlines in a 14 cm band round the hem.
            below=np.abs(leg[:,:,2]-edge[:,:,:,2].mean((1,2))[:,None])<70
            gaps.append(np.where(below,leg[:,:,1],np.inf).min(1)-edge[:,:,:,1].min((1,2)))
        r['front_mm']=max(0.,float(np.max(gaps)))
    if k=='Attack':
        land=(ts>=.85)&(ts<=.95)
        soles=np.unique(T[tags=='Sole'])
        r.update(chest_range=np.ptp(turn),pelvis_range=np.ptp(hips),lean=[min(lean[land]),max(lean[land])],
                 sink=np.ptp(X[:,ix(pelvis),2]),transfer=np.ptp(X[:,ix(pelvis),0]),
                 slide=peak(mag(q[:,soles]-q[0,soles])),eyes=eyes)
    if k in gaits:
        r.update(lean=np.mean(lean),relative_yaw=np.ptp(turn-hips),chest_yaw=np.ptp(turn),eyes=eyes,
                 shoulder=[np.ptp(angles(trans(C)@R[:,ix(b+'UpperArm')])[0]) for b in sides])
    if k=='Death':
        during=(ts>=.8)&(ts<=1.5)
        knee=[np.degrees(Rotation.from_matrix(trans(R[during,ix(b+'Thigh')])@R[during,ix(b+'Calf')]).magnitude()) for b in sides]
        seat=hem[:,2:,1:4,:,:,2].min((1,2,3,4))
        r.update(knees_together=np.minimum(*knee).max(),seat_s=first(seat),helmet_s=first(q[:,:1772,2].min(1)),
            back_plate_s=first(q[:,4975:5223,2].min(1)),heel_final=q[-1,3312:4371,2].min(),
            arm_final=q[-1,1772:3312,2].min(),helm_final=q[-1,:1772,2].min())
    print(k,json.dumps(r,default=float))
(work.parent/'review/s2/acting.json').write_text(json.dumps(out,indent=2,default=float))
for k,r in out.items():
    assert r['hem_step_mm']<=10 and r['corner_deg']>=60
    assert r.get('back_deg',0)<=8 and r.get('front_mm',0)<=40
r=out['Attack']
assert r['chest_range']>=35 and r['pelvis_range']>=10 and r['eyes']<=15 and r['slide']<=10
assert 12<=min(r['lean'])<=max(r['lean'])<=20 and 30<=r['sink']<=60
r=out['Death']
assert r['knees_together']>=60 and r['helmet_s']-r['seat_s']>=.15
for k in ['Sprint','Jog']:
    r=out[k]
    assert 5<=r['lean']<=13 and 6<=r['relative_yaw']<=12.01 and 10<=r['shoulder'][1]<=20
