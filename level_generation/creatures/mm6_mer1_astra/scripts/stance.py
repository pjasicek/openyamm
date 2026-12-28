"""Front-foot recovery, and slide of the back panel over the moving leg."""
from measures import *
data=[]
for i,m in enumerate(matrices('Attack')):
    hip,knee,foot=[joint(m,'L_'+k) for k in ('Thigh','Calf','Foot')]
    bend=np.rad2deg(np.arccos(np.clip(unit(knee-hip)@unit(foot-knee),-1,1)))
    axis=m[ids.index('B_Spine2'),:3,2]
    data.append(dict(key=i,knee_flex_deg=bend,lean_forward_deg=np.rad2deg(np.arctan2(-axis[1],axis[2])),
                     neck_ahead_of_ankle_mm=foot[1]-joint(m,'Neck')[1],pelvis_z_mm=joint(m,'Pelvis')[2]))
store('recovery.tsv',data)
hem=np.flatnonzero(lab=='Robe')[:540].reshape(-1,36)[10,13:24]
data=[]
for i,m in enumerate(matrices('Jog')):
    w=scene(m)
    tips=w[hem]
    rear=tips[tips[:,1].argmax()]
    b=max(['L_','R_'],key=lambda b:joint(m,b+'Foot')[1])
    heel=w[:len(v)][(lab==b+'Boot')&(v[:,2]<110)&(v[:,1]>18)]
    data.append(dict(key=i,leg=b[0],back_z_mm=rear[2],heel_z_max_mm=heel[:,2].max(),
                     back_y_mm=rear[1],heel_y_max_mm=heel[:,1].max(),
                     hem_to_heel_mm=cKDTree(heel).query(tips)[0].min()))
store('hem.tsv',data)
