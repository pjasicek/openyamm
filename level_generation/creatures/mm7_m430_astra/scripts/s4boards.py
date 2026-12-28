"""Textured views use the ready GLBs. Frame strips are assembled directly in memory."""
from boards import *
assert final
def details():
    t,p,q,w=motion('Standing')
    x=p(0)
    head=x[verts=='Skull'].mean(0)
    for dist in [1,3]:
        tile([[cap(pic(x,a,0,head,.43*dist,474,persp=dist,tier=k),f'{111+k}    {dist} m    {a}°') for a in [0,-45,-90,180]] for k in range(3)],'head_'+str(dist)+'m')
    tile([[cap(pic(x,a,0,(0,0,.89),1.9,520,tier=k),f'{111+k}    {a}°') for a in [0,-45,-90,130,180]] for k in range(3)],'tiers')
    tile([[cap(pic(x,a,4,(0,-.013,1.103),.989,540,tier=k),f'{111+k}    {a}°') for a in [0,-70,135,180]] for k in range(3)],'back')
    tile([[cap(pic(x,a,e,x[verts==side].mean(0),.345,490),side+'   '+str(a)+'°') for a,e in [(0,13),(-72,18),(75,-7),(12,-38)]] for side in ['RDigit','LDigit']],'hands')
    tile([[cap(pic(x,a,0,(0,-.045,.89),1.8,1420,ss=1),f'{a}°   /   LOD0') for a in [0,180]]],'full')
    tile([[cap(pic(x,a,el,at,span,480),title) for title,at,span in [('Knot',(0,-.122,1),.43),('Cuff',q['B_R_Hand'][0]+[0,.13,-.09],.68),('Nape',head,.49),('Dagger',q['Dagger'][0]+[0,0,-.206],.71)]] for a,el in [(0,0),(-68,-11),(127,11),(180,0)]],'details')
    fp=motion('Fidget');top=int(fp[2]['Dagger'][:,2].argmax())
    t,p,q,w=motion('Attack')
    arm=[('Attack '+str(i),p(i),q['B_R_Forearm'][i]) for i in [0,8,12,16,18,22]]
    arm.append(('Fidget '+str(top),fp[1](top),fp[2]['B_R_Forearm'][top]))
    tile([[cap(pic(x,a,0,pos,1.13,390),f'{a}°    {label}') for label,x,pos in arm] for a in [0,45,150,210]],'sleeve')
    v=motion('Dead')[1](0)
    tile([[cap(fit(v,a,e,560,np.array([0,.36,.15])),f'Dead  {a}°  {e}°') for a,e in row] for row in [[(0,90),(0,28),(-35,14)],[(90,2),(-90,2),(180,11)],[(90,-16),(-20,-8),(0,-90)]]],'rest')
    tile([[cap(pic(p(i),0,0,(0,0,1.46),2.52,408,persp=2.06),f'{t[i]:.3f} s',i==18) for i in row] for row in [(0,5,10,12,14),(15,16,17,18,19),(20,21,24,30,45)]],'victim')
if __name__=='__main__':
    for job in sys.argv[1:]:
        if job=='details':details()
        elif job=='turns':turns()
        else:strip(job)
