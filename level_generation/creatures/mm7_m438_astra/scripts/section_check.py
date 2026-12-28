from motion import *
x,y,z=body['v'].T*1000
for h in range(1480,1200,-20):
 ids=(abs(z-h)<10)&(x>0)&np.isin(body['part'],['Torso','L arm'])
 print(h,' '.join(f'{x[j]:.0f},{y[j]:.0f}' for j in sorted(np.where(ids)[0],key=lambda j:x[j])))
p,r=solve('cut',51)
for i in range(10,31):
 m=r[i,idx('Spine2')].T@r[i,idx('L_UpperArm')]
 print(i,(-m[:,2]).round(2),np.degrees(np.arccos(m[2,2])).round(1))
