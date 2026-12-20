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
        v.z-=.78*exp(-((d-125)/4)**2-((v.x-31)/14)**2)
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
    # The long edges go over the head from hairline to nape. The outer rail sews to the ear root.
    rails=[edge[:9]]
    for j in range(1,21):
        row=[pt(k*4,-80+7*j,52) for k in range(20)]+[edge[8+j]]
        join(rails[-1],row,'Hair')
        rails.append(row)
    join(rails[-1],edge[28:][::-1],'Hair')
    return rails

def sweep(rails,ids,low):
    # Guide curves in mm, down from the crown. Each cross-section travels from the middle
    # to the lower temple. The lowest span turns in to the hairline behind the ear.
    guides=[
        ((-139,51),(26,-134,47),(42,-126,47),(48,-119,51)),
        ((-141,41),(32,-137,36),(51,-125,41),(58,-114,55)),
        ((-137,31),(35,-134,27),(57,-121,35),(66,-107,55)),
        ((-130,22),(37,-127,20),(62,-115,34),(72,-98,61)),
        ((-117,14),(39,-118,15),(66,-108,36),(76,-89,66)),
        ((-101,8),(41,-106,11),(70,-100,38),(80,-83,72)),
        ((-83,4),(43,-91,10),(74,-88,40),(85,-74,78)),
        ((-62,3),(44,-72,10),(78,-75,40),(89,-64,85)),
        ((-40,4),(45,-52,11),(82,-59,40),(92,-53,93)),
        ((-16,9),(46,-30,15),(84,-40,42),(94,-42,102)),
        ((5,18),(46,-9,24),(84,-20,48),(96,-32,111)),
        ((24,32),(45,14,37),(83,2,60),(97,-20,120)),
        ((42,51),(44,33,55),(82,21,76),(96,-8,129)),
        ((54,73),(43,47,78),(82,32,93),(94,2,138)),
        ((60,98),(43,55,99),(81,39,113),(90,6,149)),
        ((59,124),(43,54,123),(79,39,132),(85,6,161)),
        ((54,147),(41,49,147),(75,36,151),(82,4,172)),
        ((49,170),(40,46,169),(72,32,169),(79,1,181)),
        ((44,193),(39,40,192),(69,27,187),(74,-2,188)),
        ((37,210),(37,34,207),(61,22,201),(66,-4,193))]
    for s in (1,-1):
        def at(i):return ids[i] if s<0 else i
        for j,(row,guide) in enumerate(zip(rails[1:],guides),1):
            end=V[at(row[-1])]
            ctrl=np.array([(0,*guide[0]),*guide[1:],(s*end.x,end.y,1700-end.z)])
            for k,idx in enumerate(row[:-1]):
                t=k/5
                i=int(t)
                u=t-i
                a,b=ctrl[i:i+2]
                m=.5*(b-ctrl[i-1]) if i else np.array([b[0],0,0])
                n=.5*(ctrl[i+2]-a) if i<3 else b-a
                x,y,h=a+(b-a)*u*u*(3-2*u)+u*(1-u)*((1-u)*m-u*n)
                phase=k*pi/2.5+ .69*sin(.51*j+.29*k+s)+.25*s
                fall=np.clip((j-15)/5,0,1)
                # The last four scallops on either side finish at different heights.
                lock=np.interp(k,[0,3,6,9,12,15,18,20],
                               [5,-6,6,-13,4,-18,-2,-2] if s>0 else [5,-14,5,-4,-11,0,-12,-2])
                h+=fall*lock
                f=min(1.,(20-k)/3,j/2)
                crest=2.95*f*cos(phase)
                v=Vector((s*x,y,1700-h))
                v+=Vector((v.x*1.35,y+42,max(-25,85-h))).normalized()*crest
                v.x+=min(1,k/3)*f*(4.4*sin(j*.36+.2)+s*3*sin(.68*j+.28*k)*fall)
                v.y+=3.8*sin(j*.91+.51*k)*fall
                V[at(idx)]=v
                # Save the comb direction for shading, including the interpolated temple strands.
                flow_lines[at(idx)]=(at(row[max(0,k-1)]),at(row[k+1]),s*sin(phase)*f)
        for j,(start,w,r,h) in enumerate([(low[0]-7,75,70,201),(low[0]+1,70,65,211),
                                       (low[1]+1,61,57,216),(low[2]+1,56,53,221),(low[3]+1,53,51,226)]):
            for i in range(7):
                idx=at(start+i)
                a=(i+.85)*pi/13.7
                V[idx]=Vector((s*w*cos(a),-20+r*sin(a),
                               1700-177-(h-177)*(.28+.72*sin(a))-3*j*cos(a)))
        for i in range(1,7):
            a=at(rails[20][i*3])
            V[a].z+=4
    outer=[i for row in rails[1:] for k in row for i in {k,ids[k]}]
    skirt=[i for k in range(low[0]-7,low[3]+8) for i in {k,ids[k]}]
    fair(skirt+outer,.4,4)
    for k in set(skirt+outer):
        p=V[k]
        x,y,z=p
        d=1700-z
        rear=np.clip((y+54)/75,0,1)
        p.y+=4.5*rear*np.clip((205-d)/65,0,1)
        p.x-=np.sign(x)*np.clip((abs(x)-32)/38,0,1)*(3.1*exp(-((d-53)/37)**2)-11.8*exp(-((d-192)/22)**2))
        if x<0:p.x+=4*np.clip(-x/42,0,1)*np.clip((170-d)/50,0,1)
        p.y-=7.8*exp(-((y+107)/24)**2-((d-68)/37)**2)
        p.y=max(p.y,-142)
        if k in flow_lines:
            a,b,val=flow_lines[k]
            f=np.clip((d-87)/70,0,1)
            p.x+=2.6*sin(d*.092+x*.039)*f
            p.y+=2.4*sin(d*.092+x*.12)*f
            p.z-=f*np.clip((d-159)/50,0,1)*(2+3*sin(.29*x+.09*y))
    fair([i for i in skirt+outer if V[i].z<1540],.4,3)
    for k in set(skirt+outer):
        x,y,z=V[k]
        d=1700-z
        if k in flow_lines:
            rear=exp(-((y-28)/35)**2)
            V[k].z+=rear*5*exp(-((d-16)/20)**2)
            if x<0:
                V[k].x-=6*exp(-((y+3)/42)**2-((d-17)/15)**2)
                V[k].x-=4*exp(-((y-28)/34)**2-((d-61)/29)**2)
                V[k].x-=rear*(7*exp(-((d-38)/29)**2)+9*exp(-((d-192)/19)**2))
        V[k].y+=6.4*exp(-((y+111)/35)**2-((d-22)/16)**2)
        V[k].y+=5*exp(-((y+1)/48)**2-((d-34)/27)**2)
        V[k].x-=3.9*exp(-((y+2)/48)**2-((d-34)/27)**2)
        V[k].x+=np.sign(x)*6.8*exp(-((y+79)/40)**2-((d-101)/33)**2)
        V[k].z-=np.clip((d-176)/38,0,1)*np.clip((y+5)/23,0,1)*(2.5+2*sin(x*.285))
        V[k].y-=2*np.clip((d-162)/44,0,1)*exp(-((y+13)/18)**2)


    fair([i for row in rails[1:] for k in row[16:] for i in {k,ids[k]}],.39,3)

def portrait():
    rows=face_grid()
    soften(rows)
    front=sculpt(rows)
    back,neck=ear(rows)
    rails=crown(front+back)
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
            face(parts[j],point,*f[1:])
    for s in (1,-1):
        def at(k):return k if s==1 else ids[k]
        tip(at(rows[5][-1]),at(rows[4][-1]),.31,(s*.27,.92,-1.7))
        tip(at(rows[5][-1]),at(rows[5][-2]),.47,(0,0,-.8))
    top=max(v.z for v in V)
    for v in V:
        v.z+=(1750-top)*max(0,(v.z-1670)/(top-1670))
        v.y-=18
    fit_portraits(rows,ids,front,interior,low)
    carve(rows,ids)
    sweep(rails,ids,low)
    return neck+[ids[k] for k in neck[-2:0:-1]]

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
        x=[0,3,6,9,12,15.5,19,22,24.3,25.9][i]
        b=1-(x/26)**2
        y=110-16*(x/26)**1.85
        d=186.6-.42*sin(x*.32)**2-.22*x/26
        symmetric(seam+i,x,y,d)
        for k,(rise,fall,dy,by) in enumerate([(1,1.3,2.1,1.6),(3.1,5,4.2,3.8),
                                               (6.2,8.5,4.6,2.3),(8.2,12.7,3.9,-1.7)]):
            q=seam+10+19*k
            xx=x+[.55,1.33,2.7,4.3][k]*(x/26)**3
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
    for j,(x,d,w,y) in enumerate([(13.32,113.17,0,104.4),(16,111.9,1.9,102.3),
                                 (20.8,111.55,3.05,100.6),(27.5,111.25,3.5,97.8),
                                 (35,110.95,3.45,93),(42.5,110.6,3.3,86.4),
                                 (48.5,111.3,2.0,78.5),(54,113.92,0,67.1)]):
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
        symmetric(k,30.85+x,88.65-.13*x-.063*(x*x+h*h),124.75-h)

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
        symmetric(k,v.x,-v.y,186.4)
    for k in (marks['burn'],ids[marks['burn']]):
        V[k].z-=5.9
        V[k].y-=1.4
    for k,x,y,d in [(rows[3][-1],72.5,23,123),(rows[4][-1],70.6,21,130.3),
                    (rows[4][-2],69,39,133.7),(rows[5][-2],68,33,144.3),
                    (rows[5][-1],68.1,28,145.7),(rows[6][-1],67.6,20,147.2)]:
        symmetric(k,x,y,d)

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

def fit_portraits(rows,ids,front,interior,low):
    # Register the Pman loops to 06 and 10. Fit the cheek plane independently of the temples.
    for side in (False,True):
        for j,k in enumerate(rows[2][3:11]):
            for idx in ([k,marks['brow_start']+j-1] if 0<j<7 else [k]):
                v=V[ids[idx] if side else idx]
                v.z+=[-.58,-.40,0,-.28,-.48,-.6,-1.1,-2][j]
                v.x+=(-1 if side else 1)*[-2.2,-1.1,0,0,0,0,.4,-.17][j]
    for i,v in enumerate(V):
        x,y,z=v
        y+=18
        d=1750-z
        h=np.interp(d,[0,68,111,125,157.5,186.6,232,248],[0,64,102,114.3,143,172.5,216.2,232])
        # Taper the nose bridge. Preserve the frontal iris circle and the length of the lower jaw.
        scale=.889+.057*np.clip((abs(x)-36)/25,0,1)+.083*np.clip((d-178)/40,0,1)
        if d<97:scale+=.05*(97-d)/97
        w=np.clip((y+47)/47,0,1)*np.clip((d-172)/27,0,1)
        v.x=x*scale
        if 175<d<198 and y<-72:
            h+=.98*min(1,(abs(x)/26)**2)
        ear=np.clip((abs(x)-45)/15,0,1)*np.clip((y+56)/20,0,1)*np.clip((49-y)/18,0,1)
        v.x*=1-.028*ear
        h+=6.4*ear*np.clip((197-d)/20,0,1)
        v.y=y-33+4*w
        v.y-=2.2*exp(-((d-110)/12)**2-((x/16)**2))
        h+=2.9*exp(-((d-162)/9)**2-((abs(x)-16)/6)**2)
        v.y+=3.5*exp(-((d-158)/7)**2-((abs(x)-16)/4)**2)
        v.z=1700-h
        if y<-70 and 176<d<202:
            v.y+=3.8*exp(-((d-185)/13)**2)
    for k in front[:10]:
        for i in {k,ids[k]}:
            v=V[i]
            v.z=1635+5.0*sin(.065*v.x)**2+4*(v.x/40)**2
    # Blend the helix into its root without folding the upper ear through the temple.
    ear_vertices={k for t,f in zip(parts,F) if t=='Ear' for k in f}
    fair([i for i in ear_vertices if V[i].z>1560],.32,4)
    # Carry the cheekbones forward and keep a full plane beside the mouth.
    skin={k for t,f in zip(parts,F) if t=='Face' for k in f}
    for i in skin:
        v=V[i]
        x,y,z=v
        cheek=np.clip((1577-z)/22,0,1)*exp(-((z-1537)/35)**2-((abs(x)-45)/18)**2-((y+99)/29)**2)
        v.x+=np.sign(x)*6.8*cheek
        v.y-=5.9*cheek
    for side in (False,True):
        for k in (marks['outer'],marks['tragus']):
            v=V[ids[k] if side else k]
            if k==marks['outer']:v.x+=1.3 if side else -1.3
            else:v.z-=1.4
    V[marks['nose']].y+=.45
    marks.update(tip_high=rows[7][0],tip_low=rows[10][0],infratip=rows[11][0])

def carve(rows,ids):
    # IPD 54.8 mm. Firm chin pad, lower gonion and high malar plane.
    marks['zygoma']=rows[7][-2]
    marks['jaw_angle']=rows[22][-2]
    for s in (1,-1):
        def at(i):return ids[i] if s<0 else i
        for j,row in enumerate(rows):
            for i,k in enumerate(row):
                if k is None or s<0 and ids[k]==k:continue
                v=V[at(k)]
                x,y,z=abs(v.x),v.y,v.z
                if x>22 and j>=5:
                    malar=exp(-((z-1565)/14)**2-((x-47)/17)**2)
                    hollow=exp(-((z-1542)/15)**2-((x-45)/13)**2)
                    v.y+=1.3*hollow-4.5*malar+3.92*exp(-((z-1515)/16)**2-((x-46)/16)**2)
                    v.x+=s*(1.15*malar-1.4*hollow)
                    f=exp(-((z-1510)/16)**2)*min(1,(x-22)/12)
                    v.x+=s*f*(3.25 if i<len(row)-3 else 1.6)
                    v.y-=3.4*f
                    v.z-=f*4.3
                if j>=20:
                    v.y+=2.25*exp(-((z-1510)/8)**2-(x/14)**2)
                    v.y+=1.17*exp(-((z-1496)/10)**2-(x/18)**2)
                    v.z-=2.2*exp(-((z-1493)/10)**2-((x-24)/11)**2)
                if j<17 and x<18 and y<-110:
                    v.y-=1.02*exp(-((z-1587)/2.5)**2-(x/7)**2)
                    v.y+=2.4*exp(-((z-1594)/5)**2-(x/7)**2)
                    v.y-=2*exp(-((z-1574)/10)**2-(x/7)**2)
                    v.y+=2.6*exp(-((x-15)/2)**2-((z-1555)/7)**2)
                    v.y-=2.7*exp(-((x-12)/2.5)**2-((z-1553)/6)**2)
        for j in range(19,25):
            k=at(rows[j][-2])
            v=V[k]
            v.y-=.9
            v.z+=2.5*exp(-((j-22)/2)**2)
        # The lips meet on a straight seam, slightly lower at the commissures.
        start=marks['seam']
        for i in range(86):
            v=V[at(start+i)]
            if s<0 and ids[start+i]==start+i:continue
            u=min(1.,abs(v.x)/23.5)
            v.x*=.943
            v.z-=.46*u*u
            v.y-=3.9*u*u
            if i>=10:
                r=(i-10)%19
                if r<10:
                    v.z-=(.69-.95*exp(-((abs(v.x)-5.8)/3)**2))*(1-u)
                    v.y-=2.2*(1-u)
                else:
                    v.y-=.85*(1-u)
        for j in range(8):
            k=rows[2][3+j]
            z=[1596.9,1598.1,1598.6,1598.35,1598.5,1598.42,1598.3,1595][j]
            half=[0,2.4,3.55,3.9,3.85,3.42,2,0][j]
            p=V[at(k)]
            p.z=z-half
            p.y-=2*sin(j*pi/7)
            if not j:p.x-=1.52*s
            if j==7:p.x-=1.18*s
            if half:
                v=V[at(marks['brow_start']+j-1)]
                v.z=z+half
                v.y-=sin(j*pi/7)
        # Eye plane, iris chord, overlapping lid margin and crease.
        eye=marks['eye']
        for k in range(eye-24,eye+73+24*6):
            v=V[at(k)]
            v.y+=.85-1.42*exp(-((v.x*s-40)/5)**2)
            if eye+49<=k<eye+73:
                v.z+=.08 if k<eye+61 else -.27
            v.z+=1.31+.26*exp(-((v.z-1582)/2)**2)
        for i in range(97):
            k=marks['ear_bottom']-22+i
            v=V[at(k)]
            v.x=s*(64+.93*(abs(v.x)-64))
            v.z+=.62
            v.y-=.25
        for i in range(-2,3):V[at(marks["recession"]+i)].z+=6-1.6*abs(i)
    fair([i for k in range(marks['ear_top']-30,marks['ear_top']+53) for i in (k,ids[k])
          if V[i].z>1560],.36,3)
    # Keep the helix and the antihelix concentric when tucked under the mane.
    for s in (1,-1):
        for j in range(5):
            for i in [12,13,14,15,0]:
                k=marks["ear_top"]-30+16*j+i
                p=V[k if s>0 else ids[k]]
                p.z-=.8*j
                p.x+=s*.33*j
        V[marks['tragus'] if s>0 else ids[marks['tragus']]].z-=1.5
    fair([i for k in range(marks['ear_top']-29,marks['ear_top']+66) for i in (k,ids[k])],.22,2)
    # Recede at the temples. The upper ear rim and the short lock behind the lobe are covered.
    for s in (1,-1):
        def ix(k):return k if s>0 else ids[k]
        temple={ix(k) for row,n in zip(rows[:5],[10,10,11,12,13]) for k in row[n:n+2]}
        root=marks['ear_top']-30
        overlap={ix(root+16*j+i) for j in range(3) for i in [0,9,10,11,12,13,14,15]}
        nape={ix(k) for k in range(root+97,root+97+31)}
        for j,(f,t) in enumerate(zip(F,parts)):
            if t=='Hair' and temple.issuperset(f):parts[j]='Face'
            if t=='Ear' and overlap.issuperset(f):parts[j]='Hair'
            if t=='Neck' and nape.issuperset(f):parts[j]='Hair'
    # Locate the estimated angle just anterior to the lobe.
    marks['jaw_angle_R']=ids[marks['jaw_angle']]
