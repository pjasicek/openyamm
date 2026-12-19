from poses import *
import sys,contextlib
sys.path.insert(0,str(out/'inputs'))
import motion_strength
data=np.load(w/'motion.npz')
with (folder/'strength.txt').open('w') as stream,contextlib.redirect_stdout(stream):
    print("Donors at original timing")
    for actor in sorted(set(a for a,_,_ in roles.values())):
        print(actor)
        motion_strength.run(base/'mm9/models'/f'mm9_{actor}.glb',[k for a,k,_ in roles.values() if a==actor])
    print("Installed")
    motion_strength.run(base/'mm6/models/mm6_dru1.glb',roles)
    print("Candidate")
    motion_strength.run(w/'stage2_candidate.glb',roles)

def thickness(a):
    s=np.linalg.svd(a-a.mean(axis=-2,keepdims=True),compute_uv=False)
    return np.sqrt(s[...,0]*s[...,1])
def angle(a,b):return np.degrees(np.arccos(np.clip(np.sum(unit(a)*unit(b),axis=-1),-1,1)))
with (folder/'measurements.txt').open('w') as stream,contextlib.redirect_stdout(stream):
    print("60 Hz, metres, degrees. Upper arm section equivalent diameter from two principal axes at rings 3 to 11.")
    for key in roles:
        v=readclip(key)
        p,r=data[key+'X'],data[key+'R']
        arm=np.stack([thickness(v[:,row])/thickness(V[row]) for side in section['arms'] for row in side[3:12]])
        assert arm.min()>=.85 and arm.max()<=1.15,key
        feet=p[:,[idx('B_L_Foot'),idx('B_R_Foot')]]
        knee=max(angle(p[:,idx('B_'+l+'_Calf')]-p[:,idx('B_'+l+'_Thigh')],p[:,idx('B_'+l+'_Foot')]-p[:,idx('B_'+l+'_Calf')]).max() for l,_,_ in hands)
        print(key,'floor %.4f..%.4f'%(v[:,:,2].min(),v[:,:,2].min(1).max()),'height %.4f'%v[0,:,2].max(),'arm %.3f..%.3f'%(arm.min(),arm.max()),'knee %.2f'%knee)
        print('  feet distance %.3f'%norm(feet[0,0]-feet[0,1]),'left excursion',np.ptp(feet[:,0],axis=0).round(3),'hips',np.ptp(p[:,0],axis=0).round(3))
        cloth=p[:,[idx('B_Cloak_'+str(j)+'_'+str(i)) for j in range(10) for i in range(4)]].reshape(len(p),10,4,3)
        vec=np.diff(cloth,axis=2)
        bend=angle(vec[:,:,:-1],vec[:,:,1:]).max()
        hem=v[:,coat[1,-1]]
        body=p[:,[idx('B_'+l+'_'+joint) for l,_,_ in hands for joint in ['Calf','Thigh','Foot']]]
        near=norm(hem[:-1,:,None]-body[:-1,None],axis=3).argmin(2)
        speed=norm(np.diff(hem,axis=0),axis=2)*60
        part_speed=np.take_along_axis(norm(np.diff(body,axis=0),axis=2),near,axis=1)*60
        print('  cloak bend %.1f, hem peak %.3f, rear %.3f, samples faster than 1.5x nearest moving joint %d/%d'%(bend,speed.max(),hem[:,:,1].max(),np.sum(speed>1.5*part_speed+1e-5),speed.size))
        assert np.isfinite(speed).all(),key
        if key in ['Attack','Cast']:
            f=42 if key=='Attack' else 50
            for l,s,_ in hands:
                speed=norm(np.diff(p[:,idx('B_'+l+'_Hand')],axis=0),axis=1)*60
                print(' ',l,'speed before impact %.2f, peak speed during first 100 ms of hold %.3f'%(max(speed[f-10:f]),max(speed[f:f+6])),'palm',np.round(r[f,idx('B_'+l+'_Hand')]@palm(s)[1],3))
        for tag in ['Face','Roll','Hair','Hood']:
            ids=part(tag)
            if tag in ['Hair','Hood']:ids=ids[V[ids,2]>=1.451]
            assert np.all(W[ids,idx(head)]==1),tag
        assert np.all(W[part('Belt'),0]==1)
        if key=='Dead':assert np.array_equal(v[0],readclip('Death')[-1])
