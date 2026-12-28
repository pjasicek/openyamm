"""Crop fitted around the ears and cap bound above it."""
from __main__ import loft,oval,ring,blob,sin,cos,pi,np,exp,sqrt,mix

def make_head():
    w='Head'
    from skin import portrait
    bvh=portrait()
    hair=oval(28,[(1544,87,103,-23),(1550,92,108,-23),(1588,94,110,-24),
                  (1624,95,111,-24),(1667,92,108,-24)])
    for i,rr in enumerate(hair):
        for j,p in enumerate(rr):
            a=abs((j+14)%28-14)
            h=np.interp(a,[0,4,5,6,7,8,9,10,14],[1678,1668,1648,1643,1630,1611,1590,1577,1570])
            p[2]=h+(1685-h)*[0,.045,.36,.78,1][i]+sin(2.4*j)*1.3
            if a<5:p[1]+=18
            if a>=5:
                u=np.array([sin(j*pi/14),-cos(j*pi/14),0])
                center=[0,-16,p[2]]
                hit=bvh.ray_cast(center+180*u,-u)[0]
                if hit:p[:2]=np.minimum(120,np.linalg.norm(np.array(hit)-center)+[.8,3,5,5,4][i])*u[:2]+center[:2]
    loft('Crop','Hair',hair,w)
    cap=oval(24,[(1660,94,111,-24),(1663,101,118,-24),(1669,102,119,-24),
                 (1699,104,121,-24),(1703,100,117,-24),(1714,105,122,-24),(1727,94,111,-24),
                 (1737,81,92,-23),(1743,46,54,-23)])
    for i,rr in enumerate(cap):
        for j,p in enumerate(rr):
            p[2]-=.054*(p[1]+24)*min(1,(8-i)/5)+1.2*sin(j*1.35)
    loft('Cap','Cap',cap,w,{0:'Band',1:'Band',2:'Felt',3:'Band',4:'Band'})
