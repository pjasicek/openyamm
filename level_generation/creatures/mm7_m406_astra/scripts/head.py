"""One continuous surface from the spike through rim, coif and open face to the chest."""
from portrait import *

cy=-15

def mask():
    rows=face_grid()
    soften(rows)
    for j,row in enumerate(rows):
        v=V[row[-1]]
        v.x=np.interp(j,[0,3,7,15,19,22,25],[55,56,56,51,48,40,33])
        v.y=np.interp(j,[0,4,8,17,21,25],[-61,-55,-59,-58,-57,-54])
    for k,v in enumerate(V):
        x,y,z=v
        d=1718-z
        # A broader jaw, high bridge, forward alae and a close full beard.
        v.y+=15-5*exp(-((d-165)/21)**2-(x/13)**2)
        v.y-=8*exp(-((d-213)/26)**2-(x/30)**2)
        v.y-=4*exp(-((d-176)/9)**2-((x-19)/6)**2)
        v.x*=.967+.12*exp(-((d-210)/25)**2)
        v.y+=cy
        if d<153:v.y-=5*exp(-((d-118)/15)**2)
        if d<94:v.z=1718-93
        v.z=1718-np.interp(d,[90,110,130,165,194,216,232,239],[197,208,218,257,284,311,337,345])
    for j,row in enumerate(rows[20:],20):
        for i,k in enumerate(row):
            v=V[k]
            f=(i/(len(row)-1))**2.5
            v.z=1718-([295,312,324,332,335,331][j-20]-f*(j-18)*3.2)
            v.y=cy-np.interp(i/(len(row)-1),[0,.25,.5,.75,1],
                            [[86,92,95,93,85,69][j-20], [85,92,95,92,84,68][j-20],
                             [81,86,89,86,77,64][j-20],[66,71,72,70,65,58][j-20], [48,49,50,51,52,53][j-20]])
    fair([row[-2] for row in rows]+[r[-1] for r in rows[1:-1]],.42,3)
    for i,(tag,f) in enumerate(zip(parts,F)):
        if tag!='Face':continue
        x,y,z=sum((V[k] for k in f),Vector())/len(f)
        d=1718-z
        line=np.interp(x,[0,9,18,31,42,52,57],[266,267,274,272,262,251,245])
        if d>=line and not (d>280 and x<24 and d<293+.1*x):parts[i]='Beard'
    # Break the moustache into two sweeps, blended into the beard at the mouth corners.
    for i,v in enumerate(V):
        x,y,z=v
        d=1718-z
        if d>260 and y<cy-60:
            v.y-=6*exp(-((d-271-.33*x)/7)**2)*min(x/8,1)
            v.y-=1.4*cos(.32*x+.06*d)*exp(-((d-318)/14)**2)
    # Round the angle of the jaw into the inset shadow along the hood.
    fair([k for j,row in enumerate(rows) if j>=6 for k in row[-4:] if k is not None],.48,6)
    for j,row in enumerate(rows):
        if j<17:continue
        for k in row[-4:]:
            v=V[k]
            v.x=min(v.x,49-(j-17)*1.23+(v.y+60)*.28)
    fair([k for r in rows[17:] for k in r[-5:]],.43,4)
    marks.update(chin=rows[24][0],jaw=rows[22][-1],temple=rows[3][-1])
    for idx,k in enumerate(rows[0]):
        v=V[k]
        v.x=idx*4.4
        v.z=1718-194-idx*.52
        v.y=cy-88+19*(v.x/54)**3
    for v in V:
        d=1718-v.z
        v.y-=5*exp(-((d-312)/23)**2-(v.x/25)**2)
        v.y+=3*exp(-((d-258)/17)**2)
    # Let the beard boundary follow cheek diagonals instead of square steps in the face grid.
    for i in range(len(F)):
        f=F[i]
        if parts[i]!='Face' or len(f)!=4:continue
        for j,k in enumerate(f):
            if all(any(parts[h]=='Beard' and k in g and other in g for h,g in enumerate(F))
                   for other in (f[j-1],f[(j+1)%4])):
                F[i]=(f[j-1],k,f[(j+1)%4])
                parts[i]='Beard'
                face('Face',f[j-1],f[(j+1)%4],f[(j+2)%4])
                break
    for i,(tag,f) in enumerate(zip(parts,F)):
        if tag!='Face': continue
        v=sum((V[k] for k in f),Vector())/len(f)
        if v.z<1437 or (v.x<26 and v.z<1443):parts[i]='Beard'
        if 1452<v.z<1458 and 5<v.x<14:parts[i]='Nostril'
    # Remove stair steps along the diagonal between cheek hair and the exposed skin.
    border={}
    for tag,f in zip(parts,F):
        for a,b in zip(f,f[1:]+f[:1]):
            key=tuple(sorted((a,b)))
            border.setdefault(key,set()).add(tag)
    links={}
    for (a,b),tags in border.items():
        if tags=={'Face','Beard'}:
            links.setdefault(a,[]).append(b)
            links.setdefault(b,[]).append(a)
    for k,neighbors in links.items():
        if len(neighbors)==2 and V[k].x>31:
            a,b=neighbors
            V[k]=V[k].lerp((V[a]+V[b])*.5,.73)
    # Keep a close-trimmed lip below the moustache and put weight in the level brow.
    for i,v in enumerate(V):
        x,y,z=v
        d=1718-z
        if d<219 and y<-61:
            v.z+=(z-1510)*.62*exp(-((d-208)/4)**2)*min(1,x/12)
        if 277<d<309:
            v.z+=.42*(d-283)*exp(-((d-288)/13)**2-(x/23)**4)
            v.y+=5*exp(-((d-291)/10)**2-(x/18)**4)
        if 221<d<271:
            v.y-=4.2*exp(-((d-251)/15)**2-((x-13)/6)**2)
        v.y-=3*exp(-((d-260)/9)**2-((x-32)/16)**2)
    # Carry the width of the cheekbones forward and round the corners of the square jaw.
    for i,v in enumerate(V):
        x,y,z=v
        d=1718-z
        if d>209:
            f=min(1,max(0,(d-210)/25))
            v.x+=f*min(1,max(0,(x-24)/17))*np.interp(d,[229,248,280,302,325,338],[3,5,5.6,6.6,6,2])
            v.y-=f*exp(-((x-40)/10)**2-((d-269)/36)**2)*6
            v.y-=2.2*exp(-((d-247)/17)**2-(x/15)**2)
        if 275<d<309 and x<31:
            v.z-=.78*(x/26)**2
            v.z-=.34*(v.z-1434.2)*exp(-((d-285)/10)**2-(x/18)**4)
            v.y+=2.1*exp(-((d-289)/6)**2-(x/16)**4)
        if d>305:v.z+=3.2*min(1,(d-305)/23)
    # Sweep the moustache over the cupid's bow and turn the hair down at both corners.
    for v in V:
        x,y,z=v
        if y<-75:
            v.y-=3.1*exp(-((z-1443+.25*x)/6.7)**2-(x/23)**4)*(.64+.36*min(1,x/7))
            v.y-=2*exp(-((z-1433)/10)**2-((x-26)/8)**2)
        if z<1425:
            t=min(1,(1425-z)/31)
            v.z+=t*(11*(min(1,x/39)**2)-2.4)
            v.y-=t*4.5*exp(-(x/32)**2)
    for k in set(k for t,f in zip(parts,F) if t=='Brow' for k in f):
        v=V[k]
        v.z=1510+(v.z-1510)*1.5
        v.y-=2
    return rows

def hood():
    rows=mask()
    ids=mirror(0,0)
    marks.update({k+'R':ids[i] for k,i in marks.items()})
    start,first=len(V),len(F)
    faceedge=[r[-1] for r in rows]+rows[-1][-2::-1]
    sharp(faceedge)
    # The opening rolls forward at the cheek and turns underneath the jaw.
    lip=[pt(x,cy+y,d) for x,y,d in [
        (58,-66,201),(58,-59,210),(59,-57,227),(60,-55,245),(58,-54,264),
        (56,-54,282),(54,-54,296),(50,-55,310),(44,-58,322),(33,-60,334),(18,-63,341),(0,-65,343)]]
    join(faceedge[:18],lip[:6],'Gusset')
    join(faceedge[17:26],lip[5:9],'Gusset')
    join(faceedge[25:],lip[8:],'Gusset')
    sharp(lip)
    marks.update(opening=lip[2],cheekline=lip[4],jawline=lip[7],throat=lip[-1])
    ridge=[xyz(V[k]+Vector((4 if i<11 else 0,1 if i==0 else -3, -max(0,i-5)*.8))) for i,k in enumerate(lip)]
    join(lip,ridge,'Coif')
    # Radial profile rounds into a mildly flared cape.
    arcs=[]
    for i,(d,w,b) in enumerate([(207,87,80),(234,87,79),(251,86,78),(273,84,78),(300,87,80),
                                (313,93,85),(324,103,97),(334,111,109)]):
        a=[]
        for j in range(11):
            t=.93+(pi-.93)*j/10
            a.append(pt(w*sin(t),cy+7-b*cos(t),d+(1-cos(t))*8*max(0,1-i/4)+max(0,(i-4)/3)*(16*sin(t)**2+15*max(0,-cos(t))*sin(tau*(1-t/pi)))+
                        (max(0,cos(t))**2*66)*max(0,(i-3)/4)))
        if arcs:join(arcs[-1],a,'Coif')
        arcs.append(a)
    for i in range(4):join(ridge[i:i+2],[arcs[i][0],arcs[i+1][0]],'Coif')
    arc=[pt(x,cy+y,d) for x,y,d in [(56,-68,324),(65,-65,336),(76,-63,344),(88,-61,351)]]
    join(ridge[4:8],[arcs[4][0],arcs[5][0],arc[0]],'Coif')
    face('Coif',arcs[5][0],arcs[6][0],arc[1],arc[0])
    face('Coif',arcs[6][0],arcs[7][0],arc[3],arc[2],) 
    face('Coif',arcs[6][0],arc[2],arc[1])
    prev=ridge[7:][::-1]+arc[:1]
    for j,(d,y,w) in enumerate([(357,75,66),(369,81,82),(379,86,88)]):
        row=[pt(w*sin(.97*t)/sin(.97),cy-y*cos(.81*t),d-(19+9*j)*t*t) for t in (0,.2,.4,.6,.8)]
        row.append(arc[j+1])
        join(prev,row,'Coif')
        prev=row
    hem=prev+arcs[-1]
    fair(set(sum([a[:-1] for a in arcs[1:-1]],[]) +arc[:3]+ridge[1:-1]),.34,2)
    top=rows[0]+lip[:1]+ridge[:1]+arcs[0]
    other=mirror(start,first,ids)
    def full(a):return a+[other[k] for k in a[-2:0:-1]]
    hem=full(hem)
    for k in hem:
        v=V[k]
        v.z=1718-np.interp(v.y-cy,[-90,-50,0,45,75,118],[377,361,342,334,330,334])
        v.z+=4*exp(-((v.y-25)/35)**2)
    # Keep the mail above the turn of the leather.
    sharp(hem,True)
    bound=[xyz(V[k]+Vector((V[k].x*.026,(V[k].y-cy)*.03,-9))) for k in hem]
    len_before=len(F)
    join(hem,bound,'Binding',True)
    for j in [0,2,4,27,29]:stud(len_before+j,3.3)
    sharp(bound,True)
    marks.update(hem=bound[0],hemRear=bound[len(bound)//2],hemSide=max(bound,key=lambda k:V[k].x))
    return full(top),bound

def helmet(inner):
    # Eight gores, each with a raised strap. The bottom two rolls trap the riveted band.
    prev=None
    for j,(d,r,n) in enumerate([(0,1.3,8),(32,8,8),(34,10,8),(37,9,8),(76,18,12),
          (79,22,16),(91,25,16),(95,31,32),(105,47,32),(122,67,32),(143,83,32),
          (166,94,32),(183,97,32),(184,101,32),(188,101,32),(189,99,32),
          (209,99,32),(210,101,32),(214,100,32)]):
        row=[]
        for i in range(n):
            t=tau*(i-.5)/n
            raised=7<=j<=12 and i%4 in (0,1)
            if raised:t=pi/4*(i//4)+(1 if i%4 else -1)*min(.18,9/r)
            a=r+(2 if raised else 0)
            row.append(pt(a*sin(t),cy-a*cos(t)*1.074+max(0,4-d*.036),d-(min(17,.169*r)*min(1,max(.08,(d-93)/80))*cos(t) if j else -1.7)))
        if j==0:
            marks['tip']=pt(0,cy+4,0)
            for i,k in enumerate(row):face('Crest',marks['tip'],row[i-1],k)
        else:
            name='Crest' if j<8 else 'Dome' if j<=12 else 'Band' if j==16 else 'Rim'
            ix=len(F)
            join(prev,row,name,True)
            if j in [2,3,5,7,12,13,14,15,16,17,18]:sharp(row,True)
            if 8<=j<=12:
                for i in range(0,n,4):
                    parts[ix+i]='Crest'
                    sharp([prev[i],row[i]])
                    sharp([prev[i+1],row[i+1]])
                    if j in (9,10,11,12) and (i%8==0 or j in (10,12)):
                        stud(ix+i,4.4,name=f'plate{j}_{i//4}')
            if j==16:
                for i in range(0,n,2):stud(ix+i,5.7,name=f'band{i//2}')
            if j==6:
                for i in range(0,n,2):stud(ix+i,3.8,name=f'base{i//2}')
        if j in (1,5,7,13,18):
            for i,k in enumerate(row):marks[f'row{j}_{i}']=k
        prev=row
    # Forehead sampling is much denser than at the back. Align both temple turns.
    face('Gusset',row[0],row[1],inner[0])
    for sign in (-1,1):
        a=[row[(1 if sign==1 else 0)+sign*i] for i in range(16)]
        b=[inner[sign*i] for i in range(26)]
        for i,j,u,v in [(0,2,0,9),(2,3,9,13),(3,5,13,15),(5,15,15,25)]:
            join(a[i:j+1],b[u:v+1],'Gusset')
    face('Gusset',row[16],row[17],inner[25])
