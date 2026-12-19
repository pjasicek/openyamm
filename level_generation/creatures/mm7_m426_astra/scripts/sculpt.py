from mesh import *

def refine(rows,ids,neck,eye_surface,ear_surface):
    depth=[68,75,82,89,95,100,107,112,118,123,128,134,140,146,153,158,160,162,165,168,170,174,176,178,180,185,190,192,195,198,201,204,207,210,213,216,218,220,223,226,228,230,231,232,232.5]
    profile=[94,96.6,98.3,100,101.5,103,104.5,104,102,100.8,102,106,111,115,121,123,123,122,119.3,113.5,110,109,110,110,112,111,108,109,110,110,107,104.8,104,104,105.5,106,106,106,105.5,104,102,100,98,95,94]
    faceverts={i for name,f in zip(parts,F) if name in ('Face','Lip','Brow') for i in f}
    for i in faceverts:
        v=V[i]
        x,y,z=v
        x=abs(x)
        d=1649.7-z
        if d<120 and y<-46:
            v.z+=2.0*exp(-((x-15)/17)**2-((d-112)/6)**2)
            v.x*=1+.061*exp(-((x-55)/6)**2-((d-113)/8)**2)
        if 160<d<235:
            width=np.interp(d,[160,170,182,190,200,208,216,224,233],[1,1,.95,.90,.86,.81,.76,.82,1.])
            v.x*=1+(width-1)*min(1,max(0,(x-24)/19))
        if y<-72 and 175<d<213 and x<38:
            m=min(1,(d-175)/10,(213-d)/10,(38-x)/10)
            v.x*=1-.117*m
            v.z+=1.2*min(1,x/23)**2*m
            v.y-=m*exp(-((x-24)/6)**2)*3
        if y<-79 and 145<d<177:
            v.y-=3*exp(-((x-13)/5)**2-((d-165)/5)**2)
    for k,v in ear_surface.items():
        v.z-=3*exp(-((1649.7-v.z-146)/8)**2-((v.y-4)/8)**2)
        v.x+=1.1*exp(-((v.y-4)/12)**2)
        V[k]=v.copy()
        V[ids[k]]=Vector((-v.x,v.y,v.z))
    for k,v in eye_surface.items():
        v.y+=2.8*exp(-((v.x-32)/22)**4)
        V[k]=v.copy()
        V[ids[k]]=Vector((-v.x,v.y,v.z))
    for j,(d,y) in enumerate([(208,104),(216,106),(223,105.5),(230,100),(233.2,90),(232,60)],20):
        row=rows[j]
        baseline=V[row[0]].copy()
        for k in row:
            v=V[k]
            f=exp(-(v.x/23)**2)
            v.z+=f*(1649.7-d-baseline.z)
            v.y-=f*(y+baseline.y)
            if j==24:
                v.z=max(1416.5+.007*v.x*v.x,v.z)
            V[ids[k]]=Vector((-v.x,v.y,v.z))
    # Fit the sagittal section, preserving the local curvature on either side.
    samples=sorted((1649.7-V[i].z,V[i].y) for i in faceverts
                   if abs(V[i].x)<.01 and V[i].y<-76 and V[i].z>1417)
    ds,ys=np.array(samples).T
    for i in faceverts:
        v=V[i]
        d=1649.7-v.z
        x=abs(v.x)
        if v.y<-54 and 62<d<231:
            radius=np.interp(d,[62,109,123,155,172,184],[50,32,12,9,10,19])
            v.y-=min(1,(-54-v.y)/24)*exp(-(x/radius)**2)*(np.interp(d,ds,ys)+np.interp(d,depth,profile))
        if x<23 and 84<d<118 and v.y<-81:
            v.y+=.76*exp(-(x/21)**4)*(-np.interp(d,depth,profile)+.008*x*x-v.y)
    # Round off the corners of the orbit where the lid inserts into the bridge.
    margin=set(eye_surface)|{ids[k] for k in eye_surface}
    fair([i for i in faceverts-margin if V[i].y<-76 and 7<abs(V[i].x)<38 and
          102<1649.7-V[i].z<140 and i not in marks.values()],.39,3)
    for k in (marks["brow_inner"],marks["brow_inner_R"]):V[k].z-=.72
    # Shape the jaw angle before bringing the throat up behind it. The midline
    # follows the profile while the lateral return meets a cylindrical neck.
    for j,row in enumerate(rows):
        if j<12:continue
        for i,k in enumerate(row):
            if k is None:continue
            v=V[k]
            x,y,z=v
            d=1649.7-z
            if j>=19 and i>=2:
                v.y-=9*exp(-((x-29)/13)**2-((d-218)/15)**2)
                v.x+=6.6*exp(-((x-27)/13)**2-((d-219)/14)**2)
            if j>=20 and i>=10:
                v.x=max(v.x,np.interp(i,[10,11,12,13,14],[36,40,44,47,48.5]))
            if j>=17 and y<-29 and x>29:
                v.y-=6.5*exp(-((d-197)/17)**2)
            if j>=18 and i==len(row)-1:
                v.x=np.interp(d,[190,198,205,209,221],[57.8,55.8,53,51.3,51])
            if j>=21 and i>=12:
                v.x=np.interp(i,[12,13,14],[44,49.5,51.1])+max(0,(209-d)*.45)
            V[ids[k]]=Vector((-v.x,v.y,v.z))
    for j,k in enumerate(neck[1:8],1):
        v=V[k]
        v.x,v.y,v.z=[(50,9,1429),(48,19,1429),(44,29,1430),(39,37,1431),
                     (32,44,1431),(25,46,1430),(18,49,1429)][j-1]
        V[ids[k]]=Vector((-v.x,v.y,v.z))
    for k in neck[8:]:
        v=V[k]
        v.z=1429
        v.y-=5
        V[ids[k]]=Vector((-v.x,v.y,v.z))
    # Round the vermilion and build the alar crescent on either side of the tip.
    for k in faceverts:
        x,y,z=V[k]
        a=abs(x)
        d=1649.7-z
        if y>-63:continue
        V[k].y-=3.5*exp(-((a-14)/4)**2-((d-166)/4)**2)
        V[k].y+=2.1*exp(-((a-18)/2)**2-((d-166)/7)**2)
        V[k].y-=2*exp(-((a-33)/19)**2-((d-112)/5)**2)
        V[k].y-=1.8*exp(-((a-17)/10)**2-((d-198)/5)**2)
    # Redistribute the short edges between the lip corners and jaw.
    fair([k for k in faceverts if 16<abs(V[k].x)<52 and V[k].y<-29 and
          1430<V[k].z<1471 and (abs(V[k].x)>29 or V[k].z<1447)],.46,4)
    # Keep a convex cheek from the lower lid to the jaw, then turn the
    # underside of the jaw into the neck behind the chin.
    side=[k for k in faceverts if 138<1649.7-V[k].z<201 and 20<abs(V[k].x)<66 and V[k].y<-17
          and k not in marks.values()]
    fair(side,.42,5)
    for k in side:
        v=V[k]
        v.y-=2.2*exp(-((1649.7-v.z-177)/21)**2-((abs(v.x)-49)/20)**2)
    for j in range(20,26):
        for i,k in enumerate(rows[j]):
            v=V[k]
            if j in (20,21,22,23) and 1<=i<=10:
                v.y-=3*exp(-((v.x-24)/10)**2)
            if i>=12 and j>=22:
                v.x=[42.5,48.6,51][i-12]
                v.y=[-30,-17,-3][i-12]
            V[ids[k]]=Vector((-v.x,v.y,v.z))
    # Ease the planes below the ear into the jaw return.
    fair([i for i in faceverts if 50<abs(V[i].x)<68 and -42<V[i].y<12 and
          1438<V[i].z<1492],.32,2)
    for i in faceverts:
        x,y,z=V[i]
        if y>-40 and abs(x)>42 and 1440<z<1491:
            V[i].x+=np.sign(x)*1.1*exp(-((z-1461)/11)**2)
        if 1<y<27 and 1457<z<1471:
            V[i].x=np.sign(x)*min(abs(V[i].x),61.3+.34*(z-1461))
        if y<-60:
            # Lift the outer wing above a narrow, curved nostril.
            V[i].z+=1.2*exp(-((abs(x)-14)/3.2)**2-((z-1482)/5)**2)
            V[i].y+=1.6*exp(-((abs(x)-10)/2.4)**2-((z-1481)/2.5)**2)
            V[i].y-=1.7*exp(-((abs(x)-40)/16)**2-((z-1534)/5)**2)
    # Blend the forehead into the upper hairline. The irregular fan at
    # the part needs a common tangent on both sides of each diagonal.
    for i in faceverts:
        x,y,z=V[i]
        d=1649.7-z
        if y<-75 and 60<d<103:
            w=np.clip((47-abs(x))/11,0,1)*np.clip((103-d)/8,0,1)*np.clip((d-67)/10,0,1)
            V[i].y+=w*(-np.interp(d,depth,profile)+.0081*x*x-y)
    # The outer socket joins the brow in one arc above the eyelid fold.
    edge=max(eye_surface)+1
    brow=[V[i] for i in rows[2][4:11]]
    for i in range(edge,edge+48):
        v=V[i]
        x,y,z=v
        if z>1529 and 21<x<55:
            w=np.clip((x-21)/5,0,1)*np.clip((z-1529)/4,0,1)
            by,bz=[np.interp(x,[p.x for p in brow],[p[j] for p in brow]) for j in (1,2)]
            v.y+=w*(by+.15*max(0,bz-z-1)**1.5-y)
            V[ids[i]]=Vector((-v.x,v.y,v.z))
    for j,f in enumerate(F):
        if parts[j]!='Face':continue
        x,y,z=sum((V[k] for k in f),Vector())/len(f)
        if z<1438 and y>-29 and abs(x)>36: parts[j]='Neck'
    fair([i for i in faceverts if V[i].y<-85 and 194<1649.7-V[i].z<205],.29,2)
    fair([i for i in faceverts if V[i].y<-54 and 46<abs(V[i].x) and 98<1649.7-V[i].z<118
          and i not in marks.values()],.34,2)
    # Round the temple and blend the tragus into the cheek before mirroring.
    for j,k,d in [(3,-3,-1),(4,-2,3.8),(5,-1,1.8)]:
        v=V[rows[j][k]]
        v.y+=d
        V[ids[rows[j][k]]]=Vector((-v.x,v.y,v.z))
    skin={i for name,f in zip(parts,F) if name in ('Face','Ear','Neck') for i in f}
    fair([i for i in skin if 66<abs(V[i].x)<79 and -39<V[i].y<-7 and 1464<V[i].z<1508
          and i not in marks.values()],.36,3)
    # Spread the sharp return below the jaw without moving the chin.
    for j in range(19,26):
        for i,k in enumerate(rows[j][10:15],10):
            v=V[k]
            if j>=22:
                w=min(1,(j-21)*.43)
                v.x+=w*([38.1,40.35,42.45,48.8,51.25][i-10]-v.x)
                v.y+=w*([-45,-38,-29,-16,-3][i-10]-v.y)
            V[ids[k]]=Vector((-v.x,v.y,v.z))
    fair([i for i in skin if 34<abs(V[i].x)<50 and -55<V[i].y<-11 and
          1430<V[i].z<1457 and i not in marks.values()],.28,3)
    # Carry the back of the jaw into the nape over the hollow below the lobe.
    for i in skin:
        v=V[i]
        if -13<v.y<12 and 1440<v.z<1443 and abs(v.x)>42:
            v.x=np.sign(v.x)*np.interp(v.y,[-13,-9,0,12],[51.3,51,50,46.6])
    # Soften the tip and alar roll while holding the profile landmarks.
    fair([i for i in skin if abs(V[i].x)<17 and V[i].y<-98 and 1477<V[i].z<1498
          and i not in marks.values()],.26,2)
