"""Proportional edits in the retained body frame, millimetres. Y up, Z forward."""
import numpy as np

def smooth(a,b,t):
    f=np.clip((t-a)/(b-a),0,1)
    return f*f*(3-2*f)

def g(t,w):
    return np.exp(-(t/w)**2)

def tuck_mouth(d):
    # At LOD3 the reduced inner mouth extends through the underside of the neck.
    ids=[329,167]
    v=d['v']
    assert np.allclose(v[ids],[[-43,1280,281],[29,1271,287]],atol=1)
    v[ids,1:]=[[1296,350],[1290,352]]

def refit(d,rig,detail=False):
    v=d['v']
    x,y,z=v.T.copy()
    u,s=abs(x),np.sign(x)
    part=d['parts']
    arm=np.char.startswith(part,'Arm')
    leg=np.char.startswith(part,'Leg')
    trunk=np.isin(part,['Nape','Barrel'])
    face=part=='Face'
    # Keep the new helmet seat in the rising ridge of the trapezius.
    head=rig['B_Head'][1]-[0,1400,381]
    brow=face*smooth(397,467,z)
    v[:,0]-=x*.205*smooth(1413,1320,y)*smooth(290,412,z)*face
    v[:,1]+=face*10*smooth(1349,1270,y)*smooth(397,450,z)
    v[:,1]+=brow*(-9*g(y-1421,13)*g(u-52,47)+.095*x*g(y-1309,13)
                   -15*smooth(18,55,u)*g(y-1305,21)+5*g(y-1312,7)*g(x+15,14))
    v[:,2]+=brow*(16*g(y-1417-.13*u,15)*g(u-48,50)-11*g(u-64,11)*g(y-1305,21)
                    +6*g(y-1311,7)*g(x+18,31)-8*g(y-1291,6)*g(u-33,24))
    # Compress the throat, then carry the jaw, ears and forehead as one.
    a=(face|trunk)*smooth(1170,1330,y)*smooth(38,326,z)
    a=np.maximum(a,face*smooth(130,320,z))
    v[:,2]+=a*head[2]
    v[:,1]+=a*head[1]
    hump=(face|trunk)*g(y-1400,106)*smooth(320,135,z)*smooth(257,83,u)
    v[:,1]+=hump*(62+13*g(u-69,37))
    v[:,0]+=s*hump*16
    v[:,2]-=hump*(38*g(y-1380,121)*smooth(140,-14,z))
    # Ribs and obliques. The lower pec projects and folds under the axilla.
    front=trunk*smooth(59,177,z)
    rear=trunk*smooth(60,-55,z)
    side=trunk*smooth(112,229,u)
    b=y-1114-.0017*(u-103)**2
    v[:,0]+=s*side*(26*g(y-1162,108)-21*g(y-973,64)
        +8*g(y-1045-.28*z,25)-7*g(y-1068-.28*z,11))
    v[:,2]+=front*(36*g(u-105,77)*g(b-28,42)-29*g(b+7,15)*g(u-101,93)
        -13*g(x,17)*g(y-1183,68)-12*g(u-165-.48*(y-1170),13)*g(y-1205,77)
        +29*g(y-960+.0007*x*x,39)*g(x,165)-12*g(y-935+.0007*x*x,12)
        -7*g(x,11)*g(y-1006,13)+7*g(u-61,40)*g(y-1046,27))
    v[:,1]-=front*(26*g(b-33,57)*g(u-113,82)+11*g(y-965,24))
    for k in range(3):
        q=y-1030-37*k-.64*(u-169)
        t=(10*g(q,16)-6*g(q+16,10))*g(u-192,45)
        v[:,2]+=front*t
        v[:,0]+=side*s*t
    # Lower latissimus, scapulae, spinal channel and iliac crest.
    v[:,2]-=rear*(21.1*g(y-1338,75)*g(u-91,74)+20*g(u-154,59)*g(y-1155,116)+18*g(u-97,50)*g(y-1260,62)
        -15*g(y-1132-.32*u,20)*g(u-123,76)-14*g(x,17)*g(y-1200,176)
        +15*g(u-37,20)*g(y-1100,110)+14*g(y-943-.27*u,31))
    # The front of the shoulder slopes down behind the jaw.
    slope=(trunk|arm)*g(u-206,79)*g(z-249,91)*g(y-1245,103)
    v[:,1]-=31*slope
    v[:,2]-=17*slope
    # Three deltoid heads. The two outer heads converge on the upper arm.
    h=u-262
    w=z-112
    angle=np.arctan2(w,h)
    def lobe(a,width):
        return np.exp(-2*(1-np.cos(angle-a))/width**2)
    lift=(y-1170)/157
    r=g(y-1280,82)*(22*lobe(.06,.68)+14*lobe(1.48,.67)+17*lobe(-1.25,.48))
    for t in (1,-1):
        r-=12*g(y-1270,78)*lobe(t*(.29+.55*lift),.138)
    r-=9*g(y-1193-.22*abs(w),13)*lobe(0,1.35)
    r+=g(y-1118,79)*(16*lobe(1.18,.44)+10*lobe(.19,.42)+22*lobe(-1.11,.54))
    r-=8*g(y-1100,90)*(lobe(.59,.16)+lobe(-.43,.17))
    r+=g(y-905,76)*(16*lobe(.52+.003*(y-892),.48)+10*lobe(-.95,.49))
    r-=7*g(y-878,90)*lobe(-.36+.003*(y-870),.14)
    r+=g(y-801,66)*sum(5*lobe(t+.004*(y-800),.14) for t in (-1.6,-.9,.45,1.24))
    r*=arm*smooth(722,776,y)*smooth(156,248,u)
    v[:,0]+=s*r*np.cos(angle)
    v[:,2]+=r*np.sin(angle)
    v[:,1]+=arm*g(y-1317,61)*smooth(200,265,u)*15
    # Rectus, the inner teardrop and the outer sweep of the quadriceps.
    q=u-135
    frontleg=smooth(-15,72,z)*leg
    backleg=smooth(25,-81,z)*leg
    thigh=frontleg*g(y-621,115)
    v[:,2]+=thigh*(22*g(q-.17*(y-616),33)+16*g(q-66,28)
        -12*g(q-35-.13*(y-616),10)-13*g(q+36-.25*(y-580),10))
    v[:,2]+=frontleg*(25*g(q+39,29)*g(y-542,46)+18*g(q,42)*g(y-461,36)
        -9*g(y-497+.35*q,12)*g(q,45)-10*g(y-430,11)*g(q,43)+13*g(q,19)*g(y-393,50))
    v[:,0]+=s*leg*(19*g(q-79,39)*g(y-646,120)-15*g(q+73,29)*g(y-552,46)
                   +9*g(q-62,21)*g(y-464,28)-8*g(q+69,29)*g(y-470,26))
    v[:,2]-=backleg*(18*g(y-606,97)*g(abs(q)-40,27)+21*g(y-335,64)*g(abs(q)-33,23)
        -10*g(y-450,22)+25*g(y-758,65)*g(q+14,78)-12*g(y-681-.25*q,16))
    v[:,2]-=rear*13*g(u-96,60)*g(y-799,60)
    # The cords pinch the muscle at the top and the bottom of the pelt.
    v[:,2]+=leg*smooth(-45,-90,z)*g(y-340,72)*18
    v[:,2]-=arm*smooth(180,230,z)*g(y-1094,68)*19
    v[:,0]+=arm*s*smooth(195,153,u)*g(y-1170,67)*5
    # The upper trapezius stays on the thorax when the head rolls or the arm lifts.
    amount=(trunk|arm)*smooth(1089,1194,y)*smooth(90,168,u)*smooth(334,256,u)*smooth(-53,65,z)
    amount*=smooth(336,241,z)
    j,w=d['j'],d['w']
    spine=list(rig).index('B_Spine2')
    fraction=np.where((j==spine).any(axis=1),amount*.76,0)[:,None]
    w[:]=w*(1-fraction)+(j==spine)*fraction
    assert np.allclose(w.sum(1),1)
    if detail:
        # Raised veins split at the elbow and above the knee. Scars have pinched margins.
        for center,height,bend,mask in [(280,1110,.15,arm),(298,879,-.22,arm),(129,617,.19,leg)]:
            line=u-center-bend*(y-height)-6*np.sin((y-height)/19)
            relief=g(line,4.7)+.7*g(line-.8*(y-height+5),4)*smooth(-6,6,y-height)
            v[:,2]+=mask*smooth(50,130,z)*g(y-height,91)*relief*7
        for sign in (-1,1):
            t=y-1202-.73*(x-sign*121)
            v[:,2]+=front*g(x-sign*121,49)*(4*g(t-6,5)-5*g(t,4))
        v[:,2]+=frontleg*g(x+139,44)*(5*g(y-576-.78*q,6)-7*g(y-583-.78*q,4))
        v[:,2]-=rear*5*g(u-106,89)*g(y-1210+.6*x,5)
    assert np.isfinite(v).all()
