"""Tapered gaiters and inset cross-laced breeches."""
from figure import *

def boot(top):
    prev=top
    for j,(z,x,y,w,b) in enumerate([(158,193,10,47,50),(151,193,10,49,53),
                           (119,195,9,47,54),(114,195,8,41,49),(97,196,-1,42,59)]):
        row=[]
        for i in range(16):
            a=tau*i/16
            lift=9*cos(2*a)-8*sin(a) if j in (2,3) else 0
            row.append(xyz((x+w*sin(a),y-b*cos(a),z+lift)))
        join(prev,row,['Edge','Cuff','Boot','Edge','Boot'][j],True)
        if j in (0,2,3): sharp(row,True)
        prev=row
    # Toe box over a raised arch. Front, outside and heel are different radii.
    for j in (0,1,2,4,5):
        row=[]
        for i in range(16):
            a=tau*i/16
            front=max(0,cos(a))
            u=sin(a)
            y=[-26,-51,-62,-63,-63,-63][j]-[86,116,124,127,129,125][j]*cos(a)
            w=[45,48,53,52,55,53][j]+7*front-5*max(0,-cos(a))
            arch=15*exp(-((y+27)/34)**2)
            z=[77-18*front,57-15*front,33-9*front+arch*.48,22-9*front+arch*.63,
               16-6*front+arch*.75,arch if y<0 else 0][j]
            if j==5 and y<-76: z=0
            row.append(xyz((196+u*w-.17*y,y,z)))
        join(prev,row,'Sole' if j>=4 else 'Boot',True)
        if j>=2: sharp(row,True)
        prev=row
    # The heel projects below the arch and the ball rests on the same floor.
    for i in range(8):
        face('Sole',row[-i],row[-i-1],row[i+1],row[i])

def legs(waist):
    prev=waist
    for j,(z,w,f,b,e,l) in enumerate([(1066,107,103,87,46,8),(1054,110,105,90,45,11),
            (1029,125,108,102,42,18),(996,137,111,118,36,26),(965,151,108,124,29,30),
            (938,160,103,121,20,32),(914,166,98,113,13,33)]):
        row=rail([(0,-f,z-23),(e-7,-f+1,z-22),(e,-f+3,z-21),
                  (.64*w,-.88*f,z-11),(.86*w,-.59*f,z),
                  (w-6,-l,z+9),(w-4,-l+6,z+9),(w,0,z+9),(w-4,l-6,z+9),(w-6,l,z+9),
                  (.88*w,.62*b,z+7),(.72*w,.87*b,z+4),(.53*w,b,z+3),(.25*w,.97*b,z+1),
                  (0,.86*b,z)])
        if j<=1:
            join(prev,row,'Seam')
            if j==0: sharp(row)
        else:
            if j<=4: cross(prev[:3],row[:3],Vector((0,-1,0)),'Trousers')
            else: join(prev[:3],row[:3],'Trousers')
            join(prev[2:5],row[2:5],'Trousers')
            face('Trousers',prev[4],prev[5],row[5],row[4])
            if j<=2: join(prev[5:10],row[5:10],'Trousers')
            else: panel(prev[5:10],row[5:10],Vector((1,0,0)))
            join(prev[9:],row[9:],'Trousers')
        prev=row
    prev+=rail([(0,62,903),(0,21,908),(0,-26,909),(0,-69,898)])
    # Leave loops close together at the knee and ankle. The fold crests slope across the grain.
    panel_start=prev[5:10]
    for j,(z,x,y,w,r,l,fold,skew) in enumerate([
        (862,88,5,84,102,36,4,14),(796,95,6,81,91,36,-2,8),(731,102,3,73,81,34,0,0),
        (664,109,-2,64,69,32,1,0),(619,114,-8,56,60,30,1,7),
        (591,120,-13,52,55,27,-4,11),(568,125,-14,50,53,26,4,6),
        (546,130,-12,49,50,25,-4,-6),(525,135,-6,50,50,25,4,-9),
        (503,139,1,49,50,25,-3,-5),(480,144,8,52,52,27,2,10),
        (428,154,27,59,61,29,1,6),(365,167,31,56,60,27,0,0),
        (304,177,29,46,51,25,-1,0),(249,185,23,38,43,21,0,0),
        (218,189,12,35,39,19,5,10),(201,191,12,34,38,18,-4,7),
        (186,192,11,34,37,17,3,-4),(170,193,10,34,36,15,-2,-5),(154,193,10,35,37,14,2,3)]):
        row=[]
        a0=np.arcsin(l/r)
        angles=[*np.linspace(-pi/2,-a0,4),-a0+6/r,0,a0-6/r,*np.linspace(a0,pi/2,4),
                *np.linspace(pi/2,1.5*pi,7)[1:-1]]
        for k,a in enumerate(angles):
            if j in (5,7,9,15,17,19) and 3<k<7: continue
            c,s=cos(a),sin(a)
            wrinkle=fold*(.25+.75*s*s)*cos(.35+c)
            row.append(xyz((x+(w+wrinkle)*c,y+(r+wrinkle)*s,z+skew*c+3*s*fold/3)))
        start=5 if j==0 else 3
        join(prev[:start+1],row[:4],'Trousers')
        if j not in (5,7,9,15,17,19):
            start_f=len(F)
            panel(panel_start,row[3:8],Vector((1,0,0)))
            if len(prev)==13:
                for k,idx in ((start_f+3,4),(start_f+9,3)):
                    name=parts[k]
                    a,b,c=F[k]
                    F[k]=(a,prev[idx],c)
                    face(name,prev[idx],b,c)
            panel_start=row[3:8]
        if j==19: join(panel_start,row[3:5],'Trousers')
        join(prev[(4 if len(prev)==13 else start+4):]+prev[:1],row[4 if len(row)==13 else 7:]+row[:1],'Trousers')
        if j==0:
            fair([i for k,i in enumerate(prev) if k in (1,2,3,11,12,13)],.36,2)
        prev=row
    boot(prev)
