"""Sculpted half-face, lid and lip loops. Depth comes from the profile, width from the frontal bust."""
from mesh import *

eye_surface={}


def lids(edge):
    # Sample each iris on a circle up to the chord covered by the upper lid.
    centre=pt(30.6,-91.5,126.3)
    marks['eye']=centre
    for radius in (2.55,5.46,5.85):
        circle=[]
        for i in range(24):
            a=pi*i/12
            u,h=-radius*cos(a),radius*sin(a)
            if radius>3 and i<=12:
                cut=3.03+(radius-5.85)*.85
                angle=np.arcsin(cut/radius)
                if i<3 or i>9:
                    a=i*angle/3 if i<3 else pi-(12-i)*angle/3
                    u,h=-radius*cos(a),radius*sin(a)
                else:
                    u=sqrt(radius**2-cut**2)*(i-6)/3
                    h=cut+.17*(1-((i-6)/3)**2)
            circle.append(pt(30.6+u,-91.5+.13*u+.039*(u*u+h*h),126.3-h))
        if radius<3:
            for i in range(24):face('Pupil',centre,circle[i-1],circle[i])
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
        v.z-=2.2*(v.x/25)**3
        v.y-=2.8*exp(-((v.x-24)/4)**2-((v.z-1493)/4.2)**2)
        v.y-=2.2*exp(-(v.x/13)**2)
        v.z+=.16*(v.z-1492)*exp(-(v.x/17)**2)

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
        V[rows[2][i]]=Vector((x,-y,1686-d-w))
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
        d=1686-z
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
        d=1686-z
        if y>-48: continue
        v.y-=2.8*exp(-(x/9)**2-((d-110)/9)**2)
        v.y+=3.8*exp(-((x-40)/16)**2-((d-154)/12)**2)
        v.y-=6.1*exp(-(x/8)**2-((d-180)/7.5)**2)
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


def portrait():
    rows=face_grid()
    soften(rows)
    # Map the orbital plane and sagittal profile to the druidess.
    for i,v in enumerate(V):
        x,y,z=v
        d=1686-z
        v.x*=np.interp(d,[92,126,150,178,198,214,228,232],[.93,.954,.96,.96,.95,.915,.83,.80])
        v.z=1686-np.interp(d,[90,114,126.3,136,148,164,174,181,194,204,215,232],
                           [92,125.7,138.6,147,157,173,182,189,199,209,218,235])
        v.y+=5*exp(-((x-47)/17)**2-((d-94)/17)**2)
        v.x+=4.5*exp(-((y+66)/23)**2-((d-188)/32)**2)*min(1,max(0,(x-24)/15))
        v.y+=2.6*exp(-((d-101)/18)**2-(x/30)**2)
        v.y-=2.2*exp(-((d-150)/13)**2-(x/10)**2)
        v.y+=4*exp(-((d-126)/15)**2-((x-32)/23)**4)
        v.z+=3.4*exp(-((d-163)/12)**2-(x/16)**4)
        v.y-=3*exp(-((d-226)/11)**2-(x/16)**2)
        v.y-=4.6*exp(-((d-195)/15)**2-((x-22)/10)**2)
        v.y-=4.0*exp(-((d-211)/6)**2-(x/14)**2)
        v.y+=5*exp(-((d-222)/12)**2-(x/22)**2)
        if x>20 and d>148:
            # Broad front-facing cheeks. Turn under at the jaw, well ahead of the neck.
            push=np.interp(d,[148,162,183,195,205,216,224,233],[1,2.1,3.8,5.6,7.5,7.6,6.6,3])
            v.x+=push*min(1,(x-20)/15)*exp(-((y+54)/33)**2)
            v.y-=push*.72*exp(-((y+65)/23)**2)
    # Taper the jaw behind the mouth, with the malar prominence forward of the angle.
        h=1686-v.z-169.6
        if h>0:
            drop=np.interp(h,[0,10,20,30,40,45,54,68],[0,.8,1.3,4.6,7.3,8.1,7,5])
            v.x-=drop*np.clip((v.x-18)/20,0,1)
    for k in rows[0]:
        v=V[k]
        v.z+=16*exp(-((v.x-23)/17)**2)+1.2*exp(-(v.x/7)**2)
    marks['part']=rows[0][0]
    brow={i for name,f in zip(parts,F) if name=='Brow' for i in f}
    for k in brow:
        v=V[k]
        v.z+=2.4*exp(-((v.x-43)/10)**2)-.7*exp(-((v.x-14)/6)**2)
        v.y-=2.8*sin(pi*v.x/56)
    fair(brow,.28)
    for i in brow:V[i].z-=1.3*exp(-((V[i].x-40)/18)**2)
    fair([rows[j][k] for j in (1,2) for k in (9,10,11,12)],.42,3)
    # The temple is hidden by the side of the hair. Close it into the nape.
    rear=[]
    for j in [0,3,6,10,16,20,23,25]:
        a=V[rows[j][-1]]
        row=[rows[j][-1]]
        for k in range(1,6):
            t=pi*k/10
            y=[84,92,90,82,73,62,54,49][len(rear)]
            row.append(xyz((a.x*cos(t),a.y+(y-a.y)*sin(t),a.z+sin(t)*(13 if j>20 else 0))))
        if rear:
            join([r[-1] for r in rows[old:j+1]], [rear[-1][1],row[1]], 'Hair')
            join(rear[-1][1:],row[1:],'Hair')
        old=j
        rear.append(row)
    prev=rows[0]+rear[0][1:]
    for d,w,b,f in [(63,57,72,97),(45,42,45,84),(34,24,24,75),(28,9,3,59)]:
        row=[pt(w*sin(a),.5*(b-f)-.5*(b+f)*cos(a),d) for a in np.linspace(0,pi,10 if d>55 else 7)]
        join(prev,row,'Hair')
        prev=row
    cap(prev,'Hair')
    fair([i for r in rear for i in r[1:-1]],.25,2)
    ids=mirror(0,0)
    for k,i in list(marks.items()):
        if ids[i]!=i:marks[k+'_R']=ids[i]
    fair([i for i,v in enumerate(V) if abs(v.x)<.001 and v.z>1600 and i not in marks.values()],.39,3)
    fair([i for i,v in enumerate(V) if abs(v.x)>28 and 1452<v.z<1522 and v.y<-10],.42,3)
    neck=rows[-1]+rear[-1][1:]
    return neck+[ids[k] for k in neck[-2:0:-1]]
