"""Suspended rapier. All dimensions in the guard's local frame are millimetres."""
from mesh import *

center=Vector((193,-78,1004))
axis=Vector((-.128,-.579,.849)).normalized()
side=axis.cross(Vector((0,1,0))).normalized()
across=axis.cross(side)
def weapon():
    def point(x,y,h):
        return center+x*side+y*across+h*axis
    def rod(path,radius,tag):
        prev=None
        p=[Vector(v) if tag=='Hanger' else point(*v) for v in path]
        for j,c in enumerate(p):
            tangent=(p[min(j+1,len(p)-1)]-p[max(0,j-1)]).normalized()
            a=tangent.cross(side if tag=='Hanger' else axis).normalized()
            if tag=='Hanger': a*=2.6
            b=tangent.cross(a).normalized()
            loop=ring(5,lambda t:c+radius*(a*cos(t)+b*sin(t)))
            if prev:join(prev,loop,tag,True)
            else:cap(loop,tag)
            prev=loop
        cap(prev,tag)
    prev=None
    for h,r,tag in [(-568,1.9,'Steel'),(-553,6.7,'Steel'),(-466,13,'Steel'),(-463,12,'Steel'),
                    (-69,14,'Leather'),(-65,16,'Steel'),(-50,16,'Hanger'),(-47,15,'Steel'),
                    (-22,15,'Leather'),(-16,17,'Steel'),(1,17,'Steel'),(6,13,'Steel'),
                    (13,13,'Steel'),(20,12,'Leather'),(89,10,'Leather'),(94,13,'Steel'),
                    (99,10,'Steel'),(107,16,'Steel'),(119,17,'Steel'),(128,12,'Steel'),(132,5,'Steel')]:
        loop=ring(8,lambda t:point(r*cos(t),r*sin(t),h))
        if prev:join(prev,loop,tag,True)
        else:cap(loop,tag)
        if h in (-466,-463,-65,-50,-47,-22,1,13,89,99):sharp(loop,True)
        prev=loop
    cap(prev,'Steel')
    # Guard ring and swept bow.
    rod([(20.1,0,0),(34,-13,1),(32,-30,4),(12,-42,7),(-11,-43,10),(-30,-31,9),
        (-39,-8,6),(-37,18,1),(-22,36,-4),(3,39,-7),(23,29,-5),(31,14,-4),(18,6,-3)],4.2,'Steel')
    rod([(-18,1,-9),(-39,2,-13),(-56,0,1),(-59,-2,26),(-53,-3,54),(-39,-2,78),
         (-23,0,92),(-15.8,2,96)],4.7,'Steel')
    rod([(180,-47,955),(167,-43,974),(158,-37,1012),(145.8,-39,1065)],5,'Hanger')
