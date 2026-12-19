"""Shared armholes and fabric returns. Dimensions in millimetres from the floor."""
from mesh import *
import arms
sections={}

def torso(neck):
    prev=neck
    sections['neck']=[]
    for z,r,f,b,d in [(1507,50,72,28,7),(1479,52,68,18,7),(1455,60,75,27,7),(1435,76,87,22,8)]:
        row=ring(24,lambda a:(r*sin(a),(b-f-(b+f)*cos(a))/2,z-d*cos(a)))
        if not sections['neck']:
            for side in (-1,1):
                for i,j,u,v in [(0,10,0,4),(10,14,4,6),(14,24,6,12)]:
                    join([prev[side*k] for k in range(i,j+1)],[row[side*k] for k in range(u,v+1)],'Neck')
        else:join(prev,row,'Neck',True)
        sections['neck'].append(row)
        prev=row
    start,first=len(V),len(F)
    prev=prev[:13]
    shoulder=[(0,-99,1397),(21,-101,1397),(44,-99,1402),(66,-93,1407),(89,-81,1410),
        (108,-67,1411),(124,-47,1416),(132,-24,1421),(135,0,1423),(134,25,1421),
        (123,48,1412),(109,56,1405),(92,59,1400),(68,53,1396),(45,48,1394),(22,45,1393),(0,44,1393)]
    edge=[xyz(p) for p in shoulder]
    join(prev,edge,'Skin')
    prev=edge
    rows=[edge]
    # The central panels form a tapered teardrop of skin. Lip and piping follow the same loops.
    for j,(z,x,depth,rear,cup,x0) in enumerate([(1376,143,118,87,11,7),(1355,147,135,90,17,20),
            (1345,148,142,91,20,24),(1316,150,155,92,25,33),(1281,150,166,92,22,34),
            (1250,144,157,91,18,26),(1230,140,151,90,11,14),(1220,137,147,89,6,11),
            (1192,126,139,87,3,13)]):
        row=[]
        for i in range(17):
            if j<4 and 6<i<10:
                row.append(None)
                continue
            a=i*pi/16
            u=x*sin(a)
            if i<6:u=np.interp(i,[0,1,2,3,4,5,6],[0,x0,x0+10,62,90,115,x*sin(3*pi/8)])
            c=sqrt(max(0,1-(u/x)**2))
            y=-depth*c-cup*exp(-((u-72)/45)**2) if i<8 else (rear-19*max(0,1-j/3))*c
            h=z
            if j<5:
                h-=([8,24,24,12,0][j])*min(1,(i/6)**2)
                if i>=10:h-=max(0,17-4*j)
                if i in (6,10):u=[133,136,137,138,139][j]
            if j>=4 and i in (6,7,8,9,10):
                u-=np.interp(i,[6,8,10],[6,17,6])*max(0,1-(j-4)/4)
                if j==4:h+=12
            if 1<=j<=3 and i in (3,4,5,6):
                h-=[0,5,11,19][i-3]*(.55 if j==3 else 1)
            if j in (1,2) and i==5:h+=3
            if j in (1,2) and i==6:h+=8
            if j==5 and i>=6:
                h+=22
            if 3<=j<=8 and i in (3,5):
                y-=2.2*sin(pi*(j-2)/7)
            if j>=2 and i in (1,2) and j<=6:
                y+=4 if i==1 else 0
            if 1<=j<=4 and i<=1:h+=(1-i)*[9,15,12,6,0][j]
            if i<=5:
                # The sweetheart edge turns beneath the axilla in a single sweep.
                if i<=2:
                    u=([0,5,14],[0,16,26],[0,21,32],[0,28,39],[0,30,41],[0,26,36],
                       [0,14,20],[0,14,25],[0,14,25])[j][i]
                    h=[[1380,1375,1370],[1363,1355,1351],[1354,1345,1341],[1327,1320,1319],
                       [1292,1292,1290],[1266,1266,1262],[1248,1252,1244],[1238,1239,1234],[1194,1195,1196]][j][i]
                elif j in (1,2,3,4):
                    h=[[1342,1328,1310],[1332,1318,1300],[1310,1299,1285],[1272,1271,1268]][j-1][i-3]
                center=[119,135,140,151,158,153,148,145,139][j]
                fullness=[9,20,25,35,43,33,23,13,2][j]
                y=-center*sqrt(1-(u/x)**2)-fullness*exp(-((u-72)/44)**2)
                if i==0:y+=np.interp(j,[0,3,6,8],[0,11,4,0])
                if i==1 and j>0:y+=2
                if i==1 and j==0:u=1.5
                if i==1 and j==7:h=1245
                if i==2 and j<7:y-=2
                if i==1 and j==7:u=19
            row.append(xyz((u,y,h)))
        for i in range(16):
            panel=prev[i:i+2]+row[i:i+2][::-1]
            if None in panel:continue
            label='Skin'
            if j>=2 and i>=2 and i<6:label='Gold' if j==2 else 'Bodice'
            if i==1 and 1<=j<=6:label='Gold'
            if i in (0,1) and j==7:label='Gold'
            if j==7 and i==1:
                face('Gold',prev[1],prev[2],row[1])
                face('Bodice',prev[2],row[2],row[1])
                continue
            if j>7 and i==1:label='Bodice'
            if j>=8 or j>=5 and i>=6:label='Bodice'
            if j==5 and i>=6:label='Gold'
            if j in (3,4) and i==5:label='Bodice'
            if i==5 and 2<=j<=5:
                if j==5:
                    line=[r[5] for r in rows[2:]]+[row[5]]
                    under=[r[6] for r in rows[2:]]+[row[6]]
                    for a,b in zip(under[:3],under[1:4]):face('Skin',line[0],a,b)
                    face('Gold',line[0],under[3],under[4],line[1])
                    for a,b in zip(line[1:4],line[2:5]):face('Bodice',a,under[4],b)
                continue
            if label=='Gold':
                sharp(panel,True)
            face(label,*panel)
        if j==1:
            # The last skin rail slips behind the piping, turning out onto its upper lip.
            rail=row[1:6]
            lip=[rail[0]]
            for k in rail[1:-1]:
                v=V[k]
                lip.append(xyz(v+Vector((1.1,-3.6,.9))))
                v.z-=2.4
            lip.append(rail[-1])
            join(rail,lip,'Gold')
            sharp(rail);sharp(lip)
            row[2:5]=lip[1:-1]
        rows.append(row)
        prev=row
    hole=edge[8:11]+[r[10] for r in rows[1:5]]+rows[5][10:5:-1]+[r[6] for r in rows[4:0:-1]]+edge[6:8]
    sections['hole']=hole
    # Raised cords are cut into the corset. The signed heights exchange sides at centre front.
    for j,(z,x,f,b) in enumerate([(1176,119,135,85),(1169,117,134,85),(1102,110,128,84),
            (1095,111,128,84),(1062,119,134,89),(1059,125,139,92),(1042,131,144,95),(1038,128,142,93)]):
        row=[]
        n=12 if j<4 else 16
        for i in range(n+1):
            a=pi*i/n
            h=z
            if j<4:
                h+=(1 if j>=2 else -1)*33.5*(1-sin(a*.5)**.90)
                h+=7*cos(a)+5*sin(2*a)
            else:h-=13*cos(a)
            if i==0 and j==2:
                row.append(prev[0])
                continue
            r=2 if j<4 else (1.45 if j in (5,6) and i%2 else 0)
            row.append(xyz(((x+r)*sin(a),(b-f)/2-((f+b)/2+r)*cos(a),h)))
        if j in (1,3,5,6,7):sharp(prev);sharp(row)
        if j==6:
            for i in range(n):
                sharp([prev[i],row[i]])
                face('Belt' if i%2 else 'Gold',prev[i],prev[i+1],row[i+1],row[i])
        else:join(prev,row,'Gold' if j in (1,3) else 'Belt' if j>4 else 'Bodice')
        prev=row
    ids=mirror(start,first,{i:sections['neck'][-1][-j] for j,i in enumerate(sections['neck'][-1])})
    waist=prev+[ids[i] for i in prev[-2:0:-1]]
    sections['waist']=waist
    fair([i for i in hole+[ids[k] for k in hole]],.21,2)
    return hole,[ids[i] for i in hole],waist

def limbs(left,right):
    start,first=len(V),len(F)
    prev=left
    rings=[]
    # Circular turn above and below the one left-arm inset. Ring 10 is the elbow.
    for j,(x,y,z,rx,rz,r,part) in enumerate([
        (154,0,1354,9,68,61,'Skin'),(171,0,1349,21,65,61,'Arm'),
        (188,1,1331,32,55,57,'Arm'),(205,4,1304,38,34,51,'Arm'),
        (222,6,1270,40,25,47,'Arm'),(226,6,1263,45,28,53,'Gold'),
        (231,6,1255,45,28,53,'Gold'),(251,8,1222,43,27,51,'Inlay'),
        (256,8,1214,43,27,51,'Gold'),(258,9,1210,38,24,45,'Gold'),
        (283,10,1171,31,22,37,'Arm'),(299,8,1151,36,26,40,'Arm'),
        (314,3,1132,37,29,44,'Arm'),(339,-7,1099,40,31,46,'Arm'),
        (377,-22,1050,29,23,36,'Arm'),(397,-30,1024,24,18,31,'Arm'),
        (399,-31,1021,27,20,35,'Gold'),(405,-33,1013,27,20,35,'Gold'),
        (443,-46,962,22,17,29,'Cuff'),(448,-47,955,22,17,29,'Gold'),
        (449,-47,953,18,14,25,'Gold')]):
        def sample(a):
            bicep=exp(-((z-1250)/55)**2)*sin(a)
            return (x+rx*cos(a),y+(r-3*bicep)*sin(a),z+rz*cos(a)-min(8,j/2)*sin(a))
        row=ring(16 if j<4 else 12,sample)
        if part in ('Gold','Cuff','Inlay'):sharp(prev,True);sharp(row,True)
        join(prev,row,part,True)
        rings.append(row)
        prev=row
    fair(left+sum(rings[:4],[]),.32,2)
    wrist=[xyz(arms.base+20*cos(i*tau/16+.93)*arms.normal+27*sin(i*tau/16+.93)*arms.across) for i in range(16)]
    join(prev,wrist,'Hand',True)
    sections['hand']=len(V)
    arms.hand(wrist[-4:]+wrist[:-4])
    ids=mirror(start,first,dict(zip(left,right)))
    arms.paths.extend([[[ids[i] for i in r] for r in path] for path in arms.paths])
    arms.digits.extend([([ids[i] for i in a],[ids[i] for i in b]) for a,b in arms.digits])
    sections.update(arms=[rings,[[ids[i] for i in r] for r in rings]],wrist=[wrist,[ids[i] for i in wrist]])
    # Her right arm has no band. Replace the raised section and its bevel loops with bare skin.
    skip={ids[i] for row in rings[5:9] for i in row}
    for k in reversed(range(len(F))):
        if skip.intersection(F[k]):
            del F[k],parts[k]
    join([ids[i] for i in rings[4]],[ids[i] for i in rings[9]],'Arm',True)
    for r in [rings[4],rings[9]]:
        for i,a in enumerate(r):creases.discard(tuple(sorted((ids[a],ids[r[i-1]]))))
    for i in range(start,len(V)):
        V[i].y+=np.interp(abs(V[i].x),[202,285,352,442],[0,20,20,0])
    return skip

def gown(waist):
    prev=waist
    sections['gown']=[]
    for j,(z,w,f,b) in enumerate([(994,146,153,103),(943,162,165,116),(887,174,174,123),(820,181,182,129),
        (735,188,186,133),(610,205,202,147),(475,226,217,163),(330,251,232,181),
        (174,277,250,197),(152,281,253,199)]):
        row=[]
        for i in range(40):
            a=tau*i/40
            t=(1000-z)/850
            fold=10*a+.71*sin(3*a+1.4*t)+.47*sin(a*5+2)
            fold+=3.8*exp(-((t-.05)/.32)**2)*cos(3*a+.3)
            wave=cos(fold)+.32*sin(7*a-1.6*t)+.21*cos(14*a+.5)
            r=wave*np.interp(t,[0,.15,.45,.67,1],[0,4,9,12,13])
            y=(b-f)/2-((b+f)/2+r)*cos(a)
            hem=min(1,t*1.2)**1.2*(9*wave+4*sin(3*a))
            row.append(xyz(((w+r+max(0,t)*13)*sin(a),y-(26+12*max(0,cos(a)))*max(0,cos(a))*min(1,.32+t*4),z+hem)))
        if j==9:sharp(prev,True)
        join(prev,row,'Skirt' if j<9 else 'Gold',True)
        sections['gown'].append(row)
        prev=row
    sharp(prev,True)
    # Turn up the hem to a light inner return, with clearance for the shins.
    row=[xyz((V[k].x*.925,V[k].y*.963,V[k].z+6)) for k in prev]
    join(prev,row,'Gold',True)
    sharp(row,True)
    prev=row
    for z,w,f,b in [(460,211,198,140),(903,160,156,102)]:
        row=ring(16,lambda a:(w*sin(a),(b-f-(b+f)*cos(a))/2,z))
        join(prev,row,'Lining',True)
        prev=row
    sharp(row,True)
    cap(row,'Lining')

def legs():
    start,first=len(V),len(F)
    # From mid thigh down to the heel. The last rows turn onto the instep.
    rows=[]
    for z,x,w,c,b in [(790,80,61,-22,69),(546,114,49,-29,54),
                (511,120,51,-29,51),(479,122,46,-22,47),(386,135,52,-2,56),
                (302,146,47,3,53),(192,161,32,1,40),(118,169,27,-4,33),(89,172,32,-7,36)]:
        row=ring(12,lambda a:(x+w*sin(a),c-b*cos(a),z-(11*sin(a) if z==89 else 0)))
        if rows:join(rows[-1],row,'Leg',True)
        else:
            sharp(row,True)
            cap(row,'Leg')
        rows.append(row)
    prev=rows[-1]
    foot=len(V)
    # Each ring runs from instep over the outer edge, around the heel and back over the arch.
    for j,(fore,heel,top,bot,w) in enumerate([(-61,36,73,55,31),(-84,51,60,30,34),
                         (-115,49,46,8,36),(-140,37,35,0,43),(-156,-47,30,9,47),(-165,-126,24,0,49)]):
        row=[]
        for i in range(12):
            a=tau*i/12
            x=w*sin(a)
            y=(fore+heel)/2-(heel-fore)*cos(a)/2
            z=bot+(top-bot)*(1+cos(a))/2
            if j in (0,1):
                z-=6*sin(a)
                x-=3*sin(a)**3
            if j in (2,3,4):
                z+=max(0,-sin(a))**3*(8 if j==4 else 13)
                if j==3 and 4<=i<=8:z=0
                if j==3 and i in (4,8):y=17
                if j==4 and i in (4,5):z=0
            if j==5:z=max(0,z-2.7*sin(a)+5*max(0,cos(a)))
            row.append(xyz((174+x,y,z)))
        join(prev,row,'Foot',True)
        prev=row
    # Five connected toe roots along the metatarsal arc.
    top=[];sole=[];web=[]
    xs=[-51,-26,-5,14,32,49]
    for j,x in enumerate(xs):
        y=-175+max(0,x+19)*.19
        z=23-1.65*j
        top.append(xyz((174+x,y,z)))
        sole.append(xyz((174+x,y,1)))
        web.append(xyz((174+x,y-5,10)))
    fore=prev[-3:]+prev[:4]
    join(fore,top,'Foot')
    join(prev[3:10],sole[::-1],'Foot')
    for j,k in [(0,9),(-1,3)]:face('Foot',prev[k],top[j],web[j],sole[j])
    toes=[]
    for j,(length,r) in enumerate([(56,12.4),(50,10.05),(45,9.1),(38,8.2),(32,7.35)]):
        prev=[top[j],top[j+1],web[j+1],sole[j+1],sole[j],web[j]]
        x=(xs[j]+xs[j+1])/2
        y=-175+max(0,x+19)*.19
        for t,scale in [(.31,1),(.83,.94),(1,.42)]:
            row=[]
            for k in range(6):
                a=tau*(k-.5)/6
                z=r*(.91+scale*cos(a))
                if k in (3,4) and t<1:z=0
                row.append(xyz((174+x+r*scale*sin(a),y-t*length,max(z,0))))
            join(prev,row,'Foot',True)
            prev=row
        cap(row,'Foot')
        toes.append(row)
    fair(list(range(foot,foot+72))+top+web,.27,2)
    for v in V[foot:]:
        v.x-=.125*v.y
        if v.z<4:v.z=0
        if v.y>0:v.y+=3*min(1,v.y/30)
        if 21<v.z<73 and v.y>0:v.y+=2*exp(-((v.z-35)/17)**2)
    ids=mirror(start,first)
    sections.update(leg_rings=rows,toes=toes,legs=[list(range(start,foot+len(ids)-(foot-start))),list(ids.values())])

def cloak():
    # Cross sections from the clasp over the shoulder, then down into long hanging flutes.
    rows=[]
    for j,(z,x,front,back) in enumerate([(1411,117,-86,54),(1438,143,-64,63),
        (1453,166,-18,77),(1444,181,31,91),(1403,187,68,105),(1324,201,87,118),
        (1160,210,56,121),(981,244,35,166),(774,293,15,202),(530,363,6,250),
        (315,432,-3,294),(163,476,-7,331),(130,483,-8,341)]):
        row=[]
        n=26
        for i in range(n+1):
            u=(i-n/2)*2/n
            q=abs(u)
            if j<5:
                # The roll wraps the shoulder girdle, then narrows toward the chain.
                stations=[
                    [(0,33,1428),(36,30,1434),(59,24,1440),(73,13,1444),(82,-8,1445),(86,-38,1440),(82,-68,1429),(70,-100,1413)],
                    [(0,44,1433),(41,38,1436),(71,31,1446),(92,17,1455),(106,-6,1459),(110,-34,1453),(105,-64,1438),(97,-90,1417)],
                    [(0,52,1429),(48,49,1431),(83,44,1442),(111,33,1452),(132,15,1459),(141,-11,1454),(141,-38,1441),(130,-67,1421)],
                    [(0,68,1414),(51,66,1417),(91,64,1426),(122,60,1435),(148,48,1440),(164,31,1435),(169,8,1427),(166,-24,1414)],
                    [(0,93,1394),(55,92,1395),(98,90,1400),(132,86,1405),(158,80,1406),(178,72,1403),(187,62,1393),(190,51,1380)]]
                xx,y,h=[np.interp(q*7,range(8),values) for values in zip(*stations[j])]
                xx*=np.sign(u)
                h+=np.interp(abs(xx),[0,50,73,108,145,180],[0,2,11,12,16,20])*min(1,(1-q)*5+j/2)
                y-=16*exp(-((h-1440)/17)**2-((abs(xx)-62)/37)**2)
                y-=19*exp(-((h-1455)/32)**2-((abs(xx)-84)/24)**2)
                if j==3:y+=23*q**3
                if j==4:y+=24*q**4
                y-=4*exp(-((h-1416)/17)**2-((abs(xx)-41)/18)**2)
            else:
                t=np.interp(j,[5,6,7,8,9,10,11,12],[0,0,.24,.45,.65,.82,.98,1])
                angle=1.27+.94*t
                a=u*angle
                if q==1:a-=.025*np.sign(a)
                if i in (1,n-1):a=np.sign(u)*(angle-.025-37.5/x)
                phase=7.8*pi*u+.51*sin(8*u+.0009*z)+.61*t
                fold=(.35+.65*t**.43)*(18*cos(phase)+4*sin(phase*1.47))*min(1,(1-q)*5)
                xx=(x+fold)*sin(a)
                y=front-98*t+(back-front+98*t)*(cos(a)-cos(angle))/(1-cos(angle))+fold*cos(a)
                h=z-29*t**3*q**6+6*sin(phase)+19*(1-u*u)
                sweep=np.interp(h,[100,300,550,850,1020,1170],[0,.5,1,1,.6,0])
                xx+=-8*sweep+np.sign(xx)*24*np.clip((470-h)/320,0,1)*np.clip((-y+85)/140,0,1)
                y+=29*sweep*np.clip((170-y)/120,0,1)-40*np.clip((420-h)/300,0,1)*np.clip((-y+65)/140,0,1)
            row.append(xyz((xx,y,h)))
        rows.append(row)
    # Offset paired rail vertices by one cloth thickness. Explicit returns around all four edges.
    inside=[]
    for j,row in enumerate(rows):
        line=[]
        for i,k in enumerate(row):
            a=V[row[min(i+1,n)]]-V[row[max(0,i-1)]]
            b=V[rows[min(j+1,len(rows)-1)][i]]-V[rows[max(0,j-1)][i]]
            line.append(xyz(V[k]-a.cross(b).normalized()*(11.4)))
        inside.append(line)
    # Loft the padded roll over the inner rails, tapering down along the binding.
    for j in (1,2,3):
        for i,k in enumerate(rows[j]):
            u=abs(2*i/n-1)
            w=exp(-((abs(V[k].x)-132)/32)**4)*min(1,(1-u)*7)
            V[k].z+=w*[0,14,24,12][j]
    for j in (1,2,3):
        for i,k in enumerate(inside[j]):
            V[k].z-=10*exp(-((abs(V[k].x)-117)/31)**4)*min(1,i/2,(n-i)/2)
    for side in [rows,inside]:
        for j,(a,b) in enumerate(zip(side,side[1:])):
            for i in range(n):
                label='Border' if i in (0,n-1) or j==len(rows)-2 else 'Cloak'
                face(label,a[i],a[i+1],b[i+1],b[i])
    for edge in [0,-1]:
        for a,b in [(rows[edge],inside[edge]),([r[edge] for r in rows],[r[edge] for r in inside])]:
            sharp(a);sharp(b)
            join(a,b,'Binding')
    sections.update(cloak=rows,lining=inside)

def round_roll():
    # Put the extra density on the visible return, leaving the broad back panels alone.
    sections['turn']=[]
    for step in (1,-1):
        outside,inside=([r[::step][:4] for r in sections[name][:5]] for name in ('cloak','lining'))
        patch=set(sum(outside+inside,[]))
        for index in reversed(range(len(F))):
            if parts[index] in ('Cloak','Border','Binding') and set(F[index])<=patch:
                del F[index],parts[index]
        join(outside[0],inside[0],'Binding')
        edge=[]
        for rails in (outside,inside):
            rim=[rails[0][0]]
            for j,(a,b) in enumerate(zip(rails,rails[1:])):
                middle=[]
                for i in range(3):
                    p,q=V[a[i]],V[b[i]]
                    s=V[rails[max(j-1,0)][i]]
                    t=V[rails[min(j+2,4)][i]]
                    turn=(p+q-s-t)*(.049 if i!=2 else .025)
                    middle.append(xyz((p+q)*.5+turn))
                sections['turn'].extend(middle)
                for i,label in enumerate(('Border','Cloak')):
                    join(a[i:i+2],middle[i:i+2],label)
                    join(middle[i:i+2],b[i:i+2],label)
                face('Cloak',a[2],a[3],b[3],middle[2])
                face('Cloak',middle[2],b[3],b[2])
                rim.extend([middle[0],b[0]])
                creases.discard(tuple(sorted((a[0],b[0]))))
            for j in (1,2,3):
                for i in range(2):
                    k=rails[j][i]
                    V[k]=V[k].lerp((V[rails[j-1][i]]+V[rails[j+1][i]])*.5,.17)
            sharp(rim)
            edge.append(rim)
        join(edge[0],edge[1],'Binding')

def ornaments():
    from mathutils.bvhtree import BVHTree
    # Seat the pendants directly under the lowest points of the two lobes.
    for side in (-1,1):
        lobe={i for t,f in zip(parts,F) if t=='Ear' for i in f if side*V[i].x>0}
        x,y,z=min((V[i] for i in lobe),key=lambda p:p.z)
        prev=[]
        x=side*max(70,abs(x)+1.2)
        z=V[marks['ear' if side>0 else 'ear_R']].z-1.2
        for dz,r in [(.22,1.1),(6.0,3.8),(8.0,2.1)]:
            row=ring(4,lambda a:(x+r*cos(a),y+r*sin(a),z-dz))
            if prev:join(prev,row,'Earring',True)
            else:cap(row,'Earring')
            prev=row
        cap(row,'Earring')
        marks['drop' if side>0 else 'drop_R']=row[0]
    # The short V ends in two flattened lobes and a central knot. No ring at the throat.
    chest=BVHTree.FromPolygons(V,[f for t,f in zip(parts,F) if t=='Skin'])
    half=[(67,1406,0,2.4),(48,1405,0,2.4),(31,1403,0,2.4),(16,1401,0,2.4),
          (7,1399,-.6,1.65),(2.4,1397,-1.6,0),(7,1395,-.4,-1.55),(17,1396,0,-1.6),
          (24,1393,-1.1,-1.2),(26,1388,-1.6,0),(23,1384,-.9,1.45),(16,1384,.5,1.65),
          (10,1387,1.2,1.25),(5,1391,.6,1.4),(3,1388,-1.3,0),(3,1381,-1.3,0)]
    prev=[]
    for x,z,dx,dz in half+[(0,1379,0,1.3)]+[(-x,z,-dx,dz) for x,z,dx,dz in half[::-1]]:
        row=[]
        for h in (-1,0,1):
            origin=Vector((x+h*dx,-300,z+h*dz))
            point=chest.ray_cast(origin,Vector((0,1,0)))[0]
            assert point is not None
            row.append(xyz((origin.x,point.y-2,origin.z)))
        if prev:join(prev,row,'Chain',True)
        else:cap(row,'Chain')
        prev=row
    cap(row,'Chain')

def seat(me,move=True):
    from mathutils.bvhtree import BVHTree
    me.calc_loop_triangles()
    chest=BVHTree.FromPolygons(V,[list(t.vertices) for t in me.loop_triangles if parts[t.polygon_index]=='Skin'],all_triangles=True)
    links=sorted({i for f,t in zip(F,parts) if t=='Chain' for i in f})
    for j,k in enumerate(links):
        v=V[k]
        p=chest.ray_cast(Vector((v.x,-300,v.z)),Vector((0,1,0)))[0]
        if j%3==1:
            v.y=p.y-3.7
        else:
            v.y=p.y-1.65
        if j%3==2:
            mid=V[links[j-1]]
            mid.y=min(mid.y,(v.y+V[links[j-2]].y)/2-1.6)
            me.vertices[links[j-1]].co=mid/1000
        me.vertices[k].co=v/1000
    if not move:
        for i,k in ((-1,links[1]),(0,links[-2])):
            p=V[sections['lining'][0][i]]
            V[k]=p+Vector((.025 if i==0 else -.025,0,0))
            me.vertices[k].co=V[k]/1000
        return
    for j,side in [(0,-1),(-1,1)]:
        tip=sections['lining'][0][j]
        end=V[links[1 if side==1 else -2]]
        aim=end+Vector((side*1.5,.1,.72))
        shift=aim-V[tip]
        for layer in ('cloak','lining'):
            for r,w in ((0,1),(1,.42)):
                for col,frac in ((j,1),(j-side,.44)):
                    k=sections[layer][r][col]
                    V[k]+=shift*w*frac
                    me.vertices[k].co=V[k]/1000
    me.update()
