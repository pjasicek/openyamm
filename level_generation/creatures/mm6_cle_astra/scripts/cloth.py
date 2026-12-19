from mesh import *

pairs={}
hem=[]
panels=[]
cape=[]
def line(first,start,tag,thickness):
    # The outer and inner layers have identical connectivity, including each slit.
    edges={}
    normals={k:Vector() for k in range(start,len(V))}
    for f in F[first:]:
        for j,k in enumerate(f):
            a,b=f[j-1],f[(j+1)%len(f)]
            normals[k]+=(V[b]-V[k]).cross(V[a]-V[k]).normalized()
            if (k,a) in edges:del edges[k,a]
            else:edges[a,k]=1
    inside={k:xyz(V[k]-n.normalized()*thickness) for k,n in normals.items()}
    # Lock diagonals on non-planar folds, so both sides of the cloth bend the same way.
    for j,f in enumerate(F[first:],first):
        if len(f)==4:
            a,b,c,d=[V[k] for k in f]
            if tag=='Lining' or abs((a-b).cross(c-b).normalized().dot(d-b))>2:
                if (b-d).length<(a-c).length:f=f[1:]+f[:1]
                F[j]=f[:3]
                face(parts[j],f[0],*f[2:])
    for f in F[first:]:
        face(tag,*(inside[k] for k in f[:1]+f[:0:-1]))
    for a,b in edges:
        sharp([a,b])
        sharp([inside[a],inside[b]])
        face('Piping' if tag=='Inner' else 'Binding',a,b,inside[b],inside[a])
    pairs.update(inside)

def cloak():
    first,start=len(F),len(V)
    # The collar turns into a continuous shoulder curve. A denser arc defines the opening.
    for j,(n,w,f,b,z,bump) in enumerate([
        (24,74,72,72,1490,-15),(24,77,75,75,1484,-15),(24,90,84,86,1471,-13),
        (24,141,91,100,1460,-10),(32,187,101,108,1435,13),(32,226,109,120,1400,22),
        (32,250,124,134,1357,42),(32,265,134,146,1303,66)]):
        row=[]
        for i in range(n):
            a=tau*i/n
            c,u=cos(a),sin(a)
            x=w*u
            y=-(f if c>=0 else b)*c
            h=z+bump*(c if j<4 else u*u)
            if j<3:
                y-=12-j+4*max(0,-c)
                h+=u*u*[21,13,2][j]
                x+=u*[3,2,0][j]
            else:
                y*=1+.23*u*u
                h+=max(0,-c)*7
                y+=j*.52*sin(6*a+.4*j)*max(0,-c)
            m=min(i,n-i)
            if j==7:
                h=[1303,1305,1309,1314,1321,1331,1346,1361,1368,1364,1347,1300,1319,1325,1320,1312,1310][m]
                if m in (9,10,11):y=[40,75,103][m-9]
                if m==11:x=240*np.sign(u)
            if j==6 and m>=8:
                h+=[0,-1,-5,-16,-7,0,0,0,0][m-8]
                if m==11:x=222*np.sign(u)
            row.append(xyz((x,y,h)))
        if j: join(prev,row,'Collar' if j<=2 else 'Cloak',True)
        if j==3:sharp(prev,True)
        prev=row
        cape.append(row)
    prev=prev[11:22]
    edgeL=[prev[0]]
    edgeR=[prev[-1]]
    for j,(z,width,edge,back,fold) in enumerate([
            (1242,249,110,157,8),(1111,266,108,172,13),(937,291,81,185,16),
            (738,326,48,202,20),(519,364,12,212,25),(309,401,-17,238,30),(150,435,-36,269,37)]):
        row=[]
        count=44 if j==6 else 22
        for i in range(count+1):
            t=2*i/count-1
            q=-sin(1.295*t)/sin(1.295)
            # The two main folds sweep from the blades. Shorter flutes open below the waist.
            phase=pi*(5.05*t+.15*sin(5*t-.25)+(.32-j*.064)*cos(3*t))+.22
            loft=.48+.52*exp(-((abs(t)-.36)/.19)**2)
            strength=loft+(1-loft)*max(0,(j-2)/4)
            wave=fold*(.70*sin(phase)+.23*sin(.51*phase+.7))*strength
            fade=1-.60*t**6
            x=q*width+wave*q*.15
            y=edge+(back-edge)*cos(t*pi/2)+wave*fade
            if j>=5:
                # Sweep the flutes into a continuous lower curve, broadening near the two returns.
                y-=wave*fade*(.39 if j==5 else .9)
                x-=wave*q*.12
            h=z+(j/6)**2*(8*t*t-11.4*sin(phase)+4*sin(2.4*pi*t+.17))
            if j==6:
                h=z+8*t*t-(7+5*min(1,abs(t)*2))*sin(pi*(4.35*t+.12*t*t+.36*t**3)) + 2.1*sin(3*pi*t+.65)
                y-=wave*fade*.1
            # Preserve the sweep and depth of the two unequal returns in the side masters.
            y+=[2,4,3,2,2,9,27][j]*exp(-11*t*t)-29*(j/6)**1.55*t**7
            x-=np.sign(x)*(3+2*j)*t**8
            row.append(xyz((x,y,h)))
        join(prev,row,'Cloak')
        edgeL.append(row[0])
        edgeR.append(row[-1])
        prev=row
        cape.append(row)
    outline=cape[7][21:]+cape[7][:11]+edgeL[:-1]+prev+edgeR[-2:0:-1]
    near=cape[6][21:]+cape[6][:11]+[cape[6][11]]+[r[1] for r in cape[8:-1]]+[cape[-2][i//2] for i in range(len(prev))]+[r[-2] for r in cape[-2:7:-1]]
    assert len(near)==len(outline)
    for k,j in zip(outline,near):
        d=(V[k]-V[j]).normalized()
        if k in prev:d=Vector((0,0,-1))
        if k in (edgeL[0],edgeR[0]):d=Vector((.35*np.sign(V[k].x),-.3,-.88))
        hem.append(xyz(V[k]+d*11))
    sharp(outline,True)
    join(outline,hem,'Piping',True)
    line(first,start,'Inner',-5.5)
    for row in cape[:2]:
        for k in row:
            v=V[pairs[k]]
            v.x*=1-.073*abs(v.x/72)
            v.y-=2.65*max(0,(v.y+12)/72)**2*abs(v.x/51)

def skirt():
    for side in (-1,1):
        first,start=len(F),len(V)
        rows=[]
        for j,(z,w,r,sideY) in enumerate([(1013,156.7,133.7,0),(952,185,142,3),(834,205,145,30),
                          (657,212,156,50),(488,202,161,67),(332,181,164,79)]):
            if side==1:sideY+=29*max(0,(j-2)/3)
            row=[]
            for i in range(11):
                t=i/5-1
                a=np.clip(t*pi*.5,-1.405,1.405) if j==0 else t*1.34
                if j==0 and side==1:r=124.7
                shape=.76*sin(3.55*pi*t+.37*j+.35)+.44*cos(2.5*pi*t-.49*j)
                fold=shape*[0,8,12,16,16,18][j]
                x=w*sin(a)+fold*t*.19+4*j/5
                if j==0 and abs(t)==1:x=147.8*t
                y=side*(sideY+(r-sideY)*cos(a)+fold)
                h=z+max(0,j-2)**2*(7*abs(t)**3+1.36*sin(4*t+.45)+1.85*t)
                row.append(xyz((x,y,h)))
            if j: join(prev,row,'Skirt')
            prev=row
            rows.append(row)
        panels.append(rows)
        line(first,start,'Lining',side*4.8)
