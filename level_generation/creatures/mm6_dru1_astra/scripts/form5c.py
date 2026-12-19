"""The cuirass and the front waves, in the same rig space as the 5a fit."""
from graft5c import *

arm_ids=part('Arm','Armlet','Bracer','Hand','Nail')
cloth=np.setdiff1d(part('Skin','Bodice','Leather edge'),arm_ids)
def cuirass(v):
    x,y,z=v[cloth].T
    r=abs(x)
    front=smooth((-y-25)/50)
    # Draw the sides in below the lower row. The armhole returns onto its old edge.
    gather=np.interp(z,[1133,1174,1218,1241,1277],[0,6,6,-1,0])
    v[cloth,0]-=np.sign(x)*gather*smooth((r-59)/47)
    centre=np.exp(-((r-60)/33)**2)
    drape=np.interp(z,[1142,1176,1208,1241,1277,1310,1340],[0,6,8,4,0,1,0])
    v[cloth,2]+=front*drape*(1.3*centre-.34)*smooth((r-11)/17)
    slope=np.interp(z,[1142,1175,1208,1241,1277,1310,1340],[0,.3,1,1,.6,0,0])
    v[cloth,0]+=np.sign(x)*slope*front*centre*5
    control=[1142,1160,1177,1208,1241,1278,1310,1336]
    samples=np.array([[0,0,0,0,0,0,0],[0,-1,-2,-2,-2,0,0],
                      [-5,-1,-3,-3,-5,-5,0],[-12,-7,2,6,7,1,0],
                      [0,5,6,3,5,3,0],[1,2,1,-1,2,0,0],[0,0,0,0,0,0,0],[0,0,0,0,0,0,0]])
    delta=PchipInterpolator(control,samples,axis=0)(np.clip(z,control[0],control[-1]))
    v[cloth,1]-=front*np.array([np.interp(u,[0,14,30,55,77,97,111],a) for u,a in zip(r,delta)])

def hair(l,v,wt):
    for side,sign in enumerate([-1,1]):
        wave=section['waves'][side]
        # Turn the three tips down separately. Leave the wave at the temple untouched.
        ring=np.array(wave[12:])
        ends=np.arange(6040+69*side,6040+69*(side+1))
        ids=np.r_[ring.ravel(),ends]
        orig=av[ids].copy()
        x,y,z=orig.T
        fade=smooth((1410-z)/100)
        v[ids,0]=x+fade*(sign*68-x)*.12
        v[ids,2]=np.interp(z,[1222,1274,1318,1354,1386,1410],[1290,1329,1349,1371,1391,1410])
        v[ids,2]+=smooth((1273-z)/38)*(3 if side==1 else 0)
        # A rounded wave over the clavicle. Front and back slopes follow the upper mail.
        depth=np.interp(z,[1222,1274,1301,1318,1354,1372,1386,1410],
                         [116,104,97,93,85,76,62,47])
        thick=np.interp(z,[1222,1274,1301,1318,1354,1372,1386,1410],
                         [4,20,24,32,45,56,66,64])
        s=[]
        for r in ring:
            yy=av[r,1]
            s.extend((yy.max()-yy)/np.ptp(yy))
        a=np.array(s+[0.]*len(ends))
        xx=abs(v[ids,0])
        pos=-depth-thick*a+smooth((xx-72)/45)*12
        oldtips=json.loads((w/'tips.json').read_text())
        for tuft in oldtips[side*3:side*3+3]:
            rows=tuft['rows']
            anchor=np.array([pos[np.where(ids==i)[0][0]] for i in rows[0]])
            for r,frac in zip(rows[1:]+[[tuft['tip']]],[.22,.51,.83,1.]):
                i=np.flatnonzero(np.isin(ids,r))
                pos[i]=(anchor if len(i)>1 else anchor.mean())*(1-frac)-frac*(depth[i]+6)-4*np.sin(np.pi*frac)
        v[ids,1]=y+(pos-y)*smooth((1407-z)/40)
        # Ease the rotation down the whole wave at the look limits.
        for j,r in enumerate(ring):
            neck=[.46,.60,.59,.51,.44,.38,.32,.28,.24][j]
            head=[.43,.25,.13,.06,.02,0,0,0,0][j]
            wt[r]=0
            wt[r,3:6]=[1-neck-head,neck,head]
        wt[ends]=0
        wt[ends,3:5]=[.84,.16]
        # Smooth the turn across the collar without flattening the end points.
        rr=np.array(wave[11:20])
        for _ in range(3):
            v[rr[1:-1],:2]+=.24*(v[rr[:-2],:2]+v[rr[2:],:2]-2*v[rr[1:-1],:2])
        if l==3 and side==0:
            v[[5067,6044],1]-=14
        # The lowest triangle must have purchase on each reduced breastplate.
        t=np.load(cache/f'tri{l}.npy')
        surf=t[np.isin(t,cloth).all(1)&(v[t,1].mean(1)<-45)]
        active=np.intersect1d(ids,t)
        active=active[(v[active,2]<1339)&(abs(v[active,0])<100)]
        # Choose the closest low point in XZ projection. Preserve clearance on the full tuft.
        hits=[]
        a,b,c=v[surf].transpose(1,0,2)
        mat=np.stack([b-a,c-a],2)[:,[0,2]]
        valid=abs(np.linalg.det(mat))>1.e-6
        inv=np.linalg.inv(mat[valid])
        surface=surf[valid]
        for k in active:
            uv=np.einsum('tij,tj->ti',inv,(v[k]-a[valid])[:,[0,2]])
            bary=np.c_[1-uv.sum(1),uv]
            for j in np.flatnonzero(bary.min(1)>-1.e-6):
                hits.append((bary[j]@v[surface[j],1]-v[k,1],int(k),surface[j],bary[j]))
        gap,k,_,_=min(hits,key=lambda hit:hit[0])
        v[ids,1]+=smooth((1370-v[ids,2])/30)*(gap-4.)
        for _,vertex,support,bary in hits:
            wt[vertex]=bary@wt[support]
        # At distance a single triangle spans the collar. Equalise the peak clearances
        # on its normal across all clips and look limits using the three spine joints.
        if l==2 and k==6055:wt[k,2:5]=[.096,.771,.133]
        if l==3 and k==5038:wt[k,2:5]=[.007,.668,.325]
