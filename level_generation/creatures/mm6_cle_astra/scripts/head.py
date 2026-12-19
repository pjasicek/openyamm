"""Sculpted half-face, lid and lip loops. Depth comes from the profile, width from the frontal bust."""
from mesh import *

def lids(edge):
    # Canthi, upper arc, outer corner, and lower arc. Each row moves out from the lid margin.
    def arc(xs,ds,ys):
        return [pt(x,-y,d) for x,d,y in zip(xs,ds,ys)]
    xs=[15.6,17.4,19.5,22,25,28,31,34,37,40,42.5,44.5,46]
    top=arc(xs,[134.1,131.8,129.8,127.6,126.1,125.3,125,125.3,125.9,126.9,128.1,129.5,130.9],
            [86,85.6,85.4,85.1,85,84.8,84.3,83.5,82.5,81,78.4,75.9,73.6])
    low=arc(xs[1:-1],[134.2,134.3,134.5,134.6,135,135.2,135,134.5,133.8,132.8,131.6],
            [85.7,85.4,85.1,84.6,84.2,83.8,83,82,80.4,78,75.5])
    rim=top+low[::-1]
    marks.update(inner=top[0],outer=top[-1],lid_top=top[6],lid_low=low[5],tear=low[1])
    # Sculpt the eye as a convex corneal cap. The upper lid cuts across the iris.
    centre=pt(30.4,-88.4,129.35)
    marks['eye']=centre
    rings=[]
    for radius in (2.18,5.08,5.59):
        ring=[]
        for i,k in enumerate(rim):
            # Sample the true circle up to the two intersections with the upper eyelid.
            a=pi*i/12
            x=-cos(a)*radius
            h=sin(a)*radius
            if radius>3 and i<=12:
                cut=3.10+(radius-5.59)*.72
                alpha=np.arcsin(cut/radius)
                if i<3 or i>9:
                    a=(i*alpha/3 if i<3 else pi-(12-i)*alpha/3)
                    x,h=-cos(a)*radius,sin(a)*radius
                else:
                    x=sqrt(radius**2-cut**2)*(i-6)/3
                    h=cut+.09*(1-((i-6)/3)**2)
            ring.append(pt(30.4+x,-88.4+.12*x+.064*(x*x+h*h),129.35-h))
        if not rings:
            for k in range(0,24,3):
                face('Pupil',centre,ring[k],ring[(k+3)%24])
                face('Pupil',ring[k],ring[k+1],ring[k+2],ring[(k+3)%24])
        else:
            join(rings[-1],ring,'Iris' if radius<5.5 else 'Limbus',True)
        rings.append(ring)
    for k in range(24):
        r=V[rim[k]]
        if k not in (0,1,12):
            # Keep sclera strips fanned outwards around the apex of the cornea.
            r.z+=(-.3 if k>12 else .36)*sin(k*pi/12)**2
    join(ring,rim,'Eye',True)
    # Let the upper lid rest on the cornea and soften the tension at the canthi.
    sharp(rim,True)
    prev=rim
    for j,(dx,dz,dz2,yt,yb) in enumerate([(.5,.35,.38,2.1,1.55),(1,1.15,1.0,2.7,1.9),
                              (1.8,2.7,2.9,1.6,1.4),(2.6,3.8,4.6,-.45,.25),
                              (3,4.8,5.5,.9,.65),(4.5,8,8.5,5.7,2.2)]):
        row=[]
        for i,k in enumerate(rim):
            a=i*pi/12
            x,y,z=V[k]
            x-=dx*cos(a)*(.72 if cos(a)>0 else 1)
            y-=(yt if i<12 else yb)*abs(sin(a))+.47*dx*cos(a)**3
            row.append(xyz((x,y,z+sin(a)*(dz if i<12 else dz2))))
        join(prev,row,'Face',True)
        if j==1:
            parts[-24:-12]=['Lash']*12
            sharp(row[:13])
        if j==3: marks['crease']=row[6]
        prev=row
    join(prev,edge,'Face',True)
    fair(prev,.38,2)
    for v in V[top[0]:centre]:
        d=1750-v.z
        v.z-=1.52*exp(-((d-125)/4)**2-((v.x-31)/14)**2)
        v.z+=.48*exp(-((d-134)/3)**2-((v.x-34)/11)**2)
        v.y+=.8*exp(-((d-125)/8)**2-((v.x-17)/4)**2)

def lips(edge):
    # Paired rings terminate together at the corners, the inner edge is shared by both lips.
    def arc(xs,ds,ys):
        return [pt(x,-y,d) for x,d,y in zip(xs,ds,ys)]
    mid=arc([0,3,6,9,12,15,18,21,23,24.5],
            [194.2,194,193.5,193.5,193.7,193.7,193.8,193.6,193.2,192.5],
            [99,99.2,99,98.2,96.8,94.8,92,88.6,85,82])
    marks.update(corner=mid[-1],seam=mid[0],mouth=mid[5])
    sharp(mid)
    prev=mid+mid[-2::-1]
    for j,values in enumerate([
        ([0,3,6,9,12,15,18,21,23.4,24.9],
         [193,192.6,192.3,192.6,192.7,193,193.1,193,192.7,192.3],
         [102.3,102.2,101.4,100.3,98.6,96.4,93.2,89.3,85,82.4],
         [195.3,195.1,194.9,194.9,195.1,195,194.6,194.2,193.5],
         [100.8,100.8,100.3,99.2,97.8,95.3,92.6,89,85]),
        ([0,3,6,9,12,15,18,21,23.7,25.6],
         [190.7,190.2,189.5,189.9,190.5,191,191.6,192,192,192],
         [104,104,103.6,102.1,99.6,96.9,93.6,89.9,85.7,82.8],
         [198.4,198.2,198,197.6,197,196,195.5,194.6,193.7],
         [102,102,101.4,100,98,95,92,88.8,85.7]),
        ([0,3,6,9,12,15,18,21.4,24.8,26.8],
         [187.5,186.5,185.6,186.3,187.6,188.8,190,190.8,191,191.7],
         [105,105.5,105,102,99.8,96.8,93.5,89.7,86.1,83.8],
         [202.9,202.8,202.4,201.6,200.3,198.8,197.3,195.8,194.3],
         [100,100,99,97.8,95,92.8,91.2,89,86.3]),
        ([0,3,6,9,12,16,20,24,27,29.3],
         [185.8,185,184.4,185,186,187.7,188.7,189.5,190,191.5],
         [103.3,104,103,101,98.7,95.5,92.2,88.5,86,84],
         [205,205,204.5,203.5,202.4,201,199,197.3,195.3],
         [96.4,96.6,96.2,95,93,91.3,89,87.2,85.7])
    ]):
        x,d,y,l,b=values
        row=arc(x,d,y)+arc(x[:-1],l,b)[::-1]
        join(prev,row,'Lip' if j<3 else 'Face')
        if j==2:
            marks.update(cupid=row[2],lip_top=row[0],lip_bottom=row[-1],lip_side=row[5])
        if j==1: marks.update(upper=row[0],lower=row[-1])
        prev=row
    join(prev,edge,'Face')
    for v in V[mid[0]:]:
        v.z-=.64*(v.x/25)**2
        v.y-=2.2*exp(-(v.x/13)**2)
        v.z+=.16*(v.z-1556)*exp(-(v.x/17)**2)

def face_grid():
    # The nose bridge fans into the forehead. Narrow columns follow the alar rim beneath the tip.
    rows=[]
    def line(d,depth,widths=None,offset=()):
        if widths is None:
            widths=[0,4,8,12,16,20,25,32,39,46,52,58,62,65,66]
        r=len(rows)
        rows.append([None if (2<r<6 and 3<i<11 or 16<r<20 and i<7) else
                     pt(x,-y,d+(offset[i] if i<len(offset) else 0))
                     for i,(x,y) in enumerate(zip(widths,depth))])
    line(92,[105,105,104.7,104,103.4,102,100,96,91,84,76,65,51,32,14])
    line(101,[108,108,107.6,107,106,104.5,102.4,99,94,86,77,66,50,31,13])
    line(110,[107,106.7,106,104,102,100,98.7,95.7,91,84,75,64,49,31,12],
         offset=[1,1,1,2,2,1,0,-1,-2,-2,-1])
    line(120,[104,102,96,91,0,0,0,0,0,0,0,61,48,30,11])
    line(132,[103.5,101,93,89,0,0,0,0,0,0,0,63,50,32,10])
    line(141,[109,104.5,95.3,90,0,0,0,0,0,0,0,68,54,34,9])
    line(148,[113,109,99.5,94,90.6,89.5,88,87,86.5,84,78,71,57,36,8])
    line(154,[116.8,114,104,97.4,93.4,92.8,92.9,91,88,84,79,71,57,36,8],
         [0,4.6,8,12.4,16,20,25,32,39,46,52,58,62,65,66])
    line(160,[120,118,112,105,101,98,95,93.3,91.2,88,83,77,67,53,33,8],
         [0,4,7,9,12.3,15.4,17,20,25,32,39,46,52,57,62,65])
    line(165,[120.5,119,115,111,108,104,98,93.8,92,88,83,76,65,51,32,8],
         [0,4,6.8,9.3,12,15.8,17.1,20,25,32,39,46,52,57,62,64])
    line(168,[117.5,116,112,109,107,104,98,93.7,91.5,87.5,82,75,64,50,31,7],
         [0,4,6,9,12,15.8,17.3,20,25,32,39,46,52,57,61,63], [0,0,0,-1,-1,0,0])
    line(170,[114.5,113,109,107.5,105.7,103,98,93.8,91.3,87.3,82,74,63,49,30,7],
         [0,3.3,6,9.4,12.9,15.8,17,20,25,32,39,46,52,57,61,63], [1,1,0,-1,-.8,0,0])
    line(172,[111.5,109,103.6,101.5,102.6,100.5,96,93,91,87,81,73,62,48,29,6],
         [0,3.5,6,9.4,12.8,15.5,16.9,20,25,32,39,46,52,57,61,63], [1.7,1,-1,-5,-2,0,0])
    line(174,[107,106,104,102,100.8,97.4,94.6,93,90.5,86.6,81,73,61,47,28,5],
         [0,3,6,9.4,12.5,15,16.8,20,25,32,39,46,52,57,61,63], [1,.6,-.6,-1.8,-1.7,-1,0])
    line(176,[103.3,103.5,102,100,98,96,94,92,90,86,80,72,60,46,28,4],
         [0,3,6,9,12.2,15,17,20,25,32,39,46,52,57,61,63])
    line(178,[102,102.5,101,98.8,96.8,94,91.8,89.5,85.7,79,71,59,46,27,3],
         [0,3,6,10,14,18,22,26,32,39,46,52,57,61,63])
    line(181,[102.5,103,101,98.8,96.3,93,90,86,82,78,70,58,45,26,2],
         [0,4,8,12,16,21,26,31,36,40,46,52,57,61,63],[0,0,0,0,0,1,2,3,2,1])
    for d,ys in [(188,[84,81,76,68,56,43,24,1]),(193,[83,79,73.6,66,54,40,21,0]),
                 (201,[81,76,71,62,50,37,19,-1])]:
        line(d,[0]*7+ys,[0]*7+[32,36,41,46,51,56,60,62],
             [0]*7+[0,0,0,0,0,-1,-2,-4])
    line(209,[95,95,94.6,93,91,88,84,79,74,68,60,49,35,18,-1],
         [0,4,8,12,17,22,27,31,35,39,44,49,54,58,60],[0,0,0,0,-1,-2,-3,-5,-5,-5,-5,-6,-7,-9,-10])
    line(216,[99,98.7,98,96,93,89,84,78,73,67,59,48,35,18,0],
         [0,4,8,12,17,22,27,31,35,39,43,48,52,55,57],[0,0,0,0,-1,-2,-3,-5,-6,-7,-8,-9,-10,-12,-14])
    line(224,[98,97.8,97,95,91.4,86,80,74,68,62,55,46,34,18,1],
         [0,4,8,12,17,22,26,30,34,38,42,46,50,52,54],[0,0,0,-.3,-1,-3,-5,-7,-9,-11,-13,-14,-16,-18,-20])
    line(230,[92,91.7,91,89,85,80,74,68,62,56,49,42,32,17,1],
         [0,4,8,12,17,21,25,29,33,37,40,43,46,48,50],[0,0,-.3,-.8,-2,-4,-6,-8,-10,-12,-14,-16,-18,-20,-22])
    line(232,[87,86.8,86,84,81,76,68,62,55,48,42,35,27,15,1],
         [0,4,8,12,16,20,24,28,32,35,38,41,43,45,46],[0,0,0,-.5,-1,-3,-5,-7,-9,-11,-13,-15,-17,-18,-19])
    line(231,[66,65.8,65,64,62,59,55,51,46,40,34,28,20,12,1],
         [0,4,8,12,16,20,24,28,31,34,37,39,41,42,43],[0,0,0,0,-.5,-1,-2,-3,-4,-5,-6,-7,-8,-9,-10])
    # The upper brow follows the supraorbital rim, tapering into the temple.
    brow=[]
    for i,(x,d,w,y) in enumerate([(12,114,0,100),(15,113.8,2.1,100),(20,113.4,3.05,99),
                                  (27,112.3,3.2,96.5),(35,111,3.25,92.2),(42,110.2,3.1,86.4),
                                  (48,110.9,2.25,79),(54,114,0,68)],3):
        V[rows[2][i]]=Vector((x,-y,1750-d-w))
        brow.append(pt(x,-y+.4,d-w) if w else rows[2][i])
    marks.update(brow_base=rows[2][8],brow_start=brow[1],brow_lower=rows[2][4])
    marks.update(brow_inner=rows[2][3],brow=brow[5],brow_end=brow[-1],brow_mid=rows[2][6])
    join(brow,rows[2][3:11],'Brow')
    join(rows[1][3:11],brow,'Face')
    for r,(a,b) in enumerate(zip(rows,rows[1:])):
        if len(a)!=len(b):
            join(a[:len(a)-9],b[:len(b)-9],'Face')
            a,b=a[-10:],b[-10:]
        for i in range(len(a)-1):
            ids=a[i:i+2]+b[i:i+2][::-1]
            if None in ids or (r==1 and 3<=i<10): continue
            border=(10,10,11,12,13,14)
            if r<5 and i==border[r] and border[r]!=border[r+1]:
                face('Hair',ids[0],ids[1],ids[2])
                face('Face',ids[0],ids[2],ids[3])
            else:
                face('Hair' if r<5 and i>=border[r] else 'Face',*ids)
    # A two-edge taper rounds the lower end of the sideburn.
    for j,f in enumerate(F):
        if set(f)=={rows[4][-2],rows[5][-2],rows[5][-1]}:
            parts[j]='Hair'
    lids([rows[4][3],rows[3][3]]+rows[2][3:12]+[rows[r][11] for r in (3,4,5)]
         +rows[6][11:2:-1]+[rows[5][3]])
    lips(rows[16][:8]+[rows[r][7] for r in (17,18,19)]+rows[20][7::-1])
    marks.update(nose=rows[9][0],chin=rows[24][0],bridge=rows[4][2],root=rows[4][0],
                 radix=rows[3][0],dorsum=rows[6][0],supratip=rows[8][0],alar=rows[10][6],
                 nostril=rows[11][3],columella=rows[13][0],wing=rows[9][5],philtrum=rows[16][0],
                 chin_tip=rows[22][0],sulcus=rows[20][0],jaw_neck=rows[25][0],jaw=rows[20][-2],
                 cheek=rows[7][9],temple=rows[4][12],browbone=rows[2][0],cheek_edge=rows[7][-3])
    return rows

def soften(rows):
    # Spread the dense nose rows away from the cheeks and blend brow and chin into the orbital planes.
    outside=[r[i] for j,r in enumerate(rows) if 5<=j<len(rows)-1 for i in range(1,len(r)-1)
             if r[i] is not None and (i>=len(r)-8 or j>=20)]
    fair(outside,.48,5)
    fair([rows[j][i] for j in (1,2,3,4,5) for i in (1,2,3)],.4,2)
    fair([rows[j][i] for j in (3,4,5,6) for i in (11,12,13)],.33,2)
    fair([i for r in rows[7:16] for i in r[1:7]],.16,1)
    # The nasolabial loop runs outside the ala to the outer lip ring and around the chin.
    for j in range(8,15):
        V[rows[j][7]].x=18.9+(j-8)*.55
    for v in V[:rows[-1][-1]+1]:
        x,y,z=v
        d=1750-z
        if d>=150:
            v.x-=3.9*exp(-((d-197)/30)**2)*(x/63)**3
        if y>-57: continue
        v.y+=2.9*exp(-((x-18-(d-170)*.66)/3)**2-((d-176)/13)**2)
        v.y-=2.2*exp(-((x-4)/2.6)**2-((d-181)/4.3)**2)
        v.y-=1.4*exp(-((x-44)/15)**2-((d-152)/13)**2)
        v.y+=1.3*exp(-((d-156)/6)**2-((x-31)/16)**2)
        v.y-=4.3*exp(-(x/20)**2-((d-222)/9)**2)
        v.y-=2*exp(-((x-13)/4)**2-((d-166)/4)**2)
        if 160<=d<=174 and x<17: v.x*=1.02
    # Hold the underside of the jaw until the curve turns down to meet the throat.
    for k in rows[-1][:10]:
        v=V[k]
        v.y+=10*exp(-(v.x/22)**2)
        v.z+=2.6*exp(-(v.x/22)**2)
    for k in rows[-2][1:8]:
        v=V[k]
        v.y-=3*exp(-(v.x/17)**2)
    # Blend the bridge and brow into the sockets, then shape the chin and cheek planes.
    for i,v in enumerate(V):
        x,y,z=v
        d=1750-z
        if y>-48: continue
        v.y-=2.8*exp(-(x/9)**2-((d-110)/9)**2)
        v.y+=3.8*exp(-((x-40)/16)**2-((d-154)/12)**2)
        v.y-=4.6*exp(-(x/8)**2-((d-180)/7.5)**2)
        v.y-=2.8*exp(-(x/13)**2-((d-200)/18)**2)
        v.y-=3*exp(-(x/18)**2-((d-224)/6)**2)
        v.y-=2*exp(-((x-12)/4)**2-((d-164)/4)**2)
        v.z-=.92*exp(-((x-14)/9)**2-((d-118)/4)**2)
        v.z-=.8*exp(-((x-7)/6)**2-((d-186)/4)**2)
    # Round the alar wings, carve the nostril rim and define the lip columns.
    for i in [2,3,4]:
        V[rows[12][i]].y+=2.8
        V[rows[12][i]].z+=1
        V[rows[11][i]].z-=1.1
    for j in (9,10,11,12):
        V[rows[j][5]].y-=1.8
    # Arch the nostril rather than cutting a long slit under each wing.
    for j in (10,11,12):
        V[rows[j][4]].x-=.85
        V[rows[j][3]].x-=.7
    V[rows[11][3]].z+=1.35
    V[rows[11][2]].z-=.3
    V[rows[11][4]].z-=.6
    V[rows[12][3]].z+=.4
    V[rows[10][5]].y-=1.1
    fair([i for r in rows[8:15] for i in r[1:8]],.24,2)
    for k in rows[1][1:11]:
        v=V[k]
        v.y+=3*exp(-((v.x-40)/16)**2)


def sculpt(rows):
    # Rebuild the mandible, orbital shelf, nasal projection and chin in the male profile.
    for v in V:
        x,y,z=v
        d=1750-z
        def fall(a,r): return exp(-((d-a)/r)**2)
        v.x+=x*(.065+.18*fall(215,39))*(x/65)**2
        if x>0:v.x+=.7*fall(190,18)*exp(-((x-25)/9)**2)
        v.y-=5.9*fall(161,16)*exp(-(x/13)**2)
        v.y-=3.9*fall(112,12)*exp(-(x/37)**2)
        v.y-=4.2*fall(196,38)*exp(-((x-32)/26)**2)
        v.y-=6*fall(215,18)*exp(-(x/20)**2)
        v.y+=3.8*fall(91,13)*exp(-(x/39)**2)
        v.y-=3.9*fall(184,25)*exp(-(x/34)**2)
        v.y+=3*fall(109,7)*exp(-(x/18)**2)
        v.y-=2*fall(132,9)*exp(-(x/11)**2)
        v.x-=3.1*fall(125,12)*exp(-((x-47)/7)**2)*min(1,x/20)
        v.x-=4.2*fall(201,29)*exp(-((x-59)/12)**2)*min(1,x/20)
        v.z+=3.8*fall(163,13)+3.6*fall(194,14)+5.2*fall(220,7)
        v.z-=(3.8*fall(112,6)+1.4*fall(107,9))*exp(-(x/37)**4)
        v.z+=4.2*fall(130,20)+4.8*fall(184,25)+2.5*fall(161,10)
        v.z+=4*fall(212,18)*(x/63)**2
        v.z+=3.0*fall(199,5)*exp(-(x/13)**2)
        v.y+=2.1*fall(197,6)*exp(-(x/9)**2)
        v.y+=3.8*fall(181,13)*exp(-(x/14)**2)
        v.y+=3.9*fall(158,9)*exp(-((x-17)/3)**2)
        v.y-=3*fall(219,8)*exp(-(x/16)**2)
        v.y+=1.2*fall(198,11)*exp(-((x-56)/4)**2)
        v.z-=2.2*fall(198,13)*exp(-((x-56)/6)**2)
    for j in range(5,26):
        v=V[rows[j][-1]]
        v.y=-20+.38*(j-5)
        v.x=float(np.interp(j,[5,9,16,19,21,23,25],[69,69,66,64,62,57,51]))
    # Front hairline and temple. The short taper ends just in front of the ear.
    hairline=[]
    for i,k in enumerate(rows[0][:11]):
        x=V[k].x
        hairline.append(pt(x*.94,-100+25*(i/10)**3,68-9*sin(pi*i/10)+3*(i/10)**4+1.6*sin(i*1.6)))
    join(hairline,rows[0][:11],'Face')
    for j,seq in enumerate([
        [(55,-69,81),(60,-61,86),(66,-53,91),(70,-45,97),(72,-37,102)],
        [(56,-65,95),(62,-58,96),(68,-50,101),(72,-41,106),(74,-33,111)],
        [(60,-55,115),(67,-45,111),(71,-36,116),(71,-24,117)],
        [(64,-44,120),(70,-33,125),(70,-26,126)],
        [(68,-30.5,136.5),(70,-24.5,136)],[(69,-25.6,143.5)]]):
        for k,(x,y,d) in zip(rows[j][-len(seq):],seq):
            V[k]=Vector((x,y,1750-d))
    V[rows[5][-2]]=Vector((68,-36,1609))
    sharp(hairline[:9])
    marks.update(widow=hairline[0],recession=hairline[8],burn=rows[5][-1],jaw=rows[21][-2])
    return hairline+rows[0][10:]

def ear(rows):
    # Ear root shares the entire side wall from the temple to the angle of the jaw.
    bridge=[pt(x,y,d) for x,y,d in [(72,-13,114),(73,-2,111),(73,11,111),(72,22,116),
              (71,28,126),(70,30,141),(68,30,154),(66,28,166),(64,23,175),(64,16,182)]]
    edge=[rows[j][-1] for j in range(3,18)]+bridge[::-1]+[rows[2][-1]]
    # Each contour traces the crus, tragus, notch, lobe, helix and upper root.
    # Depths in the second table give the antihelix two arms around the triangular fossa.
    outline=[(-11,122),(-10,132),(-13,142),(-13,151),(-15,158),(-13,166),(-7,170),
             (0,169),(6,162),(14,155),(19,146),(21,135),(19,125),(14,117),(6,114),(-4,115)]
    bowl=[(-6,131),(-1,134),(-9,141),(-7,147),(-10,153),(-6,155),(-1,152),(2,153),
          (7,153),(10,149),(11,143),(10,138),(7,133),(5,128),(2,126),(-2,128)]
    relief=[
        [0,0,1,1,2,2,2,2,4,4,5,5,5,5,4,3],
        [4,5,6,6,5,7,8,7,9,10,11,12,12,11,10,7],
        [5,6,7,5,6,8,9,7,9,9,9,9,9,8,9,7],
        [4,6,9,7,5,7,8,6,7,6,6,5,4,4,5,6],
        [6,10,11,8,4,5,8,9,11,12,12,11,11,10,6,8],
        [3,2,3,2,0,2,5,5,4,4,4,4,4,4,3,4]]
    prev=edge
    for j,s in enumerate([0,.09,.22,.38,.65,.89]):
        row=[]
        for i,((a,b),(c,d)) in enumerate(zip(outline,bowl)):
            y=a+(c-a)*s
            depth=b+(d-b)*s
            x=69+.33*y+relief[j][i]-.26*max(0,depth-148)
            y-=2.2*max(0,1-(depth-132)/40)
            row.append(pt(x,y,depth))
        if not j:
            join(prev[:15],row[:7],'Ear')
            join(prev[14:]+prev[:1],row[6:]+row[:1],'Hair')
            for n in range(len(F)-12,len(F)):
                if rows[17][-1] in F[n]:parts[n]='Ear'
            # Round the temple into the upper root in place of the rectangular notch.
            for n in range(len(F)-26,len(F)):
                if rows[3][-1] in F[n] and row[0] in F[n]:parts[n]='Hair'
        else:join(prev,row,'Ear',True)
        prev=row
        if j==1:
            marks.update(ear_top=row[14],ear_bottom=row[6],helix=row[11])
        if j==4: marks.update(antihelix=row[11],tragus=row[2])
    centre=pt(68,-1,144)
    marks['concha']=centre
    for k in range(16):
        face('Ear',row[k-1],row[k],centre)
    fair(range(row[0]-80,centre),.28,2)
    marks.update(chin_arc=rows[22][5],jaw_angle=rows[21][-2],malar=rows[7][10])
    back=bridge[-1]
    nape=[pt(x,y,d) for x,y,d in [(63,27,184),(58,38,187),(49,47,194),(39,53,198),
            (28,57,201),(15,59,202),(0,60,205)]]
    prev=[rows[17][-1],back]+nape
    for j in (19,21,23,25):
        row=[rows[j][-1]]
        for k in range(1,9):
            a=pi*k/16
            d=1750-V[row[0]].z
            row.append(pt((66-(j-17)*1.6)*cos(a),59*sin(a),d+(204+(j-19)*2.4-d)*sin(a)))
        join(prev[1:],row[1:],'Neck')
        join([rows[j-2][-1],rows[j-1][-1],rows[j][-1]],[prev[1],row[1]],'Face')
        prev=row
    fair([i for i in range(nape[-1]+1,len(V)) if V[i].x>.1]+[k for r in rows[17:] for k in r[-3:]],.48,4)
    return [rows[1][-1],rows[2][-1]]+bridge+nape,rows[-1]+prev[1:]

def crown(edge):
    # Distribute rings from the irregular hairline onto a swept dome, thinning toward the whorl.
    # The temple already carries hair pigment. Keep its transition continuous into the crown.
    sharp(edge[:9])
    prev=edge
    free=[]
    widths=[0,12,28,48,72,96,116,137,156,179,207]
    radii=[0,47,68,81,88,90,90,87,82,73,55]
    depths=[0,51,78,97,108,109,107,101,93,81,60]
    angles=np.unwrap([np.arctan2(V[i].x,-V[i].y-8) for i in edge])
    for j in range(1,15):
        n=31 if j<8 else [28,25,22,18,14,10,6][j-8]
        row=[]
        t=j/15
        for k in range(n+1):
            u=k/n
            idx=u*(len(edge)-1)
            p=V[edge[int(idx)]].lerp(V[edge[min(len(edge)-1,int(idx)+1)]],idx%1)
            a0=np.interp(idx,range(len(edge)),angles)
            a=a0+(u*pi-a0)*t**1.25
            d0=1750-p.z
            d=d0*cos(t*pi/2)**1.62
            rx=np.interp(d,widths,radii)
            ry=np.interp(d,widths,depths)
            s,c=sin(a),cos(a)
            target=Vector((rx*s,-8-ry*c,1750-d))
            # Roll up off the forehead and thin out above the ears.
            mix=min(1.,j/(3.2+1.6*max(0,-c)))
            v=p.lerp(target,mix**.67)
            if k in (0,n):v.x=0
            row.append(xyz(v))
        join(prev,row,'Hair')
        prev=row
        free.extend(row[1:-1])
    mid=[prev[0]]+[pt(0,y,0.3+(y+8)**2*.009) for y in (-15,-7,1)]+[prev[-1]]
    join(prev[1:-1],mid,'Hair')
    fair(free,.46,4)
    return free

def portrait():
    rows=face_grid()
    soften(rows)
    front=sculpt(rows)
    back,neck=ear(rows)
    crown(front+back)
    # Carry the hair down the occiput. Two short returns form the central lock.
    nape=back[-7:]
    low=[nape[-1]+1+8*j for j in range(4)]
    for j,f in enumerate(F):
        if parts[j]!='Neck':continue
        if nape[0]<=min(f) and max(f)<=low[0]+7 or low[0]+2<=min(f) and max(f)<=low[1]+7:
            parts[j]='Hair'
    ids=mirror(0,0)
    for k,i in list(marks.items()):
        if ids[i]!=i:marks[k+'_R']=ids[i]
    hair={i for name,f in zip(parts,F) if name=='Hair' for i in f}
    interior=hair-{i for name,f in zip(parts,F) if name!='Hair' for i in f}
    # Blend the central facial planes and the underside of the jaw across the welded midline.
    fair([i for i,p in enumerate(V) if abs(p.x)<22 and p.y<-96 and
          (1519<p.z<1541 or 1629<p.z<1660)],.43,3)
    fair([i for i,p in enumerate(V) if 49<abs(p.x)<68 and p.y<-39 and
          1525<p.z<1592],.34,3)
    fair([i for i,p in enumerate(V) if abs(p.x)<24 and p.y<-98 and
          1548<p.z<1572 and abs(p.z-1563)>2],.21,2)
    transitions(rows,ids,front,interior,nape,low)
    # Round off the end of the sideburn and give the short nape locks their own tips.
    def tip(a,b,t,offset):
        point=xyz(V[a].lerp(V[b],t)+Vector(offset))
        both=[j for j,f in enumerate(F) if a in f and b in f]
        assert len(both)==2
        for j in both:
            f=F[j]
            i=next(i for i,v in enumerate(f) if {v,f[(i+1)%len(f)]}=={a,b})
            f=f[i:]+f[:i]
            F[j]=(f[0],point,f[-1])
            face(parts[j],point,f[1],f[2])
            if len(f)==4:face(parts[j],point,f[2],f[3])
    for s in (1,-1):
        def at(k):return k if s==1 else ids[k]
        tip(at(rows[5][-1]),at(rows[4][-1]),.32,(s*.17,.66,-1.1))
        tip(at(rows[5][-1]),at(rows[5][-2]),.47,(0,0,-.8))
        for i,depth in [(2,2.7),(3,2.35),(5,2.1)]:
            k=low[1]+i
            tip(at(k),at(k+1),.47+.16*s,(.42*s,.42,-depth+.5*s))
    # Longer face above the lids. Keep the nose long, level the mouth, broaden the angle of the jaw.
    for i,v in enumerate(V):
        x,y,z=v
        u=abs(x)
        d=1750-z
        v.z+=np.interp(d,[0,45,85,110,125,155,167,186,215,232],[0,2,4,7,8,5,4,3,1,0])*np.clip((-y+20)/50,0,1)
        v.x*=1-.047*exp(-((d-120)/36)**2)+.052*exp(-((d-209)/35)**2)
        v.y-=2.2*exp(-((d-148)/17)**2-(u/11)**2)
        v.y+=2.7*exp(-((d-112)/21)**2-(u/22)**2)
        v.z-=1.38*exp(-((d-186)/14)**2-((u-26)/11)**2)
        # Recess the upper ear into the swept wings, tapering to the exposed lobe.
        lobe=np.clip((y+56)/39,0,1)*np.clip((38-y)/19,0,1)
        v.z-=lobe*20*exp(-((d-110)/42)**2)
        v.y-=lobe*3*exp(-((d-130)/37)**2)
        if i in hair and d>180 and y>5:
            v.z-=19*min(1,(d-180)/22)*min(1,(y-5)/28)
        if d>201 and y>5 and i not in hair:
            v.z-=19*min(1,(y-5)/28)
        if i not in interior:continue
        f=np.clip((-y-46)/44,0,1)
        temple=np.clip((y+93)/64,0,1)
        t=np.clip((145-d)/52,0,1)
        v.x+=x*temple*((.015+.25*np.clip((d-43)/60,0,1))*t+.44*np.clip((y-8)/28,0,1)*(1-t))
        v.y+=24*np.clip((y-15)/42,0,1)*exp(-((d-145)/77)**2)
        v.z-=7*exp(-(u/10)**2)*np.clip((45-y)/50,0,1)*np.clip((55-d)/25,0,1)
        v.y-=f*(6-6*exp(-(u/9)**2))*exp(-((d-48)/30)**2)
    fair(interior,.37,4)
    # Finish the wings and the fuller, low nape. Open up the bend above the brow.
    for i,v in enumerate(V):
        x,y,z=v
        d=1750-z
        u=abs(x)
        if i in interior:
            v.x+=x*np.interp(d,[0,40,70,102,132,150,170,190,215],[0,0,0,.01,.068,.084,.066,.19,.19])*np.clip((y+33)/56,0,1)
            v.y+=20*exp(-((d-204)/29)**2)-11*exp(-((d-130)/37)**2)*np.clip((abs(x)-32)/38,0,1)*np.clip((y-29)/34,0,1)
            v.x*=1-.09*exp(-((d-135)/38)**2)*np.clip((y-28)/27,0,1)
            v.z-=2.2*exp(-(u/11)**2)*np.clip((63-y)/35,0,1)*np.clip((90-d)/30,0,1)
            v.y+=np.clip((-y-64)/43,0,1)*(6*exp(-((d-44)/17)**2)-11*exp(-((d-71)/18)**2))
        if y<-38:
            v.y-=np.interp(d,[60,90,104,121,145,212,232],[1,3,4,2.2,0,1,1])*np.clip((-y-38)/30,0,1)
            v.z+=2.2*exp(-((d-110)/22)**2)
        if y<-90:v.x*=1-.09*exp(-((d-182)/15)**2)
        if y<-63 and d<90:v.z-=4*np.clip((-y-63)/22,0,1)*exp(-((d-43)/25)**2)
    for k in (marks['burn'],marks['burn_R']):
        V[k].z-=5.4
        V[k].y-=2.65
        V[k].x*=.99
    for side in ('','_R'):
        V[marks['brow_end'+side]].z-=1.4
        V[marks['brow_end'+side]].y+=2.2
    # Subtle lower nape return and an uplift at the centre of each wing.
    for i in interior:
        v=V[i]
        u=abs(v.x)
        v.z+=5*exp(-((u-30)/18)**2)*np.clip((-v.y-50)/43,0,1)
        v.z-=8*np.clip((v.y-32)/34,0,1)*exp(-((v.z-1549)/28)**2)
        v.y-=8*exp(-((v.z-1683)/23)**2)*np.clip((-v.y-66)/40,0,1)
    for k in interior:
        v=V[k]
        v.y-=13*exp(-((v.z-1569)/42)**2)*np.clip((v.y-16)/42,0,1)*np.clip(abs(v.x)/51,0,1)
    for v in V:
        v.z+=5.4*exp(-(v.x/18)**2-((v.z-1697)/17)**2)*np.clip((-v.y-60)/33,0,1)
    # Carry the sideburn around the front of the ear, keeping its tip flush to the cheek.
    for v in V:
        f=exp(-((v.z-1601)/14)**2-((v.y+47)/13)**2)
        v.z-=2.2*f+3.5*exp(-((v.z-1601)/22)**2-((v.y+45)/23)**2)
        v.x*=1-.056*f
        v.y-=2*f
    top=max(v.z for v in V)
    for v in V:
        v.z+=(1750-top)*max(0,(v.z-1670)/(top-1670))
        v.y-=18
    # Take bulk off the wings at ear height. Sweep the tip into the temple.
    hair={k for t,f in zip(parts,F) if t=='Hair' for k in f}
    ears={k for t,f in zip(parts,F) if t=='Ear' for k in f}
    for k,v in enumerate(V):
        x,y,z=v
        t=abs(x)
        if k in hair|ears:
            v.x-=np.sign(x)*(6.4*exp(-((z-1620)/51)**2)*np.clip((t-47)/22,0,1))
        if k in ears:
            v.x+=np.sign(x)*(3.1-5*np.clip((z-1574)/34,0,1))
            v.z-=2.4*np.clip((1587-z)/10,0,1)
        if k in hair:
            w=exp(-((z-1700)/26)**2)*np.clip((-y-84)/26,0,1)
            v.z+=w*(-2.1*exp(-(x/26)**2)-6.3*exp(-((t-21)/14)**2))
            v.y+=w*(3+np.clip((t-5)/10,0,1)*4.3)
            if y>17 and z<1545:
                v.z+=2.7*sin(x*.245+.8)*np.clip((1540-z)/20,0,1)
        if y<-103 and z<1580 and z>1558:
            v.y+=1.35*exp(-((z-1571)/6)**2)*(exp(-(x/2.5)**2)-.7*exp(-((t-4)/2.3)**2))
        if y<-36 and z<1578:
            v.x*=1-.061*exp(-((z-1548)/29)**2)
    fair([i for i,v in enumerate(V) if 1519<v.z<1555 and v.y<-31 and abs(v.x)>24],.42,3)
    # Round the sideburn around the ear and run the nape into shallow uneven tips.
    from outline import hair_edge
    edge=hair_edge(F,parts,V)
    for sign in (-1,1):
        half=[edge[j*sign] for j in range(len(edge)//2+1)]
        for j in range(34,44):
            v=V[half[j]]
            v.z+=1.36*sin(.26*v.x+.7)+.62*cos(.33*v.x)
        for j in (9,10,15,16,17,18,19,20,29,30,31,34,39):
            a,b=half[j:j+2]
            tip(a,b,.5,(0,0,0))
    # Soften the malar plane into the angle of the jaw without moving the lip or eye edges.
    for col in range(2,8):
        for j in range(8,24):
            k=rows[j][-col]
            if abs(V[k].x)<29:continue
            for i in (k,ids[k]):
                x,y,z=V[i]
                lo=V[rows[23][-col]]
                hi=V[rows[7][-col]]
                f=np.clip((z-lo.z)/(hi.z-lo.z),0,1)
                side=lo.x+(hi.x-lo.x)*f+1.6*sin(pi*f)
                V[i].x+=(np.sign(x)*side-x)*.69
    fair([i for i,v in enumerate(V) if 1524<v.z<1591 and -94<v.y<-35 and abs(v.x)>31],.36,3)
    # Turn around the tip in the tangent plane of the temple.
    edge=hair_edge(F,parts,V)
    for sign in (-1,1):
        for i,(x,y,z) in enumerate([
                (60,-59,1616),(59.6,-57.7,1610),(59.5,-56.6,1605),(59.6,-55.65,1602),
                (59.95,-55,1600.5),(60.55,-53.8,1599.5),(61.25,-52.5,1599.1),
                (62,-51,1599.7),(62.6,-49.6,1601),(62.95,-48,1603.5),
                (63.1,-46,1606.9),(63,-43.1,1609.8),(62.7,-39.4,1612)],17):
            V[edge[sign*i]]=Vector((x*sign,y,z))
        for row in rows[7:20]:
            for k in row[-3:]:
                v=V[k if sign==1 else ids[k]]
                t=exp(-((v.y+47)/19)**2)*np.clip((v.z-1566)/27,0,1)
                if k==row[-1] and v.y<-36:v.y=-43
                v.z-=7*t
                v.x+=(sign*60.2-v.x)*t
        for k,x,y,z in [(rows[6][-2],59,-60,1600.5),(rows[6][-1],60,-53.1,1595),
                        (marks['ear_top']-29,64,-37,1602.4)]:
            V[k if sign==1 else ids[k]]=Vector((x*sign,y,z))
    # Reclaim samples from the nested lid, iris and lip contours. Keep all landmarks and the cornea.
    drop={}
    eye=marks['eye']
    for i in range(24):
        drop[eye+49+i]=eye+25+i
        drop[eye+73+i]=eye-24+(i if i<=12 else 36-i)
        drop[eye+121+i]=eye+97+i
        drop[eye+169+i]=eye+145+i
    for j in (0,1,2,3):
        q=marks['seam']+10+j*19
        for i in (1,4,14,17):drop[q+i]=q+i-1
    for i in (1,4):drop[marks['seam']+i]=marks['seam']+i-1
    # Remove redundant samples where the nose grid continues into the cheek and under the helix.
    for j in (9,11,13,16,18):
        for k in range(2,8 if j<16 else 7):
            drop[rows[j][-k]]=rows[j-1][-k]
    for k in range(1,10):drop[rows[1][k]]=rows[0][k]
    for k in range(16):
        i=marks['ear_top']-30+32+k
        drop[i]=i+16
    drop.update({ids[a]:ids[b] for a,b in list(drop.items())})
    old=V.copy()
    V.clear()
    idx={}
    for i,p in enumerate(old):
        if i not in drop:
            idx[i]=len(V)
            V.append(p)
    for k,m in drop.items():idx[k]=idx[m]
    for k,i in list(marks.items()):marks[k]=idx[i]
    topo=list(zip(parts,F))
    parts.clear()
    F.clear()
    for tag,f in topo:face(tag,*(idx[k] for k in f))
    edges=list(creases)
    creases.clear()
    for a,b in edges:
        if idx[a]!=idx[b]:sharp([idx[a],idx[b]])
    return [idx[k] for k in neck+[ids[k] for k in neck[-2:0:-1]]]

def transitions(rows,ids,front,interior,nape,low):
    def symmetric(i,x,y,d):
        V[i]=Vector((x,-y,1750-d))
        V[ids[i]]=Vector((-x,-y,1750-d))

    # Straight nasal bridge, rounded lobule and a shallow labiomental depression.
    midline=[(101,92),(106.2,101),(110.4,112),(108.9,118.6),(105.5,124),
             (113.6,136),(119.2,143),(123.9,150),(126.8,154),(127.4,157.5),
             (126.1,161),(123.1,164),(118.4,166),(113.9,167.6),(112.7,169.5),
             (112.6,172),(113,175)]
    for j,(depth,d) in enumerate(midline):
        row=rows[j]
        p=V[row[0]]
        dy,dz=-depth-p.y,1750-d-p.z
        for k in row:
            if k is None:continue
            v=V[k]
            x=v.x
            f=exp(-(x/(11 if j<8 else 7.5))**2)
            v.y+=dy*f
            v.z+=dz*f
            if j<3:
                v.y-=1.5*exp(-((x-13)/9)**2)
            elif 7<=j<=11 and 0<x<15:
                v.y-=1.7*exp(-((x-7)/4)**2)
            symmetric(k,*[v.x,-v.y,1750-v.z])

    # The lower lip runs almost level to the outer thirds. The corners fan out onto the cheek.
    seam=marks['seam']
    for i in range(10):
        x=[0,3,6,9,12,15,17.4,19.5,21.1,22.7][i]
        b=1-(x/23.25)**2
        y=110-14*(x/23)**1.85
        d=186.7-.28*sin(x*.32)**2+.95*(x/23)**3
        symmetric(seam+i,x,y,d)
        for k,(rise,fall,dy,by) in enumerate([(1.2,1.6,1.6,1.2),(3.1,5.4,4.2,4.9),
                                               (6.2,8.6,4.6,3.55),(8.2,12.7,3.9,-1.7)]):
            q=seam+10+19*k
            xx=x+[.98,2.17,3.8,5.25][k]*(x/26)**3
            depth=y+dy*b-1.6*(xx-x)
            u=rise*(.08+.92*b)+1.55*exp(-((x-5.8)/4.3)**2)*k/3
            if i==9:u=[0,.05,.05,.1][k]
            symmetric(q+i,xx,depth,d-u)
            if i<9:
                symmetric(q+10+i,xx,y+by*b-1.45*(xx-x),d+fall*(.04+.96*b**.64))
    # Fan the mandible out to the angle, then turn under on a separate row.
    for j,(y,d) in enumerate([(107.4,203.5),(110.8,212),(111.2,220),(108.5,226),
                               (101.5,230.6),(63,229)],20):
        for i,k in enumerate(rows[j]):
            x,py,z=V[k]
            f=exp(-(x/28)**2)
            yy=y-(.013 if j!=25 else .008)*x*x
            t=min(1.,x/57)
            dd=d-((j-20)*2+3)*t*t
            symmetric(k,x+max(0,(j-21)*1.3)*t,yy*f-py*(1-f),
                      dd*f+(1-f)*(1750-z+max(0,j-20)*.72))
    extra=[]
    for i,k in enumerate(rows[24]):
        v=V[k].lerp(V[rows[25][i]],.36)
        v.z-=2.2*exp(-(v.x/28)**2)
        v.y-=5.7*exp(-(v.x/20)**2)
        extra.append(xyz(v))
    for k in extra:
        v=V[k]
        ids[k]=xyz((-v.x,v.y,v.z)) if v.x else k
    marks['chin']=extra[0]
    for side in (False,True):
        a,b,c=[[ids[k] if side else k for k in row] for row in (rows[24],extra,rows[25])]
        for j in range(len(a)-1):
            t=(a[j],a[j+1],c[j+1],c[j])
            index=F.index(t[::-1] if side else t)
            f=(a[j],a[j+1],b[j+1],b[j])
            F[index]=f[::-1] if side else f
        join(b,c,'Face')
        face('Face',a[-1],b[-1],c[-1])
    # Fill the lateral cheek in horizontal sections, then fair the transition to the jaw.
    zone=[]
    for j in range(4,23):
        for i,k in enumerate(rows[j]):
            if k is None or k in interior:continue
            x,y,z=V[k]
            if x<22 or y>-16:continue
            if i==len(rows[j])-1:continue
            f=min(1,max(0,(x-31)/19))*min(1,max(0,(z-1545)/22))
            if 6<=j<20:
                d=1750-z
                w=np.interp(d,[137,150,175,195,205],[69,69.5,67.5,64,60])
                r=np.interp(d,[137,150,175,195,205],[86,85.5,84.5,81,79])
                q=((x/w)**2.32+((-y-12)/r)**2.32)**(-1/2.32)
                x*=1+f*(q-1)*.84
                y=(y+12)*(1+f*(q-1)*.84)-12
                symmetric(k,x,-y,1750-z)
            if x>29 and j>=5:zone.extend((k,ids[k]))
    fair(zone,.41,5)
    # The canthi sit under a softly arched brow with a rounded inner end.
    brow=marks['brow_start']
    for j,(x,d,w,y) in enumerate([(13.32,113.17,0,104.4),(16,111.5,1.35,102.3),
                                 (20.8,111.3,2.43,100.6),(27.5,111.0,2.61,97.8),
                                 (35,110.4,2.46,93),(42.5,110.9,1.95,86.4),
                                 (48.5,112.6,.84,78.5),(54,113.92,0,67.1)]):
        symmetric(rows[2][3+j],x,y,d+w)
        if w:symmetric(brow+j-1,x,y+.55,d-w)
    # Restore a circular cornea in the projection after shaping the sockets.
    eye=marks['eye']
    eye_z=V[eye].z
    for k in range(eye,eye+73):
        if k==eye:x=h=0
        else:
            x=(V[k].x-30.83)/1.015
            h=V[k].z-eye_z
        symmetric(k,30.85+x,88.65-.13*x-.063*(x*x+h*h),124.75-h+.86*max(0,h/3.2))

    # Blend the glabella into the root and fan the upper socket into the temple.
    orbit=marks['eye']+73+5*24
    for j,(x,y,d) in enumerate([(13.45,90,129),(13,93,124),(15,96,120.1),(20,96,118.3),
            (25,95,117.6),(30,93.5,117.3),(35,91,117.2),(40,87,117.7),
            (44.5,81,118),(48.5,76,119),(52,72,120.7),(54,69,123.5)]):
        symmetric(orbit+j,x,y,d)
    for j in range(1,3):
        k=rows[2][j]
        x=V[k].x
        symmetric(k,x,110.3-.036*x*x,112+.025*x*x)
    for k in (rows[1][1:8]+rows[2][1:3]):
        x,y,z=V[k]
        if x>11:continue
        symmetric(k,x,-y+.63,1750-z)
    for k in (rows[2][11],rows[2][12],rows[3][11],rows[1][10]):
        x,y,z=V[k]
        symmetric(k,x,-y-2.1,1750-z)
    symmetric(rows[3][3],11.3,98.8,119.6)
    symmetric(rows[3][2],7.8,104.1,119.5)
    symmetric(rows[2][3],13.32,104.4,113.17)
    for i in range(1,12):
        for j,rise in enumerate([.1,.35,.74,1.36,1.42]):
            k=eye+73+j*24+i
            v=V[k]
            symmetric(k,v.x,-v.y,1750-v.z-rise*sin(pi*i/12))
    symmetric(rows[2][10],53.7,68.3,113.92)
    symmetric(rows[2][11],59.1,62,112.6)
    symmetric(rows[3][11],60,61.1,119.1)
    # Smooth the orbit, lip tails and nasolabial planes on both cheeks.
    for j in (20,21,22):
        k=rows[j][-2]
        x,y,z=V[k]
        symmetric(k,x-1.3,-y-.1,1750-z-1.25)
    patch=[k for j,row in enumerate(rows) for k in row if k is not None
           and ((146<1750-V[k].z<193 and 19<V[k].x<49) or (15<V[k].x<40 and j in (20,21)))]
    patch+=list(range(seam+10+19*3+5,seam+10+19*3+10))+list(range(seam+10+19*3+14,seam+10+19*4))
    fair(patch+[ids[k] for k in patch],.35,4)
    for j in range(17,26):
        for k in rows[j][-6:]:
            x,y,z=V[k]
            f=exp(-((j-21)/2.8)**2)
            symmetric(k,x+1.3*f*min(1,x/60),-y,1750-z-.25*f)
    for k in [seam+9+19*j+10 for j in range(1,4)]:
        v=V[k]
        symmetric(k,v.x,-v.y,187.55)
    for k in (marks['burn'],ids[marks['burn']]):
        V[k].z-=5.9
        V[k].y-=1.4
    fair(interior,.41,3)
    # Sweep the broad front locks across the temples. Offset their ridges above the tips.
    for k in interior:
        v=V[k]
        v.z+=15*exp(-((1750-v.z-60)/22)**2)*np.clip((-v.y-60)/38,0,1)
    for j,k in enumerate(front[:11]):
        x=[0,5,11,17,23,29,34,37,40,44,50][j]
        d=[47,47,46,46,46,50,58,77,89,95,98][j]
        symmetric(k,x,101-20*(x/50)**2,d)
        if j>6:symmetric(rows[0][j],x+1,100-21*(x/50)**2,d+4)
    border={i for name,f in zip(parts,F) if name=='Hair' for i in f}-interior
    for k in interior:
        v=V[k]
        x,y,z=v
        d=1750-z
        n=Vector((1.22*x,y+8,92-d)).normalized()
        wave,_=flow(x,y,d)
        dist=min((V[t]-v).length for t in border)
        near=np.clip(dist/36,0,1)
        # Keep the contour flush above the ears. Only the forelock has forward projection.
        if d>43:
            arc=np.interp(d,[43,65,85,110,140,180,205],[84,89,89,86,80,74,60])
            rear=np.interp(d,[43,65,85,110,140,180,205],[87,91,92,91,85,74,61])
            size=sqrt((x/arc)**2+((y+8)/(rear+8))**2)
            if y>-75 and size>0:
                v.x/=size**(.66*near)
                v.y=(v.y+8)/size**(.66*near)-8
        v.y-=6*exp(-((d-47)/32)**2)*np.clip((-y-71)/33,0,1)
        v.y-=5*np.clip((y-28)/49,0,1)*exp(-((d-80)/82)**2)
        v+=n*(2.7*wave*min(1,near*1.6))
    # Let the hairline share the skin tangent all the way around the ears and behind the jaw.
    root=[i for i in border if V[i].y>-72]
    fair(root,.30,2)
    # Stretch the pigment and the relief together over the temples. No ledge over the sideburn.
    temple=[]
    for k in interior|set(root):
        v=V[k]
        x,y,z=v
        d=1750-z
        if d<27 or abs(x)<32 or y>35:continue
        f=np.clip((d-28)/34,0,1)*np.clip((abs(x)-32)/19,0,1)*np.clip((35-y)/31,0,1)
        w=np.interp(d,[28,50,70,97,117,131,144,164],[74,84,86,83,78,73,71,70])
        f*=np.clip((152-d)/15,0,1)
        u=max(0,(-y-7)/92)
        tx=w*sqrt(max(.28,1-u*u))
        v.x+=(tx*np.sign(x)-x)*f*.93
        temple.append(k)
    fair(temple,.37,4)
    for k in temple:
        v=V[k]
        x,y,z=v
        d=1750-z
        f=exp(-((y+21)/36)**2-((d-89)/31)**2)
        v.x-=np.sign(x)*f*2.9
        v.x+=np.sign(x)*flow(x,y,d)[0]*.65*f
    for k in interior:
        v=V[k]
        factor=np.clip((v.y+22)/50,0,1)*np.clip((v.z-1564)/60,0,1)
        v.x+=v.x*factor*.071
        v.y+=3*factor
    # Continuous curve from behind the lobe to the neck.
    neck=[i for i,v in enumerate(V) if 1524<v.z<1584 and v.y>=16]
    fair(neck,.46,5)
    for k,x,y,d in [(rows[3][-1],72.5,23,123),(rows[4][-1],70.6,21,130.3),
                    (rows[4][-2],69,39,133.7),(rows[5][-2],68,33,144.3),
                    (rows[5][-1],68.1,28,145.7),(rows[6][-1],67.6,20,147.2)]:
        symmetric(k,x,y,d)

    # Round off the back behind the ear, tapering to short unequal ends at the neck.
    for k in interior:
        v=V[k]
        x,y,z=v
        t=np.clip((y-24)/17,0,1)*exp(-((z-1582)/34)**2)
        v.x+=np.sign(x)*t*(abs(x)/55)*4
        v.y+=t*6
    for side in range(2):
        def set_point(k,x,y,d):
            V[ids[k] if side else k]=Vector((x*(-1 if side else 1),y,1750-d))
        for i,k in enumerate(nape):
            set_point(k,[66,58,48,38,26,13,0][i],[16,34,49,57,63,66,67][i],
                      [183,187,190,193,196,198,200][i])
        for j,start in enumerate(low):
            for i in range(8):
                x=[[61.8,63.4,58,46,34,23,12,0],[58.8,57.8,52,43,33,23,11,0],
                   [57,54.2,47,40,31,21,11,0],[56.9,53,45,39,30,21,10,0]][j][i]
                y=[[4,21,28,44,53,58,61,62],[4,18,29,44,51,55,58,59],
                   [5,19,31,41,49,54,57,58],[7,19,30,40,49,54,57,58]][j][i]
                d=[[189,191,191,195,198,201,203,204],[197,197,196,202,206,208,206,213.8],
                   [205,206,209,211,213,215,215,217],[213,214,215,216,217,218,219,220]][j][i]
                if i and i<7 and j<2 and side:d+=1.55*(-1)**i
                set_point(start+i,x,y,d)

    # Follow the mandible from the square chin to the angle just forward of the lobe.
    # Turn inward over two close loops, then widen again into the neck.
    marks.update({'mandible%d'%i:k for i,k in enumerate(rows[24])})
    for row,xs,ys,ds in [
        (rows[20],[43,48.5,53,56.8,59,60],[72,63,52,39,25,11],[198,197,196,194,193,192]),
        (rows[21],[42.6,48,52.4,55.8,56.2,58.4],[70,60,49,36,22.4,11],[204,202,200,198,197.3,196]),
        (rows[22],[32,37.7,43,48,52,55.5,56.5,56.7],[85,77,68,58,46,34,22,10],[213,211,209,206,203,200,198.8,199]),
        (rows[23],[22.8,28,33,38.5,43.6,48.6,52.6,55,56,54],[97,91,84,76,67,56,45,34,22,10],[223.8,221.3,218.8,215.7,212.4,209,205.9,203,201,202]),
        (rows[24],[18,23,28,33,38,43,47.5,51.2,53.5,54.2,52.3],[95,91.7,86,80,73,64,54,44,33,22,10],[229,226.6,223.7,220.5,217,214,210.7,207.6,205,204,206]),
        (extra,[17,21.5,26,30.5,35,39.6,43.8,47,50,51.5,51.7],[84,79,73,68,62,55,47,39,30,20,9],[230.5,228,225,222,219,216,213,210,208,207.8,210]),
        (rows[25],[17,21.5,26,30,34,38,41,44,47,49,52.4],[60,58,55,52,48,43,37,31,25,17,7],[229,228,226,224,222,219,217,215,213,213,215])]:
        for k,x,y,d in zip(row[-len(xs):],xs,ys,ds):
            symmetric(k,x,y,d)
