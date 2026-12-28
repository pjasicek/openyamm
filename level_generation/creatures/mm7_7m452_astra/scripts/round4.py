"""Short side views and free right hand, read directly from the GLBs."""
from film import *
from scipy.ndimage import binary_fill_holes,distance_transform_edt

for c in ['Attack','Hit','Death']:
    t,w=g.world(c)
    end=len(t)-1
    rows=[]
    for start,stop in [(0,end//3),(end-end//3,end)]:
        keys=np.rint(np.linspace(start,stop,8)).astype(int)
        # One camera per third. Keep the floor and both foot plants visible.
        points=np.vstack([scene(w,i)[0] for i in keys])
        at=(points.min(0)+points.max(0))/2
        size=np.ptp(points,axis=0)[1:].max()*1.06
        rows.append([tag(drawing(w,i,-90,0,at,size,360),i) for i in keys])
    fast.save(rows,O/(c+'Side.png'))

rows=[]
palm=F[tags=='PalmR']
sel=np.unique(palm)
with (O/'checks/fist.txt').open('w') as log:
    for c,keys in [('Walking',[0,9,12,14,15,17,19,21]),('Jog',[0,6,8,9,10,11,12,13])]:
        t,w=g.world(c)
        row=[]
        gaps=[]
        holes=[]
        windows=[]
        for i in range(len(t)):
            v=vertices(w,i)
            at=v[sel].mean(0)
            im=fast.draw(v,palm,body.C[tags=='PalmR'],0,0,at,.23,320,1,bg=np.zeros(3))
            occupied=im.max(2)>.1
            holes.append(int((binary_fill_holes(occupied)^occupied).sum()))
            if holes[-1]:
                bg=fast.draw(*scene(w,i),0,0,at,.23,320,1,bg=np.zeros(3))
                light=(binary_fill_holes(occupied)^occupied)&(bg.max(2)<.1)
                if light.any():windows.append((i,int(light.sum()),round(float(distance_transform_edt(light).max()),2)))
            thumb=ids('B_R_Finger03')
            gap=[]
            for l in [1,2]:
                digit=ids(f'B_R_Finger{l}')
                gap.append(1000*min(abs(fast.nearest(v[a],v,F[b[F].all(1)],.1)[0]).min()
                                    for a,b in [(thumb,digit),(digit,thumb)]))
            pad=ids('B_R_FingerBase')|ids('B_R_Finger01')
            digit=ids('B_R_Finger13')
            gap.append(1000*min(abs(fast.nearest(v[a],v,palm[b[palm].all(1)],.1)[0]).min()
                                    for a,b in [(pad,digit),(digit,pad)]))
            gaps.append(gap)
            if i in keys:
                row.append(tag(drawing(w,i,0,0,at,.26,320)[:,28:292],c+' '+str(i)))
        rows.append(row)
        focus=range(12,22) if c=="Walking" else range(8,14)
        assert max(holes[i] for i in focus)==0 and np.max(gaps)<1.1
        print(c,np.max(gaps,0),holes,windows)
        print(c,len(t),'keys. Thumb to index and middle, index to palm incl thumb pad mm, min and max',
              np.min(gaps,0),np.max(gaps,0),'isolated interior pixels per frame',holes,'daylight in scene (key, area px, max distance to edge px)',windows,file=log)

        assert not windows,windows
fast.save(rows,O/'right.png')
