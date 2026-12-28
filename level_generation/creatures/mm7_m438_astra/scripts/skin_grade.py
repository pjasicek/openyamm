"""Grade existing dry skin only. Read the masks and texture components saved by paint.py --skin-samples."""
from bake import W,P,Image,lookup,gutter,gaussian_filter
from bvh import ss
from scipy.ndimage import map_coordinates
import numpy as np

work=W/'tmp/grade5'
grey=np.array([.27,.63,.1])

def average(pos,values):
    # Filter in millimetres, across UV splits. Stretch the kernel along the deltoid and upper arm.
    x,y,z=pos.T
    along=ss(125,215,abs(x))
    q=np.array([x+np.sign(x)*(z-1380)*.53*along,y,(z-1380)*(1-.36*along)])/4
    q-=q.min(1,keepdims=True)
    index=tuple(np.rint(q).astype(int))
    def field(weight):
        grid=np.zeros(np.ceil(q.max(1)).astype(int)+1)
        np.add.at(grid,index,weight)
        return map_coordinates(gaussian_filter(grid,4.4),q,order=1,mode='nearest')
    return field(values)/field(1.)

def grade(name):
    data=np.load(work/(name+'.npz'))
    old=data['rgb']
    y,x=data['y'],data['x']
    rgb=old[y,x].astype(float)
    v=rgb@grey
    pos=data['pos']
    X,Y,Z=pos.T
    U=abs(X)
    clay=data['clay'][:,1]
    # Restrain the blue cast everywhere except pooled blood. Keep half its chroma there.
    warm=np.array([4.3,.8,-7.7])
    h=rgb-v[:,None]
    if name=='Head':
        orbit=np.hypot((U-32)/19,(Z-1631)/11)
        nose=np.hypot(X/(13-.24*np.clip(Z-1597,-16,16)),(Z-1596)/19)
        mouth=np.maximum(U/25,abs(Z-1555)/12)
        recess=np.minimum.reduce([orbit,nose,mouth])
        scale=ss(74,126,clay)*ss(21,46,v)*(1-ss(-34,-63,Y)*ss(1.38,.99,recess))
        face=ss(-20,-75,Y)*ss(1488,1531,Z)*ss(1705,1655,Z)
        lift=5+29.5*face
        result=v[:,None]+lift[:,None]+.48*h+1.22*warm
        locked=(recess<.99)&(Y<-63) | (clay<74)
        assert not scale[locked].any()
        print('Recesses and deep shadow protected',locked.sum())
    else:
        if name=='Arm':
            pool=ss(144,92,Y)
            scale=ss(66,109,clay)
            blend=np.zeros_like(v)
        else:
            arm=ss(154,212,U)
            pool=np.maximum.reduce([ss(1250,1090,Z)*ss(-5,61,Y)*(1-arm),
                                    arm*ss(1240,1140,Z),ss(175,106,Z)])
            # Leave the accepted armpit intact and taper into the shoulder grade on both sides.
            pit=np.maximum.reduce([abs(U-175)/40,abs(Z-1338)/33,abs(Y)/68])
            scale=ss(1,1.42,pit)*ss(88,142,clay)
            blend=np.maximum(ss(-56,10,Y),np.maximum(arm,ss(1330,1406,Z)))*ss(1080,1160,Z)
        chroma=.5*h+warm*(1-pool[:,None])*.93
        result=v[:,None]+chroma+((1-pool)*4.5)[:,None]
        if name=='Body':
            upper=Z>1040
            low=v.copy()
            low[upper]=average(pos[upper],v[upper])
            # Suppress the even medium-size spots. Keep pore relief from the accepted pigment
            # and recover a small amount of the fine wrinkles from the original projection.
            detail=v-gaussian_filter(old@grey,2)[y,x]
            tonal=(.655+.046*ss(1270,1410,Z))*blend*(low-v+np.clip(detail,-9,9))*(1-data['vein'])
            grain=2.79*data['pore']+.135*data['crease']
            result+=(tonal+grain*ss(980,1110,Z))[:,None]
    out=old.copy()
    out[y,x]=np.rint(rgb+scale[:,None]*(result-rgb)).clip(0,255).astype('u1')
    valid=np.zeros(old.shape[:2],bool)
    valid[y,x]=scale>0
    assert np.array_equal(old[~valid],out[~valid])
    size=len(old)
    uv=np.load(W/'frozen'/(name+'.npz'))['uv']
    row,col,_,_=lookup(uv,size)
    pad=gutter(size,row,col)
    assert np.array_equal(old[pad],old)
    assert np.array_equal(out[pad][row,col],out[row,col])
    changed=np.any(out!=old,axis=2)
    assert changed.any() and not (changed&~valid).any()
    print(name,len(row),'covered texels,',changed.sum(),'changed,',(~valid[row,col]).sum(),'protected, 0 protected changes')
    Image.fromarray(out[pad]).save(P/'textures'/(name+'_Base.png'),compress_level=3)

if __name__=='__main__':
    for name in ['Head','Body','Arm']:grade(name)
