from body import *

def legs(hips,s):
    start,first=len(V),len(F)
    prev=hips[0][3:]+hips[0][:3]
    groups={}
    for d,x,y,w,r,t in [
        (570,61,4,50,48,'Gusset'),
        (578,65,5,52,49,'Rim'),(614,69,6,50,50,'Plate'),(651,72,7,40,41,'Plate'),
        (660,73,7,40,42,'Rim'),(661,75,7,36,39,'Gusset'),(676,78,7,35,37,'Gusset'),
        (677,78,7,40,44,'Gold'),(693,79,7,43,51,'Gold'),
        (704,80,8,43,52,'Gold'),(719,81,9,36,44,'Gold'),
        (722,82,9,34,38,'Gusset'),(729,83,12,34,37,'Gusset'),(733,83,12,37,42,'Rim'),
        (758,86,20,42,46,'Plate'),(778,89,27,46,48,'Plate'),
        (779,89,27,48,49,'Rim'),(788,89,28,48,49,'Rim'),(790,89,28,45,46,'Gusset'),
        (819,91,31,42,45,'Plate'),(850,94,34,32,36,'Plate'),(861,95,34,29,35,'Strap'),
        (895,98,33,23,29,'Plate'),(941,100,30,31,39,'Plate'),
        (944,100,30,32,40,'Rim'),(945,100,30,28,35,'Gusset')]:
        row=[]
        for i in range(14):
            a=tau*i/14
            f=max(0,cos(a))
            b=max(0,-cos(a))
            X=x+w*sin(a)
            Y=y-r*cos(a)
            D=d
            if 651<=d<=734:
                D+=f**2*np.interp(d,[651,681,698,716,734],[-10,-10,0,13,13])
                if 677<=d<=719:
                    Y-=b*(r-37)
                    wing=max(0,(sin(a)-.7)/.3)
                    X+=wing*(7 if d in (693,704) else 3)
                    D+=(d-698)*(.32*wing-.33*b)
                    D-=wing*3
                    Y-=f*f*(6 if d in (693,704) else 1)
            if 758<=d<=819:D+=6*cos(a)
            if d in (660,661):D+=13*f+11*(1-f)
            if d in (729,733):D-=6*f
            if 733<=d<=944:Y-=5*f**9
            if d>=941:D+=(1-f)*10-10*f
            row.append(p(X,Y,D))
        hard=d not in (570,614,651,693,704,758,819,895,919)
        ix=len(F)
        strip(prev,row,t if d!=570 else 'Plate',hard)
        if 677<=d<=719 or t=='Strap' or d==788:
            for i in range(14):
                if (5 if 677<=d<=719 else 4)<=i<=9:parts[ix+i]='Strap' if d in (693,704,788,861) else 'Gusset'
                elif t=='Strap':parts[ix+i]='Plate'
        if d==704:
            for i in (3,4,10):stud(ix+i,10 if i==3 else 7,'Rivet')
        # A light mail tongue opens in front. Keep the shadow on the return of the rigid edge.
        if d in (676,729):
            for i in [0,1,2,11,12,13]:parts[ix+i]='KneeMail'
        groups[d]=row
        prev=row
    # Sabaton. Drop the sides of each transverse lame into the welt.
    footStart=len(V)
    sole=[]
    last=None
    for j,(y,w,z) in enumerate([(63,21,40),(40,27,46),(12,29,55),(-5,31,56),(-23,32,49),
                                 (-44,34,43),(-63,35,37),(-79,31,33),(-88,22,29),(-91,15,19)]):
        row=[]
        for i in range(9):
            if j==1 and 2<=i<=6:
                row.append(None)
                continue
            a=pi*(i-4)/8
            x=w*sin(a)
            height=8+(z-8)*cos(a)**.72
            row.append(p(100+x+.199*(30-y),y+.199*x+(-4 if j==9 else 4 if not j else 0)*cos(a),1000-height))
        if last:
            if j in (4,5,6,7):
                low=[xyz(V[k]+Vector((0,-2,-4.7*sin(i*pi/8)))) for i,k in enumerate(last)]
                join(last,low,'Gusset')
                sharp(last)
                sharp(low)
                sole.append(low[0])
                sole.insert(0,low[-1])
                last=low
            if j in (1,2):
                join(last[:2],row[:2],'Plate')
                join(last[-2:],row[-2:],'Plate')
            else:join(last,row,'Lames')
        if j==0:
            rear=row
            sole=row[::-1]
        else:
            sole.append(row[0])
            sole.insert(0,row[-1])
        if j==1:mid=row
        if j==2:
            ankle=row[1:-1]+[mid[-2]]+rear[-2:0:-1]+[mid[1]]
            join(prev,ankle[3:]+ankle[:3],'Plate',True)
        last=row
    sole+=last[1:-1]
    sharp(sole,True)
    base=[xyz((V[k].x,V[k].y,0)) for k in sole]
    strip(sole,base,'Sole')
    # Paired edges follow the sides of the foot around the toe and heel.
    center=xyz((171,10,0))
    for j,k in enumerate(base):face('Sole',k,base[j-1],center)
    foot=list(range(footStart,len(V)))
    ids=mirror(start,first,dict(zip(*hips)))
    s['legs']=[groups,{d:[ids[k] for k in row] for d,row in groups.items()}]
    s['feet']=[foot,[ids[k] for k in foot]]
