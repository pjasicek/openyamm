"""The lead's times and yaw angles, plus a fixed-camera trace with the actual sword."""
from export5b import *
from reels import view,label,sheet,ImageDraw,Image
frames=[0,6,12,18,24,30,36,39,42,45,48,54,60,66,75,84]
a=np.load(D/'samples.npz')
tri=a['tri']
v=np.concatenate((a['v'],a['prop']),axis=1)
tip=v[:,len(V)+np.argmax(norm(weapon['v']))]
def grid(yaw):
    cells=[]
    for k in frames:
        c=view(v[k],tri,-np.rad2deg(yaw),380,380,(0,-460,1180),2900,elev=5.73,aa=2)
        label(c,f'Attack    {k/60:.2f} s',size=15)
        cells.append(c)
    sheet(cells,4).save(out/f'attack_yaw{yaw}_grid.png')
def trace():
    rows=[]
    for yaw in [0,-90]:
        cells=[]
        for k in [27,33,36,38,41,43,45,47,50,54,57,69]:
            angle=np.deg2rad(yaw)
            center=np.array([0,-490,1310])
            w,h,span=440,350,2890
            c=view(v[k],tri,yaw,w,h,center,span,aa=2)
            xy=(tip-center)@np.array([[np.cos(angle),np.sin(angle),0],[0,0,-1]]).T*h/span+[w/2,h/2]
            draw=ImageDraw.Draw(c)
            for i in range(27,k):
                draw.line([tuple(xy[i]),tuple(xy[i+1])],fill='#80d6e8' if i<45 else '#ffc176',width=2)
                if i%3==0:draw.circle(tuple(xy[i]),2,'white')
            draw.circle(tuple(xy[k]),4,'#ffe095')
            label(c,f'{"Front" if not yaw else "Side"}    {k/60:.3f} s',size=15)
            cells.append(c)
        rows.append(sheet(cells,4))
    sheet(rows,1).save(out/'blade_trace.png')
    # One uninterrupted real-time pass for the hand-off.
    images=[]
    for k,x in enumerate(v):
        c=sheet([view(x,tri,yaw,520,438,(0,-490,1270),2930) for yaw in [0,-90]],2)
        label(c,f'{k/60:.3f} s',size=16)
        images.append(c)
    images[0].save(out/'cut.webp',save_all=True,append_images=images[1:],duration=np.diff(np.rint(np.arange(90)*1000/60)).astype(int).tolist(),loop=0,quality=91)
if __name__=='__main__':
    grid(0)
    grid(1.571)
    trace()
