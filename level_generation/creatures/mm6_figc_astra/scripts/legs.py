"""Plate boundaries turn directly into hose and rear straps. All heights in mm."""
from mesh import *

stations=[]
def legs():
    start,first=len(V),len(F)
    # Centre front to centre back and round the fork. The hip closes under the belt.
    hips=[]
    for z,w,f,b in [(1031,162,100,107),(964,180,111,105),(897,193,111,110),(822,202,111,112)]:
        row=[]
        for i in range(13):
            t=pi*i/12
            row.append(xyz((w*sin(t)+(3.3 if i in (4,8) and z>910 else 0),-f*cos(t) if i<6 else -b*cos(t),z-8*abs(cos(t)))))
        hips.append(row)
    for a,b in zip(hips,hips[1:]):join(a,b,'Mail')
    sharp(hips[0])
    fork=[xyz((0,y,z)) for y,z in [(88,794),(40,783),(0,776),(-41,781),(-85,794)]]
    prev=hips[-1]+fork
    sharp([prev[12]]+fork+[prev[0]])
    # Each steel patch has its own raised perimeter. Only the return touches the mail.
    rows=[]
    for j,(z,x,y,w,f,b) in enumerate([
        (777,105,0,100,106,100),(732,118,0,96,102,94),(703,131,0,92,101,96),
        (637,149,0,83,86,86),(570,161,4,73,71,77),(558,164,5,71,75,72),
        (543,167,6,71,84,66),(510,170,7,72,93,61),(482,174,10,69,89,61),
        (458,177,10,65,81,59),(447,179,12,61,72,57),(431,181,15,62,69,55),
        (397,185,20,65,64,61),(359,190,25,66,59,63),(319,196,30,61,54,60),
        (238,205,34,48,48,48),(190,210,29,43,45,43),(143,215,23,43,43,42),
        (122,216,20,43,45,44)]):
        row=[]
        for i in range(12):
            m=min(i,12-i)
            a=radians([0,31,60,84,96,138,180][m])*(1 if i<=6 else -1)
            u,c=sin(a),cos(a)
            lift=0
            if j in (1,2):lift=(23*u-6*max(c,0))*(1 if j==1 else .58)
            if j in range(4,12):
                fronts=[[7,-4,-12,0],[6,-4,-10,0],[37,12,-4,0],[9,4,0,0],
                        [-10,2,4,0],[-27,2,12,0],[1,6,9,0],[9,-4,-10,-14]]
                lift=fronts[j-4][m] if m<4 else ([-14,-3,10][m-4] if j==11 else 0)
            if j>=16:lift=(15*abs(c)**4-8)*(.5 if j==16 else 1)
            ridge=(7 if j<=4 else 24 if 6<=j<=9 else 12 if 11<=j<=17 else 0)
            y1=y-(f if c>=0 else b)*c-ridge*max(c,0)**7
            y1+=11*exp(-((z-493)/81)**2)*max(0,c)-6*exp(-((z-385)/140)**2)*max(0,-c)
            if 6<=j<=9:y1-=6*max(0,c)**2*sin((j-6)*pi/3)
            row.append(xyz((x+(w+7*exp(-((z-734)/96)**2)*max(0,u)+5*exp(-((z-400)/100)**2))*u,y1,z+lift)))
        rows.append(row)
    join(prev[:7],rows[0][:4],'Mail')
    join(prev[6:13],rows[0][3:7],'Mail')
    join(prev[12:]+prev[:1],rows[0][6:]+rows[0][:1],'Mail')
    plated=set()
    for lo,hi,left,right,tag in [(1,4,-3,3,'Thigh'),(6,9,-2,2,'Knee'),
                                  (11,17,-3,3,'Shin'),(11,17,4,8,'Calf')]:
        src=[[rows[j][k] for k in range(left,right+1)] for j in range(lo,hi+1)]
        for j in range(lo,hi):
            for k in range(left,right):plated.add((j,k%12))
        def rim(q):
            return q[0][:-1]+[r[-1] for r in q[:-1]]+q[-1][:0:-1]+[r[0] for r in q[:0:-1]]
        border=rim(src)
        grid=[]
        for j,row in enumerate(src):
            centre=(V[rows[lo+j][3]]+V[rows[lo+j][9]])*.5
            out=[]
            for k,i in enumerate(row):
                d=V[i]-centre
                d.z=0
                raised=V[i]+5.5*d.normalized()
                if i in border:out.append(xyz(raised))
                else:
                    V[i]=raised
                    out.append(i)
            grid.append(out)
        join(border,rim(grid),'Trim',True)
        sharp(rim(grid),True)
        if tag=='Knee':sharp([row[2] for row in grid])
        sharp(border,True)
        for a,b in zip(grid,grid[1:]):join(a,b,tag)
    for j,(a,b) in enumerate(zip(rows,rows[1:])):
        for k in range(12):
            if (j,k) not in plated:
                tag='Strap' if j in (1,3,7,12,16) else 'Mail'
                face(tag,a[k],a[(k+1)%12],b[(k+1)%12],b[k])
    sharp(rows[-1],True)
    sabaton(rows[-1])
    ids=mirror(start,first)
    stations.extend([rows, [[ids[k] for k in row] for row in rows]])
    return hips[0]+[ids[k] for k in hips[0][-2:0:-1]]

def sabaton(prev):
    # Stepped transverse lames over a high instep. A narrow waist separates ball and heel.
    for j,(z,w,f,b,side,arch) in enumerate([
        (111,47,54,63,5,7),(100,49,71,71,2,21),(96,45,66,68,1,20),
        (84,53,101,72,-14,24),(79,50,95,71,-15,23),
        (69,56,136,72,-29,22),(64,53,130,71,-30,21),
        (56,58,168,72,-42,21),(51,55,162,71,-43,19),
        (44,58,195,72,-51,18),(33,58,206,73,-59,10),
        (19,58,211,74,-62,0),(8,60,212,74,-63,0),(0,60,212,74,-63,0)]):
        row=[]
        for i in range(12):
            t=i*pi/6
            c,u=cos(t),sin(t)
            y=side-(f+side)*max(c,0)**.68+(b-side)*max(-c,0)**.8
            y*=.905 if y<0 else 1
            x=218-(y-16)*.166+w*u*(.94+.08*c)
            height=z-arch*u*u
            if c<=.01:height=[102,88,82,74,68,61,55,49,43,37,31,24,16,8][j]+(4*(-c) if j<11 else 0)
            if c<=.01:
                # The cup is continuous. Each leading edge descends along the side.
                x=218-(y-16)*.166+(48+10*min(1,j/9))*u*(.94+.08*c)
                if i in (3,9) and 3<=j<=10:
                    height=[62,55,47,41,35,31,28,25][j-3]
                    x+=u*(1.7 if j in (3,5,7) else 0)
                if i in (3,9) and j>=11:height=[22,16,8][j-11]
                if i in (4,8):height=[99,86,80,48,46,34,32,25,23,20,17,14,11,8][j]
                if i in (4,8) and j>=3:
                    y=31
                    x=215.51+u*(52+min(5,(48-height)/6))
            if j<11:height+=(4 if j<8 else .65)*max(c,0)**12
            if j>=11 and c>.01:height=[18,8,0][j-11]
            row.append(xyz((x,y,height)))
        tag='Sole' if j==13 else 'Trim' if j in (2,4,6,8) else 'Steel'
        join(prev[-3:]+prev[:4],row[-3:]+row[:4],tag)
        join(prev[3:10],row[3:10],tag if j in (2,13) else 'Steel')
        if j in (4,6,8):parts[-1]=parts[-6]='Trim'
        if j in (1,2,12,13):sharp(row,True)
        if 3<=j<=8:sharp(row[-3:]+row[:4])
        prev=row
    cap(prev[-3:]+prev[:4],'Sole')
    rear=prev[3:10]
    heel=[xyz((*V[k][:2],0)) for k in rear]
    join(rear,heel,'Sole',True)
    sharp([rear[0],rear[-1]])
    close(heel,'Sole')
