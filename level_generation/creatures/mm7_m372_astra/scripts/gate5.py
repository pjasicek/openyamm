"""Audit the re-imported sleeve against its own wrist, every 1/60 s and at clip endpoints."""
import gate2 as g
from bind import *
from review import visible_triangles,out
import json

def inspect(k):
    t,q,x,r=g.motion(k)
    rec={}
    gait=k in ('Standing','Walk2','Walking','Jog')
    for d,s in sides:
        def joint(n):return keys.index(d+' '+n)
        def pos(n):return x[:,joint(n)]
        wrist=pos('Hand')
        axis=unit(wrist-pos('Forearm'))
        hand=unit(pos('Middle2')-wrist)
        across=unit(pos('Index1')-pos('Pinky1'))
        palm=s*unit(np.cross(across,hand))
        bend=np.degrees(np.arccos(dot(axis,hand).clip(-1,1)))*np.sign(dot(hand-axis,palm))
        ring=q[:,side_ids(sec['bell'][3],s)]-wrist[:,None]
        flip=np.diag([s,1,1])
        frame=r[:,joint('Sleeve1')]@flip@cuff_basis@np.diag([-1,-1,1])@flip
        # The mouth extends around the short arc between the two roots of the trailing point.
        xy=(ring[:,np.r_[19,0:12]]@frame)[:,:,:2]
        center=(xy.max(1)+xy.min(1))/2
        radius=np.ptp(xy,axis=1)/2
        offset=np.linalg.norm(center/radius,axis=1)
        def limits(a):return np.array([a.min(0),a.max(0)]).round(4).tolist()
        values=dict(bend_deg=limits(bend),mouth_fraction=limits(offset),lip_mm=limits(ring[:,5,2]),
                    point_mm=limits(ring[:,15]),thumb_forward_mm=limits((pos('Pinky1')-pos('Thumb2'))[:,1]),
                    palm_axis=limits(palm[:,0]*s))
        if k in ('Standing','Walk2','Jog'):
            same=np.isin(T,side_ids(sec['arm'],s)).all(1)
            skin=same&np.isin(tags,['Arm','Hand','Nail'])
            cloth=same&np.isin(tags,['Sleeve','Lining'])
            tris=T[skin|cloth]
            lining=np.r_[False,tags[skin|cloth]=='Lining']
            pix=[]
            scale=2
            size=80*scale
            y,xp=np.mgrid[:size,:size]+.5-size/2
            disc=xp**2+y**2<=(40*scale)**2
            for f,v in enumerate(q):
                local=v-wrist[f]+[0,0,850]
                for angle in range(0,360,45):
                    def raster(a):return visible_triangles(local,angle,size,size,scale,a)
                    blocked=lining[raster(tris)]&disc
                    if not blocked.any():continue
                    count=int(np.sum(blocked&(raster(T[skin])>0)))
                    if count:pix.append([f,angle,count])
            values['wrist_pixels']=pix
        rec[d]=values
        print(k,d,'bend',values['bend_deg'],'offset',values['mouth_fraction'][1],
              'lip',values['lip_mm'],'overlap',values.get('wrist_pixels',[])[:6],flush=True)
    return rec

if __name__=='__main__':
    import sys
    stats={k:inspect(k) for k in sys.argv[1:] or roles}
    if not sys.argv[1:]:
        folder='s6' if stage6 else 's5'
        (out/folder/'wrists.json').write_text(json.dumps(stats,indent=2)+'\n')
    for k,row in stats.items():
        for d,a in row.items():
            if not stage6:assert a['mouth_fraction'][1]<=.30,(k,d,a)
            assert not a.get('wrist_pixels'),(k,d,a)
            if k in ('Standing','Walking','Walk2','Jog'):
                assert -10<=a['bend_deg'][0]<=a['bend_deg'][1]<=30
                if stage6:
                    lo,hi=a['point_mm']
                    assert hi[1]<=150 and hi[2]<0
                    if k=='Standing':assert 0<=lo[1]<=hi[1]<=80 and -450<=lo[2]<=hi[2]<=-350
                    continue
                assert 20<=a['lip_mm'][0]<=a['lip_mm'][1]<=60
                assert 60<=a['point_mm'][0][1]<=a['point_mm'][1][1]<=150
                assert -450<=a['point_mm'][0][2]<=a['point_mm'][1][2]<=-350
            if k=='Fidget':assert a['bend_deg'][1]<=45
