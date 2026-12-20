from mesh import *

def dagger():
    # A scabbard hung out from the left hip. The guard follows the belt tangent.
    start=len(V)
    pivot=Vector((159,-57,1034))
    axis=Vector((.274,.259,-.932)).normalized()
    u=Vector((.32,.93,.35))
    v=axis.cross(u).normalized()
    u=v.cross(axis)
    prev=None
    for d,w,b,name in [(-129,7,7,'Brass'),(-114,17,17,'Brass'),
        (-105,14,14,'Brass'),(-101,10,10,'Brass'),(-22,12,11,'Grip'),(-17,15,14,'Brass'),
        (-15,43,13,'Brass'),(-6,45,13,'Brass'),(-3,19,12,'Brass'),(1,21,15,'Sheath'),
        (16,21,15,'Brass'),(18,18,13,'Brass'),(254,13,9,'Sheath'),(257,15,11,'Brass'),
        (305,8,7,'Brass'),(321,3,3,'Brass')]:
        row=ring(6,lambda a:pivot+d*axis+u*w*cos(a)+v*b*sin(a))
        if not prev:cap(row,name)
        else:
            if d in (-22,-17,-15,-6,-3,1,16,254,257,269):sharp(prev,True)
            join(prev,row,name,True)
        prev=row
    cap(prev,'Brass')
    sections['dagger']=[start,len(V)]
