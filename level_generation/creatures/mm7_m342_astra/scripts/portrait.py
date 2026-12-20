"""Sculpted half-face, lid and lip loops. Depth comes from the profile, width from the frontal bust."""
from mesh import *

def lids(edge):
    # Canthi, upper arc, outer corner, and lower arc. Each row moves out from the lid margin.
    def arc(xs,ds,ys):
        return [pt(x,-y,d) for x,d,y in zip(xs,ds,ys)]
    xs=[16.0,17.4,19.5,22,25,28,31,34,37,40,42.5,44.5,45.46]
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
    for radius in (2.68,5.66):
        ring=[]
        for i,k in enumerate(rim):
            a=pi*i/12
            x=-cos(a)*radius
            h=sin(a)*radius
            if radius>3:
                lim=0
                h=min(3.95+lim-.035*x*x,h) if h>0 else max(-4.5-lim+.021*x*x,h)
            ring.append(pt(30.4+x,-88.4+.12*x+.079*(x*x+h*h),130-h-.65*(1-radius/6.1)))
        if not rings:
            for a,b in zip(ring,ring[1:]+ring[:1]): face('Pupil',centre,a,b)
        else:
            join(rings[-1],ring,'Iris',True)
        rings.append(ring)
    for k in range(24):
        r=V[rim[k]]
        if k not in (0,1,12):
            # Keep sclera strips fanned outwards around the apex of the cornea.
            r.z+=(-.62 if k>12 else .76)*sin(k*pi/12)**2
    join(ring,rim,'Eye',True)
    # Let the upper lid rest on the cornea and soften the tension at the canthi.
    sharp(rim,True)
    prev=rim
    for j,(dx,dz,dz2,yt,yb) in enumerate([(.5,.35,.38,2.1,1.55),(1,1.15,1.0,2.7,1.9),(1.8,2.7,2.9,1.6,1.4),
                              (2.6,3.8,4.6,-.45,.25),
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
    for v in V[top[0]:]:
        d=1660-v.z
        v.z-=.78*exp(-((d-125)/4)**2-((v.x-31)/14)**2)
        v.z+=.48*exp(-((d-134)/3)**2-((v.x-34)/11)**2)
        v.y+=.8*exp(-((d-125)/8)**2-((v.x-17)/4)**2)

def lips(edge):
    # Paired rings terminate together at the corners, the inner edge is shared by both lips.
    def arc(xs,ds,ys):
        return [pt(x,-y,d) for j,(x,d,y) in enumerate(zip(xs,ds,ys)) if j not in (1,4)]
    mid=arc([0,3,6,9,12,15,18,21,23,24.5],
            [194.2,194,193.5,193.5,193.7,193.7,193.8,193.6,193.2,192.5],
            [99,99.2,99,98.2,96.8,94.8,92,88.6,85,82])
    marks.update(corner=mid[-1],seam=mid[0],mouth=mid[3])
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
            marks.update(cupid=row[1],lip_top=row[0],lip_bottom=row[-1],lip_side=row[3])
        if j==1: marks.update(upper=row[0],lower=row[-1])
        prev=row
    join(prev,edge,'Face')
    for v in V[mid[0]:]:
        v.z-=2.38*(v.x/25)**2
        v.y-=2.2*exp(-(v.x/13)**2)
        v.z-=(.013 if v.z>1466 else .112)*(v.z-1466)*exp(-(v.x/17)**2)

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
    for i,(d,w,y) in enumerate([(119.8,0,98),(117.6,1.65,98),(115.6,2.2,98),(114.5,2.45,96),
                                 (113.6,2.6,93),(113.5,1.9,86),(114.5,1,77),(120,0,64)],3):
        x=V[rows[2][i]].x
        if i==10: x=52.6
        V[rows[2][i]]=Vector((x,-y,1660-d-w))
        brow.append(pt(x,-y+.4,d-w) if w else rows[2][i])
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
    lids([rows[4][3],rows[3][3]]+rows[2][3:12]+[rows[r][11] for r in (3,4,5)]
         +rows[6][11:2:-1]+[rows[5][3]])
    lips(rows[16][:8]+[rows[r][7] for r in (17,18,19)]+rows[20][7::-1])
    marks.update(nose=rows[9][0],chin=rows[24][0],bridge=rows[4][2],root=rows[4][0],
                 radix=rows[3][0],dorsum=rows[6][0],supratip=rows[8][0],alar=rows[10][6],
                 nostril=rows[11][3],columella=rows[13][0],wing=rows[9][4],philtrum=rows[16][0],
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
        d=1660-z
        if d>=150:
            v.x-=3.9*exp(-((d-197)/30)**2)*(x/63)**3
        if y>-57: continue
        v.y+=2.9*exp(-((x-18-(d-170)*.66)/3)**2-((d-176)/13)**2)
        v.y-=1.3*exp(-((x-4)/3.3)**2-((d-181)/4.8)**2)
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
        d=1660-z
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

def ear(edge):
    # The upper helix tucks under the swept locks. A second inset forms the concha.
    prev=edge
    for s,raised in [(1,0),(.82,5),(.50,3.6),(.29,-2)]:
        row=[]
        for i in range(12):
            a=tau*(i-1.5)/12
            y=15+15*s*sin(a)+6*s*cos(a)-.7*max(0,-cos(a))**3
            x=67+.42*(y-10)+raised-1.6*cos(a)-1.5*sin(2*a)-8.7*max(0,-cos(a))
            x+=2.4*max(0,-sin(a))**4 if s==1 else 0
            x+=3.1*max(0,-cos(a))**2
            if s==.82: x+=1.4*max(0,-cos(a))**2
            if s<=.5: y-=1.5
            if s==1: x-=2.2
            row.append(pt(x-2.7*max(0,sin(a)),y,160-19*s*cos(a)-4*max(0,sin(a))))
        if s==1:
            for k in row:
                V[k].x-=1.5*max(0,(V[k].y-12)/17)
        if s==1:
            for a,b,c,d in [(0,3,0,3),(3,7,3,6),(7,10,6,9),(10,21,9,12)]:
                join((prev+prev[:1])[a:b+1],(row+row[:1])[c:d+1],'Hair' if a==3 else 'Ear')
                if a==7 and b==10: parts[-3]='Hair'
        else:
            join(prev,row,'Ear',True)
        prev=row
        if s==.82: marks.update(ear=row[8],ear_top=row[1],ear_bottom=row[8],helix=row[5])
    sections['pinna']=list(range(row[0]-24,row[0]+12))
    cap(prev,'Ear')
    fair(range(row[0]-36,row[0]-12),.13)

def hair(rows):
    # Sweep the front edges toward the ears. Continue the same surface round the occiput.
    for j,coords in enumerate([
        [(47,-81),(62,-76),(76,-55),(85,-36),(89,-16)],
        [(49,-77),(62,-72),(73,-61),(84,-40),(89,-20)],
        [(54,-64),(59,-56),(71,-65),(84,-50),(92,-27)],
        [(57,-59),(61,-54),(75,-56),(88,-41)],
        [(61,-55),(64,-48),(78,-43)],
        [(64,-37),(67,-25)],
    ]):
        for i,(x,y) in enumerate(coords,-len(coords)):
            v=V[rows[j][i]]
            v.x=x
            v.y=y
            if j in (2,3,4) and i<0:
                v.z-=(j-1)*1.3*(i+len(coords))/len(coords)
    V[rows[2][11]].z=1539
    for j,i in enumerate((10,10,11,12,13,14)):
        if j: sharp([rows[j-1][i-(j>1)],rows[j][i]])
    V[rows[2][11]].y=-52
    V[rows[3][12]].y=-44
    V[rows[2][10]].x=53
    ext=[]
    for j,x,y,depth in [(0,91,116,107),(1,95,117,112),(2,99,120,121),(3,103,123,136),
                        (4,105,124,145),(5,104,121,151),(7,102,118,162),
                        (9,96,114,170),(13,88,111,179),(16,81,106,187),(18,72,105,191),
                        (21,61,103,200),(23,52,101,207),(25,44,96,218)]:
        d=1660-V[rows[j][-1]].z
        if j==0:
            for i,k in enumerate(rows[0]):
                V[k].z=1660-89-6*(i/14)**2
        row=[rows[j][-1]]
        for k in range(1,11):
            a=pi*.05*k
            xx=(x+2.6*sin(8*a+.088*depth))*cos(a)
            yy=(y+2.8*cos(9*a+.08*depth))*sin(a)
            dd=d+(depth-d)*sin(a)
            if j in [3,4,5] and k<=3:
                xx,yy,dd={3:[(93,-23,126),(96,0,131),(94,25,137)],
                          4:[(92,-29,133),(101,-10,140),(102,17,147)],
                          5:[(75,-12,138),(81,11,139),(95,31,151)]}[j][k-1]
            if 7<=j<=23 and k>=4: continue
            if j in (7,9,13) and k<=2:
                row.append(None)
                continue
            if j>=7 and k<=3:
                xx,yy={7:[(71,-3),(80,16),(84,34)],9:[(68,-1),(76,17),(82,35)],
                       13:[(66,0),(73,16),(82,34)],16:[(60,5),(63,18),(76,35)],
                       18:[(59,4),(60,18),(68,32)],21:[(54,10),(54,21),(60,31)],
                       23:[(48,11),(47,22),(48,31)],25:[(43,11),(42,21),(41,29)]}[j][k-1]
            if j==25 and k>=4:
                xx,yy=[(39,36),(36,43),(30,49),(24,53),(17,56),(9,58),(0,59)][k-4]
            if j==25: dd=221+3*sin(a)+3*exp(-((k-2)/2)**2)
            if j==0: dd=95+12*sin(a)
            if j<=5:
                xx+=sin(a*2)*(8+j*1.6)
                yy+=sin(a)*(4+j*2)
                if k>=4:
                    yy+=3.8*cos(.157*xx+sin(.056*dd))*sin(a)**2
            row.append(pt(xx,yy,dd))
        if ext:
            prev=ext[-1]
            if j<=5: join(prev,row,'Hair')
            elif j>=18:
                join(prev[1:4],row[1:4],'Face')
                face('Face',prev[0],prev[1],row[1])
                for i in range(last+1,j+1):
                    face('Face',rows[i-1][-1],rows[i][-1],row[1])
        ext.append(row)
        last=j
    sections['temple']=ext[5][1:5]+[ext[j][3] for j in (6,7,8)]
    ear(ext[5][:4]+[r[3] for r in ext[6:9]]+ext[9][3::-1]+[rows[j][-1] for j in range(15,5,-1)])
    fair([i for r in rows[17:24] for i in r[-4:]],.4,2)
    base=rows[0]+ext[0][1:]
    for i,k in enumerate(base):
        V[k].z=1660-83-19*(i/24)**2
    prev=base
    # Parted front rolls with a recessed hairline and a cleft at the crown.
    crown_fair=[]
    rolls=[]
    for d,rx,ry,back,part in [(67,91,101,116,1),(61,92,107,112,4),(53,91,110,108,7),
                              (43,84,105,101,7),(30,74,94,92,6),(18,59,76,76,5),
                              (8,42,53,55,4),(1,15,16,19,2)]:
        n=21 if d==67 else (12 if d>=43 else (10 if d>=17 else 7))
        row=[]
        for i in range(n+1):
            a=pi*i/n
            if d>=8:
                angles=[0,.05,.101,.148,.19,.246,.31,.397,.49,.57,.65,.85,1.04,1.24,1.41]
                t=i if d==67 and i<=10 else 10+(i-10)*14/(n-10) if d==67 else i*24/n
                v=np.interp(t,range(15),angles) if t<=14 else 1.41+(t-14)*.173159265
                a=v+(a-v)*max(0,(55-d)/62)
            x=rx*sin(a)
            y=-(ry if a<pi/2 else back)*cos(a)
            z=d+14*(1-cos(a))/2*(d/68)
            notch=exp(-(x/5)**2)
            z+=part*notch
            if a<1.57:
                y+=part*notch
                z-=5*sin(5*a)*exp(-a*a*2)*d/68
                if d>=61 and i<10: y+=4*(i/10)
                if d>=61 and i>=10: x+=2
            z+=sin(8*a+.05*d)*min(.55,d/10)*sin(a)
            if d==67 and i<=10:
                x*=.85
                z+=6*(i/10)**4
            if d==1:
                z=1.6*cos(a)**2
            if d in (53,43,30,18,8):
                wave=.5*cos(8*a+.04*d)*sin(a)**.75
                x+=wave*sin(a)
                y-=wave*cos(a)
                z-=wave*.7
            row.append(pt(0 if i==n else x,y,z))
        rolls.append(row)
        if d==67:
            join(prev[:11],row[:11],'Face')
            join(prev[10:],row[10:],'Hair')
        else:
            join(prev,row,'Hair')
        if d==67:
            marks.update(part=row[0],root_arc=row[6],hair_side=row[10])
        if d not in (67,1): crown_fair.extend(row[1:-1])
        prev=row
    fair(crown_fair,.27,2)
    for k in crown_fair:
        v=V[k]
        d=1660-v.z
        a=np.arctan2(v.x,-v.y)
        lift=.63*cos(8*a-.026*d)*sin(min(1,d/80)*pi)
        v.x+=lift*sin(a)
        v.y-=lift*cos(a)+1*exp(-((d-53)/22)**2)*exp(-((v.x-22)/29)**2)
        v.z+=.48*lift
    for v in V:
        d=1660-v.z
        if d<67:
            w=2.4*exp(-(v.x/6)**2)*min(1,(67-d)/18)
            v.z-=w
            v.y-=w*max(-1,min(1,v.y/50))
    fall(ext)
    return rows[-1]+ext[-1][1:],prev

def fall(ext):
    # From the crown, round the ear and return to the nape, all on the same skin.
    prev=ext[5][:3:-1]+[r[3] for r in ext[5:]]+ext[-1][4:]
    roots=prev
    rails=[]
    # Section from the centre of the back around to the inside. Pull the leading roll
    # behind the lobe, then flare the mantle below the jaw and turn it over the back.
    for j,(d,w,b,f) in enumerate([
        (166,100,148,34),(190,98,157,30),(213,97,166,19),
        (235,93,174,11),(258,104,181,4),(281,119,186,15),
        (306,132,190,69),(332,135,193,101),(360,136,196,105),
        (388,136,193,106),(418,133,187,108),(447,129,182,109),
        (475,124,175,108),(501,119,164,108),(521,114,153,113),(537,114,138,122)]):
        row=[]
        n=16
        for i in range(n+1):
            t=i/n
            bias=max(0,1-j/5)
            a=pi*np.interp(t,[0,.25,.5,.625,.75,1],
                            [0,.13+.24*bias,.285+.35*bias,.43+.34*bias,.628+.23*bias,1])
            u=sin(a)
            c=cos(a)
            x=w*u
            y=(b+f+(b-f)*c)/2
            y+=max(0,99-f)*max(0,-c)**4
            z=d+max(0,-c)**2*max(0,71-14*j)
            # Round the V as a single folded edge. The locks stay broad to the tips.
            end=max(0,(j-7)/8)
            peak=cos(tau*i/3)
            z-=end**1.25*(106*u**1.68+7*(1-peak))
            wave=tau*(z-98)/118+.42*cos(4*a)
            shift=12.8*sin(wave)
            fade=min(1,j/3)*min(1,(17-j)/4)
            x+=shift*min(1,u*3.6)*fade
            y+=fade*(5.2*peak+2.4*sin(wave+.48))*c
            y+=shift*u*.44
            row.append(pt(0 if i in (0,n) else x,y,z))
        join(prev,row,'Hair')
        rails.append(row)
        prev=row
    join(prev[:11],prev[:9:-1],'Hair')
    fair([k for r in rails[:2] for k in r[1:-1]]+roots[1:-1],.32,2)
    fair([k for r in ext[1:6] for k in r[3:-1]],.45,4)
    for r in ext[:6]+rails: V[r[-1]].x=0
    for r in rails: V[r[0]].x=0
    sections['waves']=rails

def simplify_cheeks(rows):
    # The closely spaced nostril and mouth guides need only every other loop on the cheek.
    weld={}
    for j in (8,10,12,14,16,18,21,23):
        for i in range(-7,-1):
            weld[rows[j][i]]=rows[j-1][i]
    assert set(weld).isdisjoint(marks.values())
    keep=[k for k in range(len(V)) if k not in weld]
    index={k:i for i,k in enumerate(keep)}
    index.update({k:index[p] for k,p in weld.items()})
    V[:]=[V[k] for k in keep]
    faces=list(zip(parts,F))
    F.clear()
    parts.clear()
    for tag,f in faces:face(tag,*(index[i] for i in f))
    edges=list(creases)
    creases.clear()
    for a,b in edges:sharp([index[a],index[b]])
    marks.update({key:index[k] for key,k in marks.items()})
    return [[index.get(k) for k in row] for row in rows]

def portrait():
    rows=face_grid()
    soften(rows)
    rows=simplify_cheeks(rows)
    neck,crown=hair(rows)
    ids=mirror(0,0)
    for k,i in list(marks.items()):
        if ids[i]!=i: marks[k+'_R']=ids[i]
    sections['earline']=sections['temple'][:3]+[ids[k] for k in sections['temple'][:3]]
    sections['waves_R']=[[ids[k] for k in row] for row in sections['waves']]
    sections['pinna']+=[ids[k] for k in sections['pinna']]
    mid=[crown[0]]+[pt(0,y+12,5+.004*y*y) for y in (-11,-5,0,6,12)]+[crown[-1]]
    for side in [crown,[ids[k] for k in crown]]:
        join(side[1:-1],mid,'Hair')
    fair([i for i,v in enumerate(V) if abs(v.x)<.001 and 1430<v.z<1565 and i not in marks.values()
          and not 1450<v.z<1488],.21)
    fair([i for i,v in enumerate(V) if abs(v.x)<24 and 1430<v.z<1452 and v.y<-76],.42,2)
    jaw=[i for r in rows[17:25] for i in r[-5:]]
    fair(jaw+[ids[i] for i in jaw],.44,3)
    for v in V:
        x,y,z=v
        d=1660-z
        if d>213 and d<245 and y<41:
            v.x*=1+.09*exp(-((d-226)/11)**2)*(max(0,1-abs(y)/65))**2
        v.y+=6.7*exp(-((abs(x)-53)/10)**2-((d-200)/11)**2-((y+17)/20)**2)
    # Relax the arch and vermilion border without moving the lip seam.
    brow={i for name,f in zip(parts,F) if name=='Brow' for i in f}
    fair(brow,.2)
    for k in brow:
        v=V[k]
        v.z+=.42*exp(-((abs(v.x)-18)/12)**2)
        v.y-=.3
    fair([marks['brow_inner'],marks['brow_inner_R']],.24)
    for k in (marks['brow_end'],marks['brow_end_R']): V[k].y-=.35
    fair([i for i in range(len(V)) if abs(V[i].x)<38 and 1452<V[i].z<1477
          and V[i].y<-85 and abs(V[i].z-1466)>3],.22,2)
    fair([i for i in range(len(V)) if abs(V[i].x)<23 and 1429<=V[i].z<1449 and V[i].y<-77],.23,2)
    fair([i for i in range(len(V)) if abs(V[i].x)<.001 and 1485<V[i].z<1550 and V[i].y<-95],.27)
    # Straighter nose, broader lower face, long chin and full, level vermilion.
    for i,v in enumerate(V):
        x,y,z=v
        a=abs(x)
        d=1660-z
        if y<43 and 85<d<238:
            v.x*=1+.105*exp(-((d-206)/26)**2-((y+46)/46)**2)+.032*exp(-((d-154)/35)**2)
            v.z-=4.2*exp(-((d-226)/28)**2)
            if y<-50:
                v.y+=3.8*exp(-((d-193)/21)**2-(a/19)**2)
                v.z-=(d-194)*.21*exp(-((d-194)/11)**2-(a/21)**4)
                v.z-=.64*exp(-((a-23)/6)**2-((d-193)/6)**2)
                v.y-=2.2*exp(-((d-139)/22)**2-((a-3)/6)**2)
                v.z+=1.2*exp(-((d-113)/8)**2-((a-20)/12)**2)
        if i in brow:
            v.z+=(v.z-1545)*.25
    locks={k for name,f in zip(parts,F) if name=='Hair' for k in f}
    for i,v in enumerate(V):
        x,y,z=v
        a=abs(x)
        d=1660-z
        if i in locks and d<152:
            lift=exp(-((d-41)/35)**2)*np.clip((81-d)/28,0,1)
            v.x*=1+.066*lift
            v.y+=lift*(8*np.clip(y/58,-1,1)-8*max(0,-y/80))*np.clip((79-d)/24,0,1)*min(1,a/24)
            v.y+=4*exp(-(a/12)**2-((d-73)/10)**2)
            v.y-=9*exp(-((y+54)/34)**2-((d-101)/20)**2)*min(1,a/75)
            v.z+=5*exp(-((a-46)/26)**2-((d-25)/20)**2)
            v.z-=7*exp(-((d-67)/14)**2-((x)/40)**2)*min(1,max(0,-y/60))
            if y<-57 and d<90:v.y+=5*exp(-((d-62)/18)**2)*min(1,a/23)
            if y<0 and d<104:v.y-=3*exp(-((a-39)/21)**2-((d-78)/23)**2)
        if y<-50:
            v.y+=4.4*exp(-((a-34)/14)**2-((d-123)/17)**2)
            v.z+=3.4*exp(-((a-45)/13)**2-((d-116)/8)**2)
            v.z-=.35*exp(-((a-30)/18)**2-((d-125)/4)**2)
            v.y-=2.5*exp(-(a/17)**2-((d-197)/15)**2)
        if 125<d<238:
            v.x+=np.sign(x)*np.clip((a-19)/22,0,1)*exp(-((y+64)/22)**2)*(
                6.7*exp(-((d-183)/23)**2)+4.2*exp(-((d-221)/11)**2))
        if z>1414 and y<-65:
            v.z+=4*exp(-((d-194)/25)**2)
    for i,(x,y,d) in zip(sections['temple'],[(73,-10,136),(77,8,134),(86,29,139),
                           (102,51,150),(92,31,156),(88,32,169),(82,33,181)]):
        V[i]=Vector((x,y,1660-d))
        V[ids[i]]=Vector((-x,y,1660-d))
    for k in brow:
        v=V[k]
        v.z+=2.6*exp(-((abs(v.x)-16)/11)**2)
    # Let the helix and the lower rim remain clear of the hair sweeping behind them.
    for k in {k for label,f in zip(parts,F) if label=='Ear' for k in f}:
        v=V[k]
        v.y-=4*np.clip((v.y-16)/8,0,1)
    for k in (marks['ear'],marks['ear_R']): V[k].z-=1.4
    V[marks['chin']].y+=3.8
    for side in (-1,1):
        hoop(side)
    for v in V:v.z+=42.316
    return neck+[ids[i] for i in neck[-2:0:-1]]

def hoop(side):
    lobe=V[marks['ear' if side>0 else 'ear_R']]
    along=Vector((.44*side,.898,0))
    out=Vector((.898*side,-.44,0))
    center=lobe+Vector((side*6,-3,-17.8))
    rows=[]
    for j in range(12):
        a=tau*j/12
        radial=Vector((0,0,cos(a)))+along*sin(a)
        seat=Vector((-4.08*side,2.02,1.28))*max(0,cos(a))**4
        row=ring(4,lambda t:center+seat+radial*(16.45+1.87*cos(t))+out*(1.87*sin(t)))
        if rows:join(rows[-1],row,'Hoop',True)
        rows.append(row)
    join(rows[-1],rows[0],'Hoop',True)
    for j,label in enumerate(['hoop_top','hoop_back','hoop_base','hoop_front']):
        marks[label+('' if side>0 else '_R')]=rows[j*3][0]
