"""Sculpted half-face, lid and lip loops. Depth comes from the profile, width from the frontal bust."""
from mesh import *

eye_surface={}
ear_surface={}

def lids(edge):
    # Sample each iris on a circle up to the chord covered by the upper lid.
    centre=pt(30.6,-91.5,126.3)
    marks['eye']=centre
    for radius in (2.55,5.46,5.85):
        circle=[]
        for i in range(32):
            a=pi*i/16
            u,h=-radius*cos(a),radius*sin(a)
            if radius>3 and i<=16:
                cut=3.03+(radius-5.85)*.85
                angle=np.arcsin(cut/radius)
                if i<4 or i>12:
                    a=i*angle/4 if i<4 else pi-(16-i)*angle/4
                    u,h=-radius*cos(a),radius*sin(a)
                else:
                    u=sqrt(radius**2-cut**2)*(i-8)/4
                    h=cut+.17*(1-((i-8)/4)**2)
            circle.append(pt(30.6+u,-91.5+.13*u+.039*(u*u+h*h),126.3-h))
        if radius<3:
            for i in range(32):face('Pupil',centre,circle[i-1],circle[i])
        else:join(prev,circle,'Iris' if radius<5.5 else 'Limbus',True)
        prev=circle
    xs=[15.8,16.9,19,21.5,24.5,27.5,30.7,34,37,40,43,44.8,46.1]
    upper=[129.3,127.8,126.3,125,123.8,123.15,122.9,122.9,123.25,124.15,125.4,126.7,127.6]
    lower=[129.3,130.7,131.45,131.85,132.16,132.36,132.5,132.29,132,131.5,130.3,129,127.6]
    rim=[]
    for i in range(24):
        j=min(i,24-i)
        x=xs[j]
        d=(upper if i<=12 else lower)[j]
        u=x-30.6
        y=-90.65+.13*u+.042*(u*u+(126.3-d)**2)-3.4*exp(-((x-16)/5)**2)
        rim.append(pt(x,y,d))
    marks.update(inner=rim[0],outer=rim[12],lid_top=rim[6],lid_low=rim[18],tear=rim[-2])
    join(prev,rim,'Eye',True)
    sharp(rim,True)
    prev=rim
    for j,(dx,dz,b,yt,yb) in enumerate([(.32,.43,.27,.68,.6),(.6,1.05,.74,1.2,.96),
            (1.3,2.1,1.75,1.6,1.3),(2,3.65,3.1,-.38,1.4),(2.8,4.95,4.5,2.1,1.6),(4.1,7,7,4.7,2.3)]):
        row=[]
        for i,k in enumerate(rim):
            a=i*pi/12
            x,y,z=V[k]
            x-=dx*cos(a)*(.64 if cos(a)>0 else 1)
            y-=(yt if i<12 else yb)*abs(sin(a))+.7*dx*cos(a)**3
            row.append(xyz((x,y,z+sin(a)*(dz if i<12 else b))))
        join(prev,row,'Face',True)
        if j==1:parts[-24:-12]=['Lash']*12
        if j==3:marks['crease']=row[6]
        prev=row
    join(prev,edge,'Face',True)
    fair(prev,.37,2)
    eye_surface.update((k,V[k].copy()) for k in range(centre,prev[0]-24))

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
        if j==0:
            # At the commissure, Blender otherwise chooses the same diagonal on both lips.
            for k in (len(F)-9,len(F)-10):
                a,b,c,d=F[k]
                F[k:k+1]=[(a,b,d),(b,c,d)] if a==mid[-2] else [(a,b,c),(a,c,d)]
                parts.insert(k,'Lip')
        if j==2:
            marks.update(cupid=row[2],lip_top=row[0],lip_bottom=row[-1],lip_side=row[5])
        if j==1: marks.update(upper=row[0],lower=row[-1])
        prev=row
    join(prev,edge,'Face')
    for v in V[mid[0]:]:
        v.z-=1.25*(v.x/25)**2
        v.y-=2.2*exp(-(v.x/13)**2)
        v.z+=.16*(v.z-1455.7)*exp(-(v.x/17)**2)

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
    for i,(d,w,y) in enumerate([(116.8,0,98),(115.8,1.65,98),(115.6,2.2,98),(114.5,2.45,96),
                                 (113.6,2.6,93),(113.5,1.9,86),(114.5,1,77),(116,0,64)],3):
        x=V[rows[2][i]].x
        if i==10: x=55.5
        V[rows[2][i]]=Vector((x,-y,1649.7-d-w))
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
            border=(7,10,11,12,13,14)
            if r==0 and 7<=i<=9:
                if i==7:
                    join(a[7:11],b[10:11],'Hair')
                    join(a[7:8],b[7:11],'Face')
            elif r<5 and i==border[r] and border[r]!=border[r+1]:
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
        d=1649.7-z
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
        d=1649.7-z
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
            row.append(pt(66+.86*(x-69),.76*(y+7)+2.5,138+.69*(depth-114)))

        row=row[:1]+row[:0:-1]
        if not j:
            for a,b,c,d in [(0,3,0,4),(3,7,4,8),(7,10,8,11),(10,21,11,16)]:
                start=len(parts)
                join((prev+prev[:1])[a:b+1],(row+row[:1])[c:d+1],'Hair' if a in (0,3) else 'Ear')
                if a==7:parts[start]='Hair'

        else:join(prev,row,'Ear',True)
        prev=row
        if j==1:marks.update(ear=row[10],ear_top=row[3],ear_bottom=row[10],helix=row[6])
        if j==4:marks.update(tragus=row[14],antihelix=row[6])
    centre=pt(65,7,152)
    for i in range(16):face('Ear',row[i-1],row[i],centre)
    fair(range(row[0]-80,centre),.35,3)
    ear_surface.update((k,V[k].copy()) for k in range(centre-96,centre+1))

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
    V[rows[2][11]].z=1528.7
    V[rows[2][11]].y=-52
    V[rows[3][12]].y=-44
    V[rows[2][10]].x=53
    ext=[]
    for j,x,y,depth in [(0,91,116,107),(1,95,117,112),(2,99,120,121),(3,103,123,136),
                        (4,105,124,145),(5,104,121,151),(7,102,118,162),
                        (9,96,114,170),(13,88,111,179),(16,81,106,187),(18,72,105,191),
                        (21,61,103,200),(23,52,101,207),(25,44,96,218)]:
        d=1649.7-V[rows[j][-1]].z
        if j==0:
            for i,k in enumerate(rows[0]):
                V[k].z=1649.7-89-6*(i/14)**2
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
            if j==23 and k>=4:
                yy=[44,58,72,84,93,99,102][k-4]
            if j==25: dd=221+3*sin(a)+3*exp(-((k-2)/2)**2)
            if j==0: dd=95+12*sin(a)
            row.append(pt(xx,yy,dd))
        if ext:
            prev=ext[-1]
            if j in [7,9,13,16]:
                join(prev[3:],row[3:],'Hair')
            else:
                if j-last>1:
                    cut={18:2,21:3,23:4,25:5}[j]
                    join(prev[1:cut],row[1:cut],'Face')
                    if j>18:
                        face('Face',prev[cut-1],row[cut-1],row[cut])
                        face('Hair',prev[cut-1],prev[cut],row[cut])
                    else:
                        face('Face',prev[1],row[1],row[2])
                        face('Face',prev[1],prev[2],row[2])
                    join(prev[cut:8] if j==25 else prev[cut:],row[cut:8] if j==25 else row[cut:],'Hair')
                    face('Face',prev[0],prev[1],row[1])
                    for i in range(last+1,j+1):
                        face('Face',rows[i-1][-1],rows[i][-1],row[1])
                else:
                    join(prev,row,'Hair')
        ext.append(row)
        last=j
    ear(ext[5][:4]+[r[3] for r in ext[6:9]]+ext[9][3::-1]+[rows[j][-1] for j in range(15,5,-1)])
    fair([k for r in ext[2:13] for k in r[3:-1]]+[k for r in rows[17:24] for k in r[-4:]],.42,2)
    for j,r in enumerate(ext[1:12],1):
        for i,k in enumerate(r[4:],4):
            v=V[k]
            depth=.15*cos(j*.28+i*.38)
            v+=Vector((v.x,v.y,0)).normalized()*depth
            v.z-=.25*cos(i*.88+.38*j)
    # Round out the corners of the large locks without shrinking the overall swept volume.
    fair([k for r in ext[1:12] for k in r[3:-1]]+
         [k for r in ext[1:5] for k in r[:3]]+[rows[4][-2],rows[3][-2],rows[2][-2]],.48,2)
    for j in (3,4,5,6,7,8):
        for i,k in enumerate(ext[j][3:9]):
            V[k].x+=sin(pi*(j-2)/7)*cos(.22*i)*5
    for j in (2,3,4):
        V[ext[j][1]].x+=6
        V[ext[j][2]].x+=5
    for j in (5,6,7,8,9):
        V[ext[j][3]].x-=4
        V[ext[j][4]].x+=6
        V[ext[j][5]].x+=8
    for j in (1,2,3,4):
        fair([k for k in rows[j][10+j//2:]+ext[j][1:3]],.3)
    return rows[0]+ext[0][1:],ext[-1],ext[-2][7:]

def cap_and_hair(base,ids):
    prev=base+[ids[k] for k in base[-2:0:-1]]
    # Re-space the forehead edge before bridging to the regularly spaced cap.
    for i,k in enumerate(prev):
        a=tau*i/len(prev)
        old=V[k]
        old.x=old.x*.93+ .07*94*sin(a)
        old.y=old.y*.93-.07*106*cos(a)
    # Map the frontal rows to the same angles as the cap and split the centre part on the bias.
    for i,k in enumerate(prev):
        a=tau*i/len(prev)
        old=V[k]
        if abs(old.x)<.001:continue
        side=1 if old.x>0 else -1
        t=min(i,len(prev)-i)
        if t<15:
            xx=[0,5,10,15,20,25,30,36,45,54,62,70,78,86,92][t]
            old.x=side*xx+4*sin(t*pi/14)
            old.y=-105*sqrt(max(.02,1-(xx/94)**2))
            old.z=1649.7-85-7*t/14
    for j,(n,d,rx,ry,material) in enumerate([
            (40,74,89,106,'Hair'),(40,54,79,96,'Hair'),(56,54,82,98,'Band'),
            (56,32,84,98,'Band'),(56,25,85,100,'Crown'),(56,21,84.5,99,'Crown'),
            (56,18,81,96,'Crown'),(36,13,72,83,'Crown'),(26,9,59,68,'Crown'),
            (20,4,44,51,'Crown'),(12,0,21,24,'Crown')]):
        row=[]
        for i in range(n):
            a=tau*i/n
            dip=10*max(0,1-abs((a-.16+pi)%tau-pi)/.74)+7*max(0,-cos(a))**2
            fold=.61*sin(3*a+.16*d)+.7*cos(2*a-.22*d)
            delta=fold*[.45,0,0,1.8,2,2.1,2.3,1.6,.9,.45,0][j]
            depth=d+dip*[.55,1,1,.52,.33,.31,.26,.18,.1,.06,0][j]
            if j in range(3,10):
                depth+=(1.9*sin(3*a+.082*d)+.86*cos(4*a-.05*d))*min(1,d/7)
            if j>=7: depth+=3.8*exp(-((rx*sin(a)-24)/25)**2-((ry*cos(a)+6)/39)**2)
            x=(rx+delta)*sin(a)
            y=(ry+delta)*-cos(a)-1
            if j==0 and cos(a)>0:y+=6*cos(a)
            row.append(pt(x,y,depth))
        if j==2:
            V[row[2]].x-=2.2
            V[row[2]].z-=1.4
        if j==0:
            # Join forehead skin up into a small peak under the pointed front of the cap.
            V[row[0]].x=-5
            V[row[0]].z+=4
            V[row[2]].x=28
            prev=prev[-7:]+prev[:-7]
            row=row[-1:]+row[:-1]
            join(prev[:15],row[:4],'Face')
            join(prev[14:]+prev[:1],row[3:]+row[:1],'Hair')
            prev=row[1:]+row[:1]
            continue
        if j==1:
            face('Face',prev[0],prev[1],row[1])
            face('Face',prev[1],prev[2],row[1])
            face('Hair',prev[0],row[1],row[0])
            face('Hair',prev[2],row[2],row[1])
            join(prev[2:]+prev[:1],row[2:]+row[:1],'Hair')
            prev=row
            continue
        if j in (2,3):sharp(prev,True)
        join(prev,row,material,True)
        prev=row
        if j==2:marks.update(brim=row[2],brim_side=row[14],brim_side_R=row[-14],brim_back=row[28],brim_oblique=row[-18])
    cap(row,'Crown')

def ponytail(root):
    # The gather takes the place of the last occipital patch, leaving no scalp or end cap underneath.
    prev=root
    for j,(d,c,rx,ry,label) in enumerate([
          (212,74,14,12,'Hair'),(216,74,15,13,'Tie'),(221,74,15,14,'Tie'),(224,76,14,12,'Tie'),
          (236,86,17,14,'Ponytail'),(251,92,21,19,'Ponytail'),(268,95,21,19,'Ponytail'),
          (280,97,19,16,'Ponytail'),(291,98,16,13,'Ponytail'),(295,99,10,9,'Ponytail')]):
        row=[]
        for i in range(16):
            a=tau*i/16
            u=1+(.022 if j==9 else .145)*sin(5*a+d*.018) if j>=4 else 1
            row.append(pt(rx*sin(a)*u-9*min(1,max(0,(d-226)/28)),c+ry*cos(a)*u,d-.31*ry*cos(a)+((1.7 if j==9 else 3.4)*sin(3*a+.34)*min(1,(j-3)/4) if j>3 else 0)))
        if j in (1,2,3,4,9):sharp(prev,True)
        join(prev,row,label,True)
        prev=row
        if j==1:marks.update(tie_back=row[0])
        if j==2:marks.update(tie_front=row[8])
    sharp(row,True)
    cap(row,'Tail end')
    marks['tip']=row[5]

def portrait():
    rows=face_grid()
    soften(rows)
    base,neck,back=hair(rows)
    # Choose the flatter diagonal where the sclera fans into the lids.
    for j,f in enumerate(F.copy()):
        if len(f)!=4 or parts[j]!='Eye':continue
        def bend(a,b,c,d):
            va,vb,vc,vd=[V[i] for i in (a,b,c,d)]
            return (vb-va).cross(vc-va).normalized().dot((vc-va).cross(vd-va).normalized())
        rotated=f[1:]+f[:1]
        if min(bend(*f),bend(*rotated))<.28:
            a,b,c,d=max([f,rotated],key=lambda q:bend(*q))
            F[j]=(a,b,c)
            face(parts[j],a,c,d)
    ids=mirror(0,0)
    for k,i in list(marks.items()):
        if ids[i]!=i:marks[k+'_R']=ids[i]
    fair([i for i,v in enumerate(V) if abs(v.x)<.001 and 1430<v.z<1565 and i not in marks.values()
          and not 1450<v.z<1488],.21)
    fair([i for i,v in enumerate(V) if abs(v.x)<24 and 1430<v.z<1452 and v.y<-76],.42,2)
    jaw=[i for r in rows[17:25] for i in r[-5:]]
    fair(jaw+[ids[i] for i in jaw],.44,3)
    for v in V:
        x,y,z=v
        d=1649.7-z
        if d>213 and d<245 and y<41:
            v.x*=1+.09*exp(-((d-226)/11)**2)*(max(0,1-abs(y)/65))**2
        v.y+=6.7*exp(-((abs(x)-53)/10)**2-((d-200)/11)**2-((y+17)/20)**2)
    # Relax the arch and vermilion border without moving the lip seam.
    brow={i for name,f in zip(parts,F) if name=='Brow' for i in f}
    fair(brow,.2)
    for k in brow:
        v=V[k]
        v.z+=1.24*exp(-((abs(v.x)-18)/12)**2)
        v.y-=.3
    fair([marks['brow_inner'],marks['brow_inner_R']],.24)
    for k in (marks['brow_end'],marks['brow_end_R']): V[k].y+=1.2
    fair([i for i in range(len(V)) if abs(V[i].x)<38 and 1452<V[i].z<1477
          and V[i].y<-85 and abs(V[i].z-1455.7)>3],.22,2)
    fair([i for i in range(len(V)) if abs(V[i].x)<23 and 1429<=V[i].z<1449 and V[i].y<-77],.23,2)
    fair([i for i in range(len(V)) if abs(V[i].x)<.001 and 1485<V[i].z<1550 and V[i].y<-95],.27)

    # A wider malar plane, fuller jaw and lips, with a lowered brow arch and a straighter bridge.
    for v in V:
        x,y,z=v
        d=1649.7-z
        f=abs(x)
        v.x*=1+.105*exp(-((d-188)/50)**2)+.048*exp(-((d-149)/40)**2)
        if y<-50:
            v.x-=np.sign(x)*(1.6*exp(-((f-31)/16)**2-((d-130)/11)**2)+
                             2.8*exp(-((f-24)/14)**2-((d-193)/14)**2))
            v.y-=3*exp(-((f-44)/17)**2-((d-164)/30)**2)
            v.y-=2*exp(-(f/10)**2-((d-149)/15)**2)
            v.y-=2*exp(-(f/20)**2-((d-195)/11)**2)
            v.z-=1.4*exp(-(f/14)**2-((d-162)/9)**2)
            v.z-=1.7*exp(-((f-24)/8)**2-((d-193)/8)**2)
            v.z+=3.8*exp(-((d-134)/51)**2)+2.5*exp(-((d-192)/25)**2)
        if y>0:
            v.y-=6*min(1,y/20)*max(0,1-y/80)
        if y>-25 and f>68:
            v.x*=1-.08*exp(-((d-142)/32)**2)
    for k in {i for f,t in zip(F,parts) if t=='Hair' for i in f}:
        v=V[k]
        phase,_=flow(v.x,v.y,1649.7-v.z)
        v+=Vector((v.x,v.y,v.z-1530)).normalized()*.62*phase
    # Round out the rear silhouette and carry the volume down over the top of each ear.
    hair_only={i for f,t in zip(F,parts) if t=='Hair' for i in f}
    hair_only-={i for f,t in zip(F,parts) if t!='Hair' for i in f}
    fair(hair_only,.42,3)
    for k in hair_only:
        v=V[k]
        x,y,z=v
        d=1649.7-z
        if y<-50 or d>209:continue
        w=np.interp(d,[85,106,131,157,179,196,211],[97,101,103,100,92,76,51])
        depth=np.interp(d,[85,106,131,157,179,196,211],[116,117,117,114,107,96,84])
        rr=sqrt((x/w)**2+(y/depth)**2)
        factor=.97*min(1,(y+50)/43)*min(1,(210-d)/23)
        v.x*=1+factor*(1/rr-1)
        v.y*=1+factor*(1/rr-1)
    fair([i for i in hair_only if 18<V[i].y and V[i].z>1440],.25)
    for k,v in enumerate(V):
        x,y,z=v
        d=1649.7-z
        if y<-54:
            # Fill the labiomental fold, round the chin and deepen the corners of the eyes.
            v.y-=5.4*exp(-(x/22)**2-((d-211)/8)**2)
            v.y+=2*exp(-(x/21)**2-((d-224)/6)**2)
            v.y-=6.9*exp(-((abs(x)-23)/9)**2-((d-192)/9)**2)
            v.y-=3*exp(-(x/11)**2-((d-198)/5)**2)
            v.z-=.78*exp(-((d-129)/10)**2)
            v.z+=1.2*exp(-((d-191)/5)**2)
            v.x*=1-.14*exp(-((d-165)/11)**2-(x/25)**4)
        if 137<d<182 and 0<y<27 and abs(x)>60:
            v.z-=2*exp(-((d-174)/7)**2)
    fair([k for k,v in enumerate(V) if 1419<v.z<1443 and v.y<-72],.36,3)
    # Blend the small flat above the forehead and the visible jaw-to-neck return.
    for k in range(len(V)):
        v=V[k]
        x,y,z=v
        d=1649.7-z
        if y<-50:
            v.y-=2.2*exp(-(x/18)**2-((d-218)/10)**2)
            v.y+=3.8*exp(-(x/38)**2-((d-102)/15)**2)
            v.y-=2.9*exp(-(x/16)**2-((d-160)/12)**2)
            v.z-=2*exp(-(x/26)**2-((d-230)/6)**2)
        if abs(x)>64 and y<24 and y>-8 and d>137 and d<183:
            v.y-=3*exp(-((y-10)/13)**2)
    # Recess the lobes along the jaw, broaden the ear and open up the upper lid.
    for k,v in enumerate(V):
        x,y,z=v
        d=1649.7-z
        if abs(x)>57 and -20<y<45:
            amount=exp(-((d-175)/12)**2-((y-6)/17)**2)
            v.x-=np.sign(x)*5.5*amount
            v.z+=2.9*amount
            v.y+=1.9*exp(-((d-146)/7)**2-((y-10)/14)**2)
            v.y+=.21*(y-11)*exp(-((d-157)/20)**2-((y-11)/21)**2)
        elif y<-55:
            v.z+=3.45*exp(-(x/10)**2-((d-162)/8.5)**2)
            v.z+=2.25*exp(-((abs(x)-41)/12)**2-((d-107)/8)**2)
            v.z-=.8*exp(-((abs(x)-14)/9)**2-((d-111)/7)**2)
            v.y-=2.9*exp(-((abs(x)-15)/9)**2-((d-112)/6)**2)
            v.y-=1.7*exp(-((abs(x)-32)/13)**2-((d-125)/8)**2)
            v.z-=.32*exp(-((abs(x)-31)/12)**2-((d-122)/3)**2)
            v.y-=2*exp(-(x/17)**2-((d-217)/8)**2)
            v.z-=1.2*exp(-(x/13)**2-((d-228)/6)**2)
            v.x*=1-.063*exp(-((abs(x)-49)/8)**2-((d-129)/10)**2)
        if abs(x)>80 and -48<y<60:
            v.x*=1+.04*exp(-((d-99)/23)**2)-.018*exp(-((d-122)/12)**2)
    fair([i for i in hair_only if 77<abs(V[i].x) and V[i].z>1470],.4,2)
    # Give the lower jaw some breadth and soften the contour across the chin.
    for k,v in enumerate(V):
        x,y,z=v
        d=1649.7-z
        if y<-50:
            v.y-=2.2*exp(-(x/16)**2-((d-216)/7)**2)
            v.y+=1.3*exp(-(x/15)**2-((d-161)/7)**2)
            v.x*=1+.053*exp(-((d-211)/20)**2)
            v.z+=1.6*exp(-(x/22)**2-((d-220)/15)**2)
            v.z-=.8*exp(-((abs(x)-23)/6)**2-((d-191)/5)**2)
        elif y>0 and d>177:
            v.x*=1+.066*exp(-((d-204)/18)**2)
    fair([k for k,v in enumerate(V) if 1419<v.z<1443 and v.y<-72],.37,2)
    # Let the hair flow just behind the lobe and round the transition into the temples.
    ears={i for face_,part in zip(F,parts) if part=='Ear' for i in face_}
    for k,v in enumerate(V):
        x,y,z=v
        d=1649.7-z
        if k in ears:
            v.x-=np.sign(x)*2.1*exp(-((d-175)/10)**2)
        if y<-75:
            v.y+=1.2*exp(-((d-129)/10)**2-(x/9)**2)
            v.z+=1.1*exp(-((d-129)/6)**2-(x/9)**2)
            v.y+=1.2*exp(-((d-155)/7)**2-(x/9)**2)
            v.y-=2*exp(-((d-228)/6)**2-(x/17)**2)
        if y>28 and d<209:
            v.y-=6*exp(-((d-170)/35)**2)*min(1,(y-28)/57)
    for k in hair_only:
        v=V[k]
        amount,_=flow(v.x,v.y,1649.7-v.z)
        v+=Vector((v.x,v.y,v.z-1520)).normalized()*amount*1.52
    fair([i for i in hair_only if 77<abs(V[i].x) and V[i].z>1470],.26)
    # Let the nape descend in a single curve to the tuft. Blend the return
    # behind each lobe into the jaw without a sharp point at the neck seam.
    for k in neck[5:8]:
        for i in (k,ids[k]):
            v=V[i]
            v.z=1649.7-225.5+.0068*v.x*v.x
    for i in (neck[5],ids[neck[5]]):
        V[i].y+=5
    cap_and_hair(base,ids)
    from sculpt import refine
    refine(rows,ids,neck,eye_surface,ear_surface)
    root=back[::-1]+neck[7:]+[ids[k] for k in neck[-2:6:-1]+back[:-1]]
    ponytail(root)
    neck=rows[-1][:-1]+neck
    return neck+[ids[k] for k in neck[-2:0:-1]]
