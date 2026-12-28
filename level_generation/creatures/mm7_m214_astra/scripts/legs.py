from figure import *

def legs(waist):
    prev=waist
    for j,(z,w,f,b,e,l) in enumerate([(1012,137,108,102,42,18),(995,143,112,112,38,24),
            (964,154,109,124,27,30),(934,163,103,121,22,32),(905,167,98,113,16,33)]):
        row=rail([(0,-f,z-57+10*j),(e-7,-f+1,z-53+10*j),(e,-f+3,z-49+10*j),
                  (.64*w,-.88*f,z-27+6*j),(.86*w,-.59*f,z),
                  (w-6,-l,z+1),(w-4,-l+6,z+1),(w,0,z+1),(w-4,l-6,z+1),(w-6,l,z+1),
                  (.88*w,.62*b,z+7),(.72*w,.87*b,z+4),(.53*w,b,z+3),(.25*w,.97*b,z+1),
                  (0,.86*b,z)])

        join(prev,row,'Edge' if j<2 else 'Trousers')
        prev=row
    prev+=rail([(0,62,888),(0,21,882),(0,-26,881),(0,-69,879)])
    for j,(z,x,y,w,r,l,fold,skew) in enumerate([
        (862,88,5,84,102,36,4,14),(797,95,6,84,98,36,-2,7),(731,102,3,83,93,34,2,4),
        (669,109,-2,80,89,32,1,0),(619,114,-8,78,87,30,2,9),
        (586,120,-13,80,87,27,-2,20),(568,125,-14,77,85,26,4,8),
        (548,130,-12,78,83,25,2,-14),(525,135,-6,76,82,25,-2,-18),
        (503,139,1,76,81,25,3,6),(480,144,8,76,82,27,1,13),
        (428,154,21,75,82,30,1,6),(365,167,25,74,79,29,1,0),
        (304,177,22,73,76,28,-1,0),(249,185,20,74,75,29,0,0),
        (248,185,20,67,68,27,0,0)]):
        row=[]
        taper=np.interp(z,[248,340,420,500,583,725],[.71,.72,.81,.85,.882,1])
        w*=taper
        r*=taper
        l*=taper
        a0=np.arcsin(l/r)
        angles=[*np.linspace(-pi/2,-a0,4),-a0+6/r,0,a0-6/r,*np.linspace(a0,pi/2,4),
                *np.linspace(pi/2,1.5*pi,7)[1:-1]]
        for k,a in enumerate(angles):
            c,s=cos(a),sin(a)
            wrinkle=fold*(.25+.75*s*s)*cos(.35+c)
            tear=[6,2,12,-21,-16,-7,11,8,2,-17,9,27,-4,-12,1,5][k] if j>=14 else 0
            row.append(xyz((x+(w+wrinkle)*c,y+(r+wrinkle)*s,z+tear+skew*c+s*fold)))
        if 11<=j<=14:
            panel(prev[3:8],row[3:8],Vector((1,0,0)))
            join(prev[7:]+prev[:4],row[7:]+row[:4],'Trousers')
        else:
            join(prev,row,'Trousers',True)
        if j==0: fair(prev[1:14],.37,2)
        if j==10: fair(range(row[0]-7*16,row[0]),.24,2)
        prev=row
    for z,x,y,w,r in [(260,185,20,35,39),(212,189,17,29,33),(133,195,11,26,34),(92,196,10,31,37),(72,196,5,30,47)]:
        row=ring(12,lambda a:(x+w*sin(a),y-r*cos(a),z))
        join(prev,row,'Trousers' if z==260 else 'Foot',True)
        prev=row
    # Turn the ankle opening into a heel, instep, then a continuous forefoot.
    heel=prev[3:10]
    instep=prev[9:]+prev[:4]
    for j,(z,w,d) in enumerate([(48,33,52),(19,35,59),(3,34,55),(0,31,45)]):
        row=[xyz((196+w*cos(a),3+d*sin(a),z)) for a in np.linspace(0,pi,7)]
        join(heel,row,'Foot')
        if j==0: left=[row[-1]]; right=[row[0]]
        else: left.append(row[-1]); right.append(row[0])
        heel=row
    prev=instep+right+heel[1:-1]+left[::-1]
    # The toe pads share webs and sole. Grooves fade into the ball of the foot.
    for y,x,w,h,b in [(-55,194,38,61,6),(-94,191,47,45,2),(-123,191,51,36,0)]:
        row=ring(24,lambda a:(x-w*cos(a),y,b+h*(.5+.5*np.sign(sin(a))*abs(sin(a))**.61)))
        join(prev,row,'Foot',True)
        prev=row
    for j,(y,h,z) in enumerate([(-141,29,0),(-165,25,0),(-189,20,2),(-195,12,6)]):
        top=[]; bottom=[]
        for i,x in enumerate([141,145,155,165,169,173,180,187,190,194,199,205,208,211,216,221,223,226,231,236,239]):
            u=i/20
            groove=[.68,.94,1,.96][i%4]
            weight=[.43,.89,1,1][j]
            length=(26*u**2+4*(i%4==0)-3*sin(u*3.14))*weight
            mid=(h*.5+z)*(1-.29*u)
            thick=h*.5*(1-.29*u)*((1-weight)+groove*weight)
            if i in (0,20): thick*=.62
            x+=2*j*(.5-u)
            top.append(xyz((x,y+length,mid+thick)))
            bottom.append(xyz((x,y+length,max(0,mid-thick))))
        row=top+bottom[::-1]
        if j: join(prev,row,'Foot',True)
        else:
            join(prev[:13],row[:22],'Foot')
            join(prev[12:]+prev[:1],row[21:]+row[:1],'Foot')
        prev=row
    join(top,bottom,'Foot')
