"""Symmetric, low-dimensional shape fit to the five silhouettes. No per-view geometry."""
import numpy as np

def controls(v):
    x,y,z=v.T
    s=np.sign(x)
    X=abs(x)
    R=[]
    def ramp(x,a,b):
        u=np.clip((x-a)/(b-a),0,1)
        return u*u*(3-2*u)
    def add(axis,u):
        d=np.zeros_like(v)
        d[:,axis]=s*u if axis==0 else u
        R.append(d)
    def gauss(u):
        return np.exp(-u*u)
    legs=ramp(z,1000,820)*ramp(X,294,240)
    arm=ramp(X,125,191)*ramp(z,1000,1230)+ramp(X,244,298)*ramp(z,1230,1000)*ramp(z,720,760)
    trunk=(1-arm)*ramp(z,1520,1460)*(1-legs)*ramp(z,800,860)
    # Bind adjustments to anatomical levels and give the foot its own yaw and length.
    for h,c,w in [(64,198,150),(210,187,115),(380,164,145),(560,126,126),(713,100,146),(851,86,125)]:
        f=legs*gauss((z-h)/w)
        add(0,f*8*ramp(X,0,45))
        add(1,f*16)
        add(0,f*.11*(X-c)*ramp(X,0,40))
        add(1,f*.17*y)
        if h>160: add(2,f*12*ramp(z,140,220))
    add(0,-y*.12*ramp(z,128,64))
    add(2,ramp(z,116,48)*ramp(z,0,37)*8)
    for h in (972,1090,1180,1270,1410):
        f=trunk*gauss((z-h)/100)
        add(0,f*X*.074)
        add(1,f*14)
        add(1,f*y*.1)
        add(2,f*11)
    for h,c,w in ((1400,150,92),(1280,206,100),(1160,258,104),(1040,317,92)):
        f=arm*gauss((np.maximum(z,990)-h)/w)*ramp(z,934,997)
        add(0,f*9)
        add(1,f*16)
        add(2,f*12)
        add(0,f*(X-c+.45*(z-h))*.11)
        add(1,f*y*.1)
    f=arm*ramp(z,1090,943)
    for k in range(3): add(k,f*[12,18,16][k])
    add(1,16*ramp(z,1330,1530))
    for h in (125,45):
        f=legs*gauss((z-h)/66)
        add(0,f*6)
        add(1,f*9)
        add(0,f*(X-197)*.10)
    add(0,arm*gauss((z-1104)/54)*8)
    add(1,arm*gauss((z-1104)/54)*8)
    add(2,arm*gauss((z-1104)/67)*8)
    return np.array(R)
