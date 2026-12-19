"""Waist pieces and a separate staff. Grip axis is local Z in Blender, Y after glTF conversion."""
from mesh import *

def belt():
    # The wraps swell over the two free ends. The central double turn sits slightly below the waist.
    from mathutils.bvhtree import BVHTree
    leather=BVHTree.FromPolygons(V,[f for f,t in zip(F,parts) if t in ('Jerkin','Skirt')])
    rows=[]
    loop={}
    for a,r in [(-.112,13),(-.043,20),(.053,20),(.117,13)]+[(tau*i/28,10.5) for i in sorted([*range(1,28),17.5,20.5])]:
        s,c=sin(a),cos(a)
        z=1066-24*max(c,0)**3+4*s
        direction=Vector((s,-c,0))
        centre=leather.ray_cast(Vector((0,-25,z)),direction)[0]+direction*(r+2.55)
        if abs(a)<.16:centre.y-=.1
        for sign in (-1,1):
            if abs(a%(tau)-((sign*2*pi/7)%tau))<.001:loop[sign]=centre
        row=[]
        for i in range(5):
            b=pi+tau*i/5
            row.append(xyz(centre+direction*r*cos(b)+Vector((0,0,r*sin(b)))))
        rows.append(row)
    for a,b in zip(rows,rows[1:]+rows[:1]):
        join(a,b,'Rope',True)
    for side in (-1,1):
        for j,(x,y,z,r) in enumerate([(16,-173,1022,6),
                                      (34,-186,987,7),(39,-193,918,6.6),
                                      (40,-194,901,8),(41,-196,884,11)]):
            row=ring(5,lambda a:(side*x+r*sin(a),y+r*cos(a),z+(side*6 if j>1 else 0)))
            if j: join(prev,row,'Rope',True)
            else:cap(row,'Rope')
            prev=row
        cap(prev,'Rope')
        # Cinched neck and round bag on a short cord. The cord turns into the gathered top.
        p=loop[side]
        for j,(x,y,z,r) in enumerate([(abs(p.x),p.y,p.z+17,6),(abs(p.x)+13,p.y-13,p.z+6,7),
                (abs(p.x)+14,p.y-13,p.z-13,7),(141,-142,1015,8),
                (145,-146,1008,25),(149,-151,980,18),(151,-153,966,19),
                (153,-158,940,34),(157,-162,910,44),(160,-166,884,40),
                (162,-167,865,30),(162,-168,857,15)]):
            n=5 if j<4 else 12
            row=[]
            for i in range(n):
                a=tau*i/n
                v=r+([0,0,0,0,4,0,0,3.8,2,1,1,0][j])*cos(5*a+.5*side)
                row.append(xyz((side*x+v*sin(a),y-.62*v*cos(a),z+(4*sin(3*a) if j==4 else 0))))
            if j:
                join(prev,row,'Rope' if j<4 else 'Binding' if j in (4,6) else 'Pouch',True)
            else:cap(row,'Rope')
            if j in (4,5,6,11):sharp(row,True)
            prev=row
        cap(prev,'Pouch')

def staff():
    # Straight across both sides of the fist, easing into a crooked sapling with a knot and club.
    stations=[(-1165,-8,3,13),(-1158,-8,3,15),(-935,-6,4,15.8),(-738,4,5,16),
        (-551,8,-3,17),(-528,9,-2,18.3),(-489,6,0,17),(-302,-3,1,18),
        (-113,0,0,19),(112,0,0,19),(204,3,-2,21),(262,0,-1,22),
        (316,-8,0,29),(361,-12,1,39),(417,-4,4,43),(475,2,5,37),
        (511,-3,2,30),(525,-5,1,18),(528,-6,0,9)]
    for j,(z,x,y,r) in enumerate(stations):
        row=[]
        n=16 if j<16 else 14
        for i in range(n):
            a=tau*i/n
            bump=0 if j in (8,9) else .035*sin(3*a+z*.01)+.025*cos(5*a-.007*z)
            bump+=.21*exp(-((a-2)/.55)**2) if j in (5,13) else 0
            if j>11:
                for station,centre in [(13,4.6),(14,.9),(15,3.2)]:
                    bump+=.32*exp(-((a-centre)/.54)**2-((j-station)/.75)**2)
            row.append(xyz((x+r*(1+bump)*sin(a),y-r*(1+bump)*cos(a),
                            z+(9*sin(a+.2)*sin(j*2.2) if 11<j<17 else 0))))
        if j:join(prev,row,'Staff',True)
        else:
            cap(row,'StaffEnd')
            sharp(row,True)
        prev=row
    cap(prev,'StaffEnd')
    sharp(prev,True)
