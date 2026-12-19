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
    for radius in (2.18,5.59):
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
            join(rings[-1],ring,'Iris',True)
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
    for j,(dx,dz,dz2,yt,yb) in enumerate([(1,1.15,1.0,2.7,1.9),
                              (1.8,2.7,2.9,1.6,1.4),(2.6,3.8,4.6,-.45,.25),
                              (4.5,8,8.5,5.7,2.2)]):
        row=[]
        for i,k in enumerate(rim):
            a=i*pi/12
            x,y,z=V[k]
            x-=dx*cos(a)*(.72 if cos(a)>0 else 1)
            y-=(yt if i<12 else yb)*abs(sin(a))+.47*dx*cos(a)**3
            row.append(xyz((x,y,z+sin(a)*(dz if i<12 else dz2))))
        join(prev,row,'Face',True)
        if j==0:
            parts[-24:-12]=['Face']+['Lash']*10+['Face']
            sharp(row[1:12])
        if j==2: marks['crease']=row[6]
        prev=row
    join(prev,edge,'Face',True)
    fair(prev,.38,2)
    for v in V[top[0]:centre]:
        d=1700-v.z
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
        if j==3:break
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
        v.z+=.16*(v.z-1506)*exp(-(v.x/17)**2)

def face_grid():
    # The nose bridge fans into the forehead. Narrow columns follow the alar rim beneath the tip.
    rows=[]
    def line(d,depth,widths=None,offset=()):
        if widths is None:
            widths=[0,4,8,12,16,20,25,32,39,46,52,58,62,65,66]
        r=len(rows)
        rows.append([None if (2<r<6 and 3<i<11 or 16<r<20 and i<7) else
                     pt(x,-y,d+(offset[i] if i<len(offset) else 0))
                     for i,(x,y) in enumerate(list(zip(widths,depth))[:-2])])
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
        V[rows[2][i]]=Vector((x,-y,1700-d-w))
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
            face("Face",*ids)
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
    fair([rows[j][i] for j in (3,4,5,6) for i in (11,)],.33,2)
    fair([i for r in rows[7:16] for i in r[1:7]],.16,1)
    # The nasolabial loop runs outside the ala to the outer lip ring and around the chin.
    for j in range(8,15):
        V[rows[j][7]].x=18.9+(j-8)*.55
    for v in V[:rows[-1][-1]+1]:
        x,y,z=v
        d=1700-z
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
        d=1700-z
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



def noble():
    rows=face_grid()
    soften(rows)
    # Eyes, nose, level mouth and jaw are at 116, 154, 181 and 221 mm below the part.
    for i,v in enumerate(V):
        x,y,z=v
        d=1700-z
        f=lambda a,r:exp(-((d-a)/r)**2)
        v.x*=.911+.116*(x/63)**2+.13*(x/63)**2*f(211,34)
        v.y-=6+4*f(162,22)*exp(-(x/13)**2)+5*f(213,32)
        v.y-=4*f(191,19)*exp(-((x-30)/18)**2)+3.6*f(152,12)*exp(-((x-45)/17)**2)
        v.y+=3*f(180,14)*exp(-((x-48)/9)**2)
        v.z=1700-np.interp(d,[92,110,130,148,165,175,194,211,232],[87,102,116.5,135,154,161,181,198,221])
        if i>=marks['inner'] and i<marks['seam']:
            v.x+=.6*np.clip((x-14)/6,0,1)
        if i>=marks['seam']:
            v.z-=1.1*(x/25)**2
        if d>207:v.y-=2*f(219,14)*exp(-(x/17)**2)
    for k in rows[-1]:
        v=V[k]
        v.z+=3.8*(1-(v.x/50)**2)
    # Run the brow almost horizontally, keep the nares and creases out of the flat cheek.
    for k in rows[2][3:11]+list(range(rows[-1][-1]+1,marks['inner'])):
        v=V[k]
        v.z+=1.85*exp(-((v.x-16)/15)**2)
    # Soften the malar ridge, carry the jowl forward and flatten the base of the chin.
    for k,v in enumerate(V):
        x,y,z=v
        d=1700-z
        v.y+=3.8*exp(-((x-42)/15)**2-((d-142)/9)**2)
        v.y-=5.1*exp(-((x-50)/13)**2-((d-178)/28)**2)
        v.y-=3*exp(-((x-13)/13)**2-((d-213)/9)**2)
        v.z-=2.2*exp(-((x-13)/12)**2-((d-219)/5)**2)
        if k>=marks['seam']:
            v.z-=.85*(x/25)**2
        if d<125:v.y+=2.2*exp(-((d-102)/11)**2-(x/13)**2)
        if k<marks['inner']:
            v.y-=4.6*exp(-((x-40)/16)**2-((d-160)/18)**2)
            v.y+=1.8*exp(-((x-29)/13)**2-((d-132)/5)**2)
    # Narrow the palpebral openings without flattening the lid, and ease the outer brow.
    for k,v in enumerate(V):
        x,y,z=v
        d=1700-z
        if d<132:
            v.x-=min(1,x/18)*exp(-((d-115)/16)**4)*(2.3+1.6*exp(-((x-46)/10)**2))
            v.z-=3.1*exp(-((x-52)/8)**2-((d-101)/6)**2)
            v.y-=1.75*exp(-((d-116)/9)**2-((x-29)/20)**2)
        if 150<=d<=162:
            v.y+=3*exp(-((x-15)/4)**2-((d-154)/6)**2)
    # Keep the cornea circular after narrowing the surrounding orbit.
    c=V[marks['eye']]
    for ring_index,radius in enumerate((2.1,5.25)):
        for j in range(24):
            v=V[marks['eye']+1+ring_index*24+j]
            t=pi*j/12
            if ring_index==1 and j<=12:
                cut=2.57
                alpha=np.arcsin(cut/radius)
                t=j*alpha/3 if j<=3 else pi-(12-j)*alpha/3
                if 3<j<9:
                    v.x=c.x+sqrt(radius**2-cut**2)*(j-6)/3
                    v.z=c.z+cut
                    continue
            v.x=c.x-cos(t)*radius
            v.z=c.z+sin(t)*radius
    # Fan the two temple loops apart at the outer tip of the brow.
    V[rows[2][11]].z-=3.4
    V[rows[2][11]].y+=2.5
    V[rows[3][11]].z-=2.2
    # Bone at the outer orbit, ogee below it, masseter, then the flat side of the chin.
    for i,v in enumerate(V):
        x,y,z=v
        d=1700-z
        def plane(cx,cz,w,h):
            return exp(-((x-cx)/w)**2-((d-cz)/h)**2)
        if i<marks['inner']:
            hollow=plane(45,166,13,19)
            bone=plane(45,138,13,9)
            jaw=plane(47,186,12,10)
            if x>0:v.x+=.84*bone+.63*jaw-3.1*hollow-3*plane(57,105,7,23)-3.4*plane(30,209,14,16)
            v.y+=1.2*plane(39,191,14,12)+2.35*hollow-1.45*bone-.6*jaw+2*plane(56,110,13,19)
            line=19+.56*(d-153)
            v.y+=3.8*plane(line,166,3.8,16)-2.4*plane(line+5,162,5,14)
            v.y-=2.2*plane(31,128,12,4)
            v.y+=2.1*plane(32,132,14,3)
            v.z-=1.1*plane(9,218,14,9)+1.2*plane(46,189,12,11)
            v.y-=2.8*plane(0,132,6,12)+3.6*plane(0,154,7,6)
            v.z-=1.75*plane(0,152,8,7)
            v.x*=1-.09*plane(7,139,5,18)
        if i>=marks['inner'] and i<marks['seam'] and x>34:
            v.z-=.89*plane(40,112,5,4)+1.17*plane(42,115,7,9)
            v.y-=1.5*plane(38,110,7,3)+.48*plane(42,115,4,8)
        if d>162:v.y+=2.2*plane(0,172,18,8)
    for i in range(marks['inner'],marks['eye']):
        v=V[i]
        v.z+=.77*(1 if i<=marks['outer'] else -.58)*exp(-((v.x-27)/7)**2)
    fair([i for r in rows[15:22] for i in r if i and 36<V[i].x<52],.33,2)
    return rows

forelock=[]
reflected={}
def hair(rows):
    # The visible face flows directly into the wings and the rolled-under nape.
    prev=rows[0]
    for j,d in enumerate([70,53]):
        r=[]
        for i,k in enumerate(rows[0]):
            x,y,z=V[k]
            a=x/63
            # Rise at the centre, then follow one continuous shallow arch into each temple.
            drop=8+6*j
            r.append(pt(x*(1-.025*j),y+3+4*j-2*a,d+.7*j+(drop+8*j)*a**1.9))
        join(prev,r,'Face')
        prev=r
    for i,k in enumerate(r):
        v=V[k]
        v.z+=2.9*exp(-((v.x-24)/14)**2)-11*exp(-((v.x-63)/11)**2)
        v.y-=3*exp(-((v.x-55)/15)**2)
    forelock.append(r)
    marks.update(part=r[0],temple_line=r[7])
    border=[r[-1],len(V)-14]+[l[-1] for l in rows]
    # Each horizontal sweep describes a section from the temple towards the back part.
    rings=[]
    for j,(index,d,w,b,lead) in enumerate([
            (0,49,72,72,-80),(1,66,79,79,-76),(2,81,84,83,-69),
            (4,98,87,87,-63),(6,115,88,89,-62),(8,136,88,90,-60),
            (13,153,89,92,-56),(21,180,91,96,-53),
            (24,192,90,95,-52),(26,205,86,90,-49),(27,213,78,79,-43)]):
        root=border[index]
        x,y,z=V[root]
        path=[root]
        if j==0:marks['temple_lock']=root
        if j==4:marks['temple_low']=root
        if j==7:marks['jaw_lock']=root
        for n in range(1,19):
            u=(n-1)/17
            a=u*1.98-.41
            k=cos(a)
            f=sin(a)
            phase=2*pi*(6*u+.24*exp(-d/70)+.12*sin(3*u))
            wave=1.85*cos(phase+.39*sin(d*.06))*sin(pi*u)**.6
            w0=w+3.1*exp(-((d-126)/28)**2)-2.5*exp(-((d-169)/18)**2)+1.4*sin(.077*d+3*u)
            px=(w0+wave)*k
            py=b*f+wave*f
            pd=d+6*(1-u)**3+max(0,(j-7)/3)*(4.5*sin(phase+.6)-6*u+2*cos(14*u)-1.4)
            if n<=4:
                t=[0,.14,.54,.88,1][n]
                px=x+(w0-x)*t
                py=np.interp(n,[1,2,3,4],[.6*y+.4*lead,lead+5,lead+18,-14])+wave
                pd=np.interp(n,[1,2,4],[.59*(1700-z)+.41*pd,.18*(1700-z)+.82*pd,pd])
                if j<3: py-=4*(3-j)*(.2 if n==1 else 1)
            if n==18: px=0
            path.append(pt(px,py,pd))
        if rings:
            join(border[last:index+1], [rings[-1][1],path[1]],'Hair')
            join(rings[-1][1:],path[1:],'Hair')
        rings.append(path)
        last=index
    prev=r+rings[0][1:]
    # Keep one column per forehead vertex until the wave rolls past the temples.
    for j,(d,w,f,b,count) in enumerate([(36,70,105,66,30),(25,61,97,57,26),
                                         (14,49,82,45,22),(6,34,62,31,18),(1,18,42,12,12)]):
        row=[]
        for i in range(count+1):
            t=i/count
            a=np.interp(t,[0,.2,.4,.5,.75,1],[0,.37+.046*j,1.04+.049*j,1.34+.048*j,2.22,pi])
            x=w*sin(a)
            c=cos(a)
            y=(b-f)/2-(b+f)/2*c
            part=exp(-(x/8)**2)
            v=cos(.13*y+.09*x)
            drop=(15*exp(-j*1.35))*sin(a)**2
            if j==0 and i<=12:
                y=V[r[i]].y+1-8.8*sin(a*2)
                x=V[r[i]].x*1.035
                drop+=.23*(1700-V[r[i]].z-47)
            wave=exp(-((x-30)/20)**2)*max(0,c)
            y-=wave*[1,8.5,4.2,1.1,0][j]
            row.append(pt(x,y+part*1.7*max(c,0),d+part*2.35+drop+v*.45-3.3*wave))
        forelock.append(row)
        if j==2:marks['front_sweep']=row[3]
        join(prev,row,'Hair')
        prev=row
    pole=[prev[0]]+[pt(0,y,3.2) for y in (-36,-31,-25,-18,-10,-2,5,9)]+[prev[-1]]
    join(prev,pole,'Hair')
    lower=rows[-1]+rings[-1][1:]
    end=[pt(54*sin(i*pi/14),-55*cos(i*pi/14),220+6*cos(i*pi/14)) for i in range(15)]
    join(lower[:len(rows[-1])],end[:7],'Neck')
    join(rings[-1],end[6:],'Neck')
    fair([v for l in rings for v in l[:4]]+border,.38,3)
    fair(r[1:]+rings[0][1:]+rings[-1][1:]+prev,.33,3)
    fair([r[-1],r[-2],rings[0][1]],.29,1)
    V[r[-1]].z=V[r[-2]].z-6
    V[rings[0][1]].z=V[r[-1]].z+2
    for k in [l[-1] for l in rings]+[prev[-1],prev[0]]:V[k].x=0
    return end

def whiskers():
    # The two curled fans share a short central bridge just under the nose.
    depth=trace(['Face','Lip'])
    rows=[]
    for i,(x,d,r,thick,lean) in enumerate([
            (0,170,6,2.4,0),(6,171.7,9.3,6.6,.09),(13,171.7,9.9,10.8,.20),
            (18,172,9,9,.29),(23,174,9,9,.4),
            (28,177,8.5,8,.69),(31,182,7,7,1.08),(34.1,189.3,5.45,5,1.42),
            (34,194,3.8,4,1.45),(32,201,1.15,1.8,1.66)]):
        row=[]
        for k in range(8):
            a=tau*k/8
            u=r*cos(a)
            px=x+u*sin(lean)
            z=1700-d+u*cos(lean)
            y=depth(px,z)-1.9-1.25*exp(-(px/6)**2)-thick*(1+sin(a))*.49
            y+=0.2*exp(-((d-190)/4)**2)-2*exp(-((d-201)/4)**2)
            row.append(xyz((px,y,z)))
        if rows:join(rows[-1],row,'Moustache',True)
        rows.append(row)
    cap(row,'Moustache')
    marks.update(split=rows[0][4],whisker_top=rows[2][0],whisker_edge=rows[7][0],whisker_tip=row[0],
                 whisker_bottom=rows[3][4],whisker_front=rows[2][2])

def portrait():
    rows=noble()
    end=hair(rows)
    whiskers()
    ids=mirror(0,0)
    reflected.update(ids)
    marks.update({k+'_R':ids[i] for k,i in list(marks.items()) if V[i].x>0})
    for v in V:v.y+=15
    return end+[ids[k] for k in end[-2:0:-1]]
