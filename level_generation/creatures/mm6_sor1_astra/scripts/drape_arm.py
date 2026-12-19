from rig import *
def sleeve(g,i,a,e,w,body,r1):
    rows=sleeves[i]
    sign=signs[i][0]
    v=unit(w-e)
    cuff=w-109*v
    # Round off the intersection of the upper arm and forearm. Keep the yoke seated.
    guide=np.array([mix(a,e,u) for u in (.09,.21,.36,.57,.79)]+
                   [mix(e,cuff,u) for u in (.04,.37,.69,.88,1.)])
    local=(e-a)@body
    raised=np.clip((local[2]+202)/162,0,1)
    outward=body@(sign*X)
    # Two quadratic sections keep the armpit and the inside elbow round.
    guide[0]=a+body@[sign*(25+15*raised),0,-14+14*raised]
    forward=np.clip((-local[1]-65)/125,0,1)
    guide[0]-=body@Y*forward*32
    tip=mix(e,cuff,.52)
    c=a+body@[sign*(82+54*raised),-9,-72+71*raised]
    c-=body@Y*forward*82
    end=mix(e,cuff,.026)+outward*raised*23+outward*forward*28
    for j in range(1,6):
        u=[0,.18,.38,.60,.82,1][j]
        guide[j]=mix(mix(guide[0],c,u),mix(c,end,u),u)
    for j in range(6,10):
        u=[.34,.66,.85,1][j-6]
        guide[j]=mix(mix(end,tip,u),mix(tip,cuff,u),u)
    guide[2:8]=.26*guide[1:7]+.48*guide[2:8]+.26*guide[3:9]
    guide[2:8]=.25*guide[1:7]+.5*guide[2:8]+.25*guide[3:9]
    bend=1-unit(e-a)@v
    # Spread the turn around a flexed elbow instead of letting the inner bag fold onto itself.
    tight=np.clip((bend-.39)*1.24,0,1)
    guide[1:9]+=outward*(np.array([3,5,8,11,14,12,8,4])[:,None])
    guide[0]+=outward*7
    for j in range(2,9):
        u=(j-1)/8
        m=mix(mix(guide[1],end,u),mix(end,cuff,u),u)
        guide[j]=mix(guide[j],m,tight*.78)
    # A bent bag needs room for the cuff before its narrower rings start.
    for _ in range(4):
        guide[3:9]=.27*(guide[2:8]+guide[4:10])+.46*guide[3:9]
    guide[7]=mix(guide[7],cuff-46*v,.31)
    guide[8]=mix(guide[8],cuff-22*v,.61)
    # Parallel transport onto the wrist. Distribute twist through the long bag.
    frames=[]
    axis=body@unit(signs[i]*[1,0,-.8])
    across=body@(sign*A)
    for j in range(10):
        d=unit(guide[min(j+3,9)]-guide[max(j-3,0)])
        if j<3:d=unit(mix(body@unit(signs[i]*[1,-.55*forward,-.92+.84*raised]),d,j/3))
        if j>=5:d=unit(mix(d,v,((j-5)/4)**1.35))
        across=swing(axis,d)@across
        r=frame(d,across)
        frames.append(r)
        axis,across=d,r[:,0]
    end=r1@np.diag(signs[i])@basis@np.diag([sign,1,1])
    delta=frames[-1].T@end
    twist=np.degrees(np.arctan2(delta[1,0],delta[0,0]))
    for j,row in enumerate(rows[:9]):
        pts=V[row]
        x=unit(pts[0]-pts[8])
        y=unit(pts[4]-pts[12])*sign
        old=frame(np.cross(y,x),y)
        r=frames[j]@turn(Z,twist*(j/8))@old.T
        b=weights[row[0]].argmax()
        width=[.87,.82,.82,.86,.89,.84,.88,.89,.83][j]
        width-=np.clip(bend-.54,0,1.3)*[.01,.04,.05,.12,.17,.19,.15,.13,.06][j]
        width-=raised*[.13,.20,.21,.21,.19,.16,.13,.06,.02][j]
        width-=forward*[.06,.08,.08,.07,.07,.03,.01,0,0][j]
        width-=tight*[.04,.02,.02,.035,.065,.09,.11,.08,.05][j]
        if 3<=j<=8:
            curvature=np.linalg.norm(frames[j+1][:,2]-frames[j-1][:,2])/np.linalg.norm(guide[j+1]-guide[j-1])
            width=min(width,max(.42,.0103/max(curvature,.001)))
        g[b]=at(r*width,center(row),guide[j])

def tension(g):
    # Distribute extension over adjacent folds while both hands are above the head.
    faces=tri[np.isin(tags,['Sleeve','Cuff','Gather','Wrist'])]
    a,b=np.unique(np.sort(np.concatenate([faces[:,[0,1]],faces[:,[1,2]],faces[:,[2,0]]]),axis=1),axis=0).T
    bones=[weights[r[0]].argmax() for side in sleeves for r in side[:9]]
    change=weights[a][:,bones]-weights[b][:,bones]
    rest=np.linalg.norm(V[a]-V[b],axis=1)
    v=skinning(g)
    edge=v[a]-v[b]
    for _ in range(12):
        d=np.linalg.norm(edge,axis=1)
        select=d>rest*1.89
        if not select.any():break
        diff=change[select]
        grad=edge[select]*(1-rest[select]*1.89/d[select])[:,None]
        step=-.17*diff.T@grad
        g[bones,:3,3]+=step
        edge+=change@step
