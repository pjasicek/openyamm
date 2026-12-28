from parts import *
from fk import G
from scipy.interpolate import PchipInterpolator
from functools import lru_cache

takes=json.loads((P/'work/takes.json').read_text())
@lru_cache(None)
def source(role,choice):
    rig,c=takes[role][choice].split()
    g=G('',P.parents[2]/f'anim_library/rigs/{rig}.glb')
    t,W=g.world(c)
    points={k[6:].replace(' ','_'):m[:,:3,3]@C.T*1000 for k,m in W.items() if k and k.startswith('Bip01 ')}
    points['Pelvis']=(points['L_Thigh']+points['R_Thigh'])/2
    for b,tgt in [('UpperArm','Chest'),('Thigh','Hip')]:
        u=points['L_'+b]-points['R_'+b]
        points[tgt]=np.rad2deg(np.unwrap(np.arctan2(u[:,1],u[:,0])))
    for k in ['Head','Spine2']:
        mat=C@W['Bip01 '+k][:,:3,:3]
        points[k+'Turn']=Rot.from_matrix(mat@mat[0].T).as_rotvec()*180/pi
    return t,points

pi=np.pi
if __name__=='__main__':
    for role in takes:
        for i in [0,1]:
            t,q=source(role,i)
            print(role,i,round(t[-1],3),len(t),'peak',q['Chest'].min().round(),q['Chest'].max().round())
            if i==0 and role in ['Attack','Jog','Walk2','Death','Hit']:
                print('u%, hipXYZ,yaw, chest yaw, wrist XYZ, foot YZ, L foot YZ (cm)')
                p=q['Pelvis']
                for j in np.round(np.linspace(0,len(t)-1,13)).astype(int):
                    print(*np.rint(np.r_[t[j]/t[-1]*100,p[j]*.1,q['Hip'][j],q['Chest'][j],q['R_Hand'][j]*.1,q['R_Foot'][j,1:]*.1,q['L_Foot'][j,1:]*.1]).astype(int))
