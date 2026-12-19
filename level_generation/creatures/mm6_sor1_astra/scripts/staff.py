"""Turned wooden staff. Grip origin at 0, socket at +675 mm."""
from mesh import *

def staff():
    prev=[]
    for z,r,tag,n in [
        (-1050,11,'Cap',8),(-1024,16,'Gold',8),(-958,16,'Wrap',8),
        (-950,18,'Gold',8),(-940,12,'Gold',10),(-640,15,'Staff',12),(-330,12,'Staff',12),
        (-202,13,'Staff',12),(-198,16,'Gold',10),(-121,16,'Wrap',10),(-116,13.8,'Gold',16),
        (379,13.8,'Staff',16),(430,15,'Staff',12),(508,18,'Staff',12),
        (516,21,'Gold',12),(543,17,'Gold',12),(586,31,'Gold',12),(626,33,'Gold',12),(639,27,'Gold',12)]:
        def relief(a):return 2.8*cos(4*a+.06*z) if 536<=z<626 else 0
        row=ring(n,lambda a:((r+relief(a))*cos(a),(r+relief(a))*sin(a),z))
        if not prev:cap(row,tag)
        elif z==626:
            sockets=[]
            for j in range(12):
                if j%3==1:
                    sockets.append([prev[j],prev[j+1],row[j+1],row[j]])
                else:
                    face('Gold',prev[j],prev[(j+1)%12],row[(j+1)%12],row[j])
        else:join(prev,row,tag,True)
        sharp(row,True)
        prev=row
    cap(prev,'Gold')
    prev=[]
    for a in [-77,-55,-33,-11,11,33,55,77]:
        z=675+35*sin(radians(a))/sin(radians(77))
        r=35*cos(radians(a))
        row=ring(18,lambda t:(r*cos(t),r*sin(t),z))
        if not prev:cap(row,'Gem')
        else:join(prev,row,'Gem',True)
        prev=row
    cap(prev,'Gem')
    for j in range(4):
        a=tau*(j+.5)/4
        x=Vector((cos(a),sin(a),0))
        y=Vector((-sin(a),cos(a),0))
        prev=sockets[j]
        for z,r,w,b in [(635,41,10,15),(651,43,9,13),(667,44,7.8,10),(681,47,5.8,7)]:
            row=ring(6,lambda t:x*(r+w*cos(t-.65))+y*(b*sin(t-.65))+Vector((0,0,z)))
            join(prev,row,'Claw',True)
            prev=row
        cap(prev,'Claw')
