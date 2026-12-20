from mesh import *

def legs(waist):
    start,first=len(V),len(F)
    prev=waist[:15]+[xyz((0,y,822)) for y in (90,46,3,-40,-82)]
    for j,(z,x,w,b,y) in enumerate([
        (804,96,92,114,1),(755,102,88,108,-1),(664,114,83,98,-2),
        (600,123,77,85,-9),(562,127,74,79,-14),(535,131,72,78,-17),
        (508,136,73,73,-12),(471,141,75,73,-4),(419,143,69,69,6),
        (355,145,60,65,13),(330,145,62,66,14),(315,145,65,70,14),
        (310,145,65,70,14),(311,145,46,51,14),(284,146,44,48,13),
        (233,148,37,44,10),(174,151,31,34,8),(120,153,34,35,7),(99,154,37,38,7)]):
        x+=np.interp(z,[0,320,530,805],[10,6,6,1])
        y-=np.interp(z,[0,320,530,805],[-7,-6,3,14])
        w+=np.interp(z,[0,320,530,805],[2,4,0,-1])
        b-=np.interp(z,[0,320,530,805],[0,2,6,9])
        row=[]
        for i in range(12):
            t=tau*i/12
            q=(2.8*sin(4*t+.45*j)+2.6*cos(3*t-.68*j)+2*sin(t*5+.82*j)) if j<12 else 0
            hem=(3.8*sin(t*4)+3*sin(2*t)) if j>=9 else 9*sin(2*t+.45*j)
            row.append(xyz((x+(w+q)*sin(t),y-(b+q)*cos(t),z+hem*(j<14)-14*exp(-((z-320)/98)**2))))
        join(prev,row,'Trousers' if j<11 else 'Roll' if j<14 else 'Shin',True)
        if j in (10,12,13):sharp(row,True)
        prev=row
    foot(prev)
    mirror(start,first,dict(zip(waist[:15],waist[:1]+waist[:14:-1])))

def foot(prev):
    def p(x,y,z):
        return xyz((164+x*.967-y*.251,13+x*.251+y*.967,z))
    # Heel to toe. The exposed dorsal bands share their edges with the leather.
    heel=[prev[i] for i in range(3,10)]
    side=[p(39*cos(pi*i/6),53*sin(pi*i/6),56-7*sin(pi*i/6)) for i in range(7)]
    join(heel,side,'Foot')
    rim=[p(38*cos(pi*i/6),55*sin(pi*i/6),17) for i in range(7)]
    join(side,rim,'Foot')
    right=[rim[0]];left=[rim[-1]]
    last=[side[-1]]+[prev[i] for i in range(-3,4)]+[side[0]]
    for j,(y,w,z) in enumerate([(-40,42,78),(-58,43,72),(-83,46,60),(-107,54,49),(-137,57,45),(-145,57,39)]):
        row=[]
        for i in range(9):
            a=pi*i/8
            offset=0 if j>2 else -8*sin(a)
            row.append(p(-w*cos(a),y+offset,17+(z-17)*sin(a)**.72))
        if j==0:
            face('Foot',rim[-1],last[0],row[0])
            face('Foot',rim[0],last[-1],row[-1])
        join(last,row,'Strap' if j in (2,4) else 'Foot')
        if j in (1,2,3,4):sharp(row)
        left.append(row[0]);right.append(row[-1])
        last=row
    # Five padded toe lobes in one web.
    xs=[-56,-28,-5,17,37,54]
    bottom=[p(x,-148,16) for x in xs]
    top=[p(x,-150,26-3*(i==5)) for i,x in enumerate(xs)]
    join(last,top,'Foot')
    face('Foot',last[0],top[0],bottom[0])
    face('Foot',last[-1],top[-1],bottom[-1])
    for i,(l,r) in enumerate([(46,14),(42,11),(37,10),(30,9),(22,7)]):
        prior=[top[i],top[i+1],bottom[i+1],bottom[i]]
        for k,(u,s) in enumerate([(.35,1),(.85,.94),(1,.57)]):
            row=[]
            for n in range(6):
                a=tau*n/6-pi/6
                row.append(p((xs[i]+xs[i+1])/2+r*s*sin(a),-150-l*u,17+r*.84*(1+s*cos(a))))
            join(prior,row,'Foot',True)
            prior=row
        cap(row,'Foot')
    # A thin welt under the toes, then the continuous ground sole.
    tips=[p(x,-204+27*((x+31)/90)**2,15) for x in xs]
    join(bottom,tips,'Sole')
    contour=rim+left[1:]+bottom[:1]+tips+bottom[-1:]+right[:0:-1]
    sharp(contour,True)
    prior=contour
    for z in (14,0):
        edge=[xyz((154+(V[k].x-154)*1.10,(V[k].y+70)*1.057-70,z)) for k in contour]
        join(prior,edge,'Sole',True)
        sharp(edge,True)
        prior=edge
    centre=p(0,-69,0)
    for i,k in enumerate(edge):face('Sole',k,edge[i-1],centre)
