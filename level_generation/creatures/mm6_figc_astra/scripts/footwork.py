"""Check the roll of each planted boot against ground translation and measure all four strides."""
import json
from steel import P,out,names,idx,np,mag,timekeys,V
from motion import roles,gaits

audit=json.loads((P/'review/gate_s4.json').read_text())
result={}
for k,stride in gaits.items():
    record=audit['clips'][k]
    measured,feet=record['stride_m'],record['foot_stride_m']
    q=np.load(out/(k+'_skin.npy'),mmap_mode='r')
    assert np.array_equal(q[0],q[-1]) and record["keys"]==len(q)
    times=timekeys(k)
    floors=[]
    residual=[]
    for s in 'LR':
        boot=q[:,:len(V)][:,idx[:,0]==names.index('B_'+s+'_Foot')].copy()
        floors.append(boot[:,:,2].min(1))
        boot[:,:,1]-=stride*times[:,None]/roles[k]
        contact=boot[:,:,2]<1
        supported=contact[:-1]&contact[1:]
        residual.extend(mag(np.diff(boot[:,:,:2],axis=0))[supported])
    ground=np.min(floors,axis=0)
    print(k,measured,feet,ground.min(),ground.max(),max(residual),flush=True)
    assert abs(measured*1000-stride)<.05*stride
    assert min(ground)>-.01 and max(residual)<1
    assert (max(ground)>20 if k in ('Jog','Sprint') else max(ground)<.01)
    result[k]=dict(seconds=roles[k],target_m=stride/1000,measured_m=measured,foot_m=feet,
                   max_ground_drift_mm=max(residual),loop_error_mm=0,flight_keys=int(sum(ground[:-1]>1)),
                   max_clearance_mm=max(ground))
(P/'review/s8/footwork.json').write_text(json.dumps(result,indent=2))
