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
    # Fan the corners of the chord towards the upper lid. The two contours are not concentric.
    pairs=[(0,0),(1,1),(2,2),(2,3),(3,4),(4,5),(5,5),(6,6),(7,7),(8,7),
           (9,8),(10,9),(10,10),(11,11)]+[(k%24,k%24) for k in range(12,25)]
    for (a,b),(c,d) in zip(pairs,pairs[1:]):
        face('Lash' if 3<=a<9 else 'Eye',ring[a],ring[c],rim[d],rim[b])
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
        d=1800-v.z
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
        v.z+=.16*(v.z-1606)*exp(-(v.x/17)**2)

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
        V[rows[2][i]]=Vector((x,-y,1800-d-w))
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
        d=1800-z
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
        d=1800-z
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
        d=1800-z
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
            V[k]=Vector((x,y,1800-d))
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
            d=1800-V[row[0]].z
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
            d0=1800-p.z
            d=d0*cos(t*pi/2)**1.62
            rx=np.interp(d,widths,radii)
            ry=np.interp(d,widths,depths)
            s,c=sin(a),cos(a)
            target=Vector((rx*s,-8-ry*c,1800-d))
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
    nape=back[-7:]
    low=[nape[-1]+1+8*j for j in range(4)]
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
    mage(rows,ids,front,back,low)
    from portrait import sculpt_locks
    sculpt_locks(rows,ids,front,back,low)
    from townsman import shape
    remap=shape(rows,ids,front,back,low)
    return [remap[k] for k in neck+[ids[k] for k in neck[-2:0:-1]]]

def transitions(rows,ids,front,interior,nape,low):
    def symmetric(i,x,y,d):
        V[i]=Vector((x,-y,1800-d))
        V[ids[i]]=Vector((-x,-y,1800-d))

    # Straight nasal bridge, rounded lobule and a shallow labiomental depression.
    midline=[(101,92),(106.2,101),(110.4,112),(108.9,118.6),(105.5,124),
             (113.6,136),(119.2,143),(123.9,150),(126.8,154),(127.4,157.5),
             (126.1,161),(123.1,164),(118.4,166),(113.9,167.6),(112.7,169.5),
             (112.6,172),(113,175)]
    for j,(depth,d) in enumerate(midline):
        row=rows[j]
        p=V[row[0]]
        dy,dz=-depth-p.y,1800-d-p.z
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
            symmetric(k,*[v.x,-v.y,1800-v.z])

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
                      dd*f+(1-f)*(1800-z+max(0,j-20)*.72))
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
                d=1800-z
                w=np.interp(d,[137,150,175,195,205],[69,69.5,67.5,64,60])
                r=np.interp(d,[137,150,175,195,205],[86,85.5,84.5,81,79])
                q=((x/w)**2.32+((-y-12)/r)**2.32)**(-1/2.32)
                x*=1+f*(q-1)*.84
                y=(y+12)*(1+f*(q-1)*.84)-12
                symmetric(k,x,-y,1800-z)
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
        symmetric(k,x,-y+.63,1800-z)
    for k in (rows[2][11],rows[2][12],rows[3][11],rows[1][10]):
        x,y,z=V[k]
        symmetric(k,x,-y-2.1,1800-z)
    symmetric(rows[3][3],11.3,98.8,119.6)
    symmetric(rows[3][2],7.8,104.1,119.5)
    symmetric(rows[2][3],13.32,104.4,113.17)
    for i in range(1,12):
        for j,rise in enumerate([.1,.35,.74,1.36,1.42]):
            k=eye+73+j*24+i
            v=V[k]
            symmetric(k,v.x,-v.y,1800-v.z-rise*sin(pi*i/12))
    symmetric(rows[2][10],53.7,68.3,113.92)
    symmetric(rows[2][11],59.1,62,112.6)
    symmetric(rows[3][11],60,61.1,119.1)
    # Smooth the orbit, lip tails and nasolabial planes on both cheeks.
    for j in (20,21,22):
        k=rows[j][-2]
        x,y,z=V[k]
        symmetric(k,x-1.3,-y-.1,1800-z-1.25)
    patch=[k for j,row in enumerate(rows) for k in row if k is not None
           and ((146<1800-V[k].z<193 and 19<V[k].x<49) or (15<V[k].x<40 and j in (20,21)))]
    patch+=list(range(seam+10+19*3+5,seam+10+19*3+10))+list(range(seam+10+19*3+14,seam+10+19*4))
    fair(patch+[ids[k] for k in patch],.35,4)
    for j in range(17,26):
        for k in rows[j][-6:]:
            x,y,z=V[k]
            f=exp(-((j-21)/2.8)**2)
            symmetric(k,x+1.3*f*min(1,x/60),-y,1800-z-.25*f)
    for k in [seam+9+19*j+10 for j in range(1,4)]:
        v=V[k]
        symmetric(k,v.x,-v.y,186.4)
    for k in (marks['burn'],ids[marks['burn']]):
        V[k].z-=5.9
        V[k].y-=1.4
    fair(interior,.41,3)

def mage(rows,ids,front,back,low):
    # The eye line is higher on this head. Deepen the orbits, broaden the nose and lower the corners.
    for v in V:
        x,y,z=v
        d=1800-z
        v.z=1800-np.interp(d,[0,68,92,112,125,158,186.6,203,220,232],
                             [0,54,76,96,109,146,172,190,209,221])
        if y<-38:
            v.y+=1.3*exp(-((d-152)/12)**2-(x/9)**2)
            v.y-=4.6*exp(-((d-146)/64)**4)
            v.y-=3*exp(-((d-175)/21)**2-((abs(x)-12)/17)**2)
            v.x+=x*.098*exp(-((d-163)/12)**2-(x/21)**4)
            v.z-=2.2*(x/25)**2*exp(-((d-187)/12)**2-(x/31)**8)
        if y>-22 and d>90:
            v.y+=3
            v.z-=12*min(1,(d-90)/25)
    def both(k,x,y,d):
        V[k]=Vector((x,y,1800-d))
        V[ids[k]]=Vector((-x,y,1800-d))
    for j,k in enumerate(front[:11]):
        x=V[k].x*1.04
        both(k,x,-100+.008*x*x,54-6*sin(pi*j/10)**.7+.8*sin(j*1.5))
    # Carve the moustache as a lip surround, projecting just beyond the vermilion.
    for k in range(marks['seam'],marks['seam']+86):
        v=V[k]
        x,y,z=v
        delta=k-marks['seam']-10
        ring=delta//19
        upper=delta>=0 and delta%19<10
        if upper and ring==3:y-=6.5*max(0,1-(x/28)**3)
        if upper and ring==2:y-=2.1*max(0,1-(x/27)**3)
        both(k,x,y,1800-z)
    # Section the beard from the lower lip into the return under the chin.
    extra=[marks['chin']+i for i in range(15)]
    for j,(row,w,depth,bottom,end,base,coef) in enumerate([
        (rows[20],69,119,189,180,-14,2.1),(rows[21],71,124,206,186,-13,2.05),
        (rows[22],71,130,221,192,-13,2.12),(rows[23],69,127,240,198,-13,2.04),
        (rows[24],66,116,252,203,-13,1.98),(extra,62,95,255,207,-13,1.93),
        (rows[25],58,65,242,212,-13,2.04)]):
        for i,k in enumerate(row):
            a=pi*.5*i/14
            x=w*sin(a)**(2/coef)
            y=base-(depth+base)*cos(a)**(2/coef)
            d=end+(bottom-end)*cos(a)**1.4
            if j==0 and i<8:
                x=[0,5,10,15,20,25,30,34][i]
                y=-119+.014*x*x
                d=189-.004*x*x
            if j==0 and i>=8:
                a=(i-7)*pi/18+pi/6
                x=w*sin(a)
                y=base-(depth+base)*cos(a)
            if j==1:
                x-=6*sin(i*pi/14)
                y-=6*sin(i*pi/14)
            both(k,x,y,d)
    # A full mass at the nape folds under to meet the neck.
    nape=back[-7:]
    for i,k in enumerate(nape):
        a=(i+1)*pi/14
        both(k,77*cos(a),18+56*sin(a),200+39*sin(a))
    for j,start in enumerate(low):
        for i in range(8):
            a=i*pi/14
            x=(61-j)*cos(a)
            y=5+57*sin(a)
            d=188+9*j+(42-6*j)*sin(a)
            if i and j==0:d+=2
            both(start+i,x,y,d)
    # The swept cap starts flush above the ears and turns under behind them.
    hair={i for name,f in zip(parts,F) if name=='Hair' for i in f}
    interior=hair-{i for name,f in zip(parts,F) if name!='Hair' for i in f}
    link=front+back
    for side in (0,1):
        for j in range(1,15):
            n=31 if j<8 else [28,25,22,18,14,10,6][j-8]
            start=low[-1]+8+sum((31 if r<8 else [28,25,22,18,14,10,6][r-8])+1 for r in range(1,j))
            for k in range(n+1):
                key=ids[start+k] if side else start+k
                u=k/n
                idx=u*(len(link)-1)
                f=int(idx)
                p=V[link[f]].lerp(V[link[min(f+1,len(link)-1)]],idx%1)
                d0=1800-p.z
                t=j/15
                d=d0*cos(t*pi/2)**1.64-6*(1-t)*max(0,1-idx/16)
                d+=min(1,max(0,(d0-179)/40))*[0,6,6,1,0][min(j,4)]
                az=np.interp(idx,[0,10,15,18,22,25,30,33],[0,.58,1.23,1.54,1.96,2.06,2.56,pi])
                az+= (pi*u-az)*t**1.3
                if k==n:az=pi
                if d0>143:az-=.43*sin(az)*exp(-((d-199)/43)**2)
                heights=[0,9,24,44,72,110,140,165,204,226,240,249]
                w=np.interp(d,heights,[0,46,63,78,87,94,96,91,108,100,80,54])
                rear=np.interp(d,heights,[-15,33,54,70,86,96,97,96,102,100,91,66])
                forehead=np.interp(d,heights,[15,67,92,107,105,109,107,106,108,109,112,115])
                sign=-1 if side else 1
                q=Vector((w*sin(az),.5*(rear-forehead)-.5*(rear+forehead)*cos(az),1800-d))
                mix=min(1.,j/(3.1 if idx<23 else 2.45))**.81
                v=p.lerp(q,mix)
                v.x*=sign
                if k in (0,n):v.x=0
                V[key]=v
    for k in [low[-1]+8+sum([32]*7+[29,26,23,19,15,11,7])+i for i in range(3)]:
        V[k].y-=8
    fair(interior,.4,3)
    # Map the beard boundary across the cheeks and around the lips, sharing all edges with the face.
    for j,(f,t) in enumerate(zip(F,parts)):
        x,y,z=sum((V[k] for k in f),Vector())/len(f)
        x=abs(x)
        d=1800-z
        if t=='Face' and y<-8 and d>116:
            line=np.interp(x,[0,8,17,28,38,53,64,69],[152,152,155,161,173,160,139,112])
            if d>line and not (d>170 and x<26 and d<181+10*(x/25)**2):
                parts[j]='Beard'
    # Make the whiskers and locks rise gently from the skin and break the bottom edge.
    beard={i for name,f in zip(parts,F) if name=='Beard' for i in f}
    fair([i for i in beard if V[i].z<1611 or abs(V[i].x)>35],.38,2)
    for k in interior|beard:
        v=V[k]
        x,y,z=v
        d=1800-z
        if k in beard:
            a=.21*x+1.1*sin(d*.094+x*.036)
            r=2.3*exp(-((d-217)/35)**2)*cos(a)
            v+=Vector((x,y+8,205-d)).normalized()*r
        else:
            wave,_=flow(x,y,d)
            v+=Vector((x,y+10,88-min(d,95))).normalized()*wave*2.35
    # Follow the oblique cheek line through the corners of the grid.
    for j in range(len(F)):
        if parts[j]!='Face' or len(F[j])!=4:continue
        f=F[j]
        edges=[any(parts[n]=='Beard' and a in g and b in g for n,g in enumerate(F))
               for a,b in zip(f,f[1:]+f[:1])] if min(V[k].z for k in f)<1660 else []
        for i in range(len(edges)):
            if edges[i-1] and edges[i]:
                F[j]=(f[i-1],f[i],f[(i+1)%4])
                parts[j]='Beard'
                face('Face',f[i-1],f[(i+1)%4],f[(i+2)%4])
                break
    for j,f in enumerate(F):
        if parts[j] not in ('Face','Neck','Hair'):continue
        v=sum((V[k] for k in f),Vector())/len(f)
        if v.z<1620 and v.x*v.x>3100 and v.y<1 and v.z>1589:parts[j]='Beard'
        if v.z<1600 and v.y>16 and v.z>1572 and v.x*v.x>3900:parts[j]='Hair'
    for k in interior:
        v=V[k]
        factor=np.clip((v.y+10)/34,0,1)*np.clip((1700-v.z)/47,0,1)
        v.x+=v.x*factor*.056
    marks.update(beard_side=rows[22][-2],beard_tip=rows[22][0],beard_bottom=extra[0],
                 moustache=marks['seam']+10+19*3,beard_chin=rows[24][0],nape=nape[-1])
    # Ear-to-nape turn and the lock folded over the top of the helix.
    for j,(tag,f) in enumerate(zip(parts,F)):
        v=sum((V[k] for k in f),Vector())/len(f)
        if tag=='Neck' and v.y>16 and v.z>1572:parts[j]='Hair'
    fair([i for i in hair if V[i].z>1734 and V[i].y<-54],.41,3)
    # The ear fold and the corner of the eye define the profile plane.
    for k in interior:
        v=V[k]
        x,y,z=v
        d=1800-z
        v.x*=1-.057*exp(-((d-26)/28)**2)
        f=np.clip((y+1)/26,0,1)*np.clip((abs(x)-36)/43,0,1)
        v.x+=np.sign(x)*f*(7*exp(-((d-164)/72)**2)+10*exp(-((d-212)/35)**2))
        v.z-=18*f*exp(-((d-213)/46)**2)
    fair(interior,.22,1)
    for k in rows[25]:
        v=V[k]
        both(k,v.x,v.y+7*exp(-(v.x/40)**2),1800-v.z-6*exp(-(v.x/40)**2))
    for v in V:
        x,y,z=v
        d=1800-z
        v.z-=4.1*exp(-((d-89)/44)**4)
        v.y+=3.8*exp(-((d-145)/14)**2-((abs(x)-18)/6)**2)
        v.y+=2.6*exp(-((d-97)/15)**2-((abs(x)-54)/8)**2)
        v.y-=3*exp(-((d-251)/12)**2-((y+95)/13)**2)
        v.x*=1.067
        v.z=1800-(1800-v.z)*1.062
        v.z+=5.2*exp(-((d-57)/19)**2)*min(1,abs(x)/35)
        v.z+=4*exp(-((d-134)/12)**2)*np.clip((y-1)/14,0,1)*np.clip((abs(x)-59)/14,0,1)
        v.z-=6*exp(-((d-239)/13)**2)*np.clip((y-50)/20,0,1)
        v.z-=10*exp(-((d-253)/15)**2)*np.clip((-y-64)/30,0,1)
        v.y-=2*exp(-((d-248)/15)**2)*np.clip((y-50)/20,0,1)
        v.z-=3*exp(-((d-248)/15)**2)*np.clip((y-50)/20,0,1)
        # Lay the helix close to the temple. Preserve the concha's depth.
        earWeight=exp(-((d-137)/38)**6-((y-10)/26)**4)
        v.x-=np.sign(x)*max(0,abs(v.x)-60)*.365*earWeight
        v.y-=2.2*earWeight*np.clip((abs(x)-58)/15,0,1)
        v.x-=np.sign(x)*5.5*exp(-((d-191)/52)**2)*np.clip((y-11)/26,0,1)*np.clip((abs(x)-60)/28,0,1)
        v.y=v.y*1.065-15
        # Relax the lower lid. Carry the cornea and lashes with the rim.
        socket=exp(-((abs(v.x)-33)/15)**4-((v.z-1679)/10.5)**4)*np.clip((-v.y-85)/10,0,1)
        v.z+=socket*(1679.5-v.z)*.245
