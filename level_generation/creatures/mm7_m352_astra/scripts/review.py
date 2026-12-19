"""Calibrated comparisons of the triangulated Blender surface and study poses."""
from clay import *
import sys,json
v=surface['v']
normals=surface['normals']
tags=surface['tags']
# Orthographic portraits in the artwork coordinate system. Pixels per mm, axis, crown.
bust={6:(0,3.43,640,55),7:(-33.2,3.476,669.9,58.8),8:(90,3.57,611,50),
      9:(180,3.05,626,39),10:(-90,3.57,642,50)}
body=[(-38,6.5,520),(0,-5,505),(181,6,514),(88.5,8,514),(-89.83,4.41,518.2)]
def shot(i):
    master=Image.open(next((P/'references_hd').glob('%02d_*'%i))).convert('RGBA')
    mask=np.array(master)[:,:,3]>127
    w,h=master.size
    if i<5:
        angle,pitch,cx=body[i]
        p=np.deg2rad(pitch)
        y,x=np.nonzero(mask)
        z=v[:,2]*np.cos(p)+np.sin(p)*(v[:,1]*np.cos(np.radians(angle))-v[:,0]*np.sin(np.radians(angle)))
        s=(np.ptp(y)+1)/np.ptp(z)
        center_z=(z.max()+(y.min()-h/2)/s)/np.cos(p)
    else:
        angle,s,cx,top=bust[i]
        center_z=1650-(h/2-top)/s
        pitch=0
    a=np.deg2rad(angle)
    offset=(w/2-cx)/s
    center=[offset*np.cos(a),offset*np.sin(a),center_z]
    pic,project,alpha=photo(v,angle,w,h,center,h/s,pitch,normals=normals,roll=-1.54 if i==4 else 0)
    original=Image.new('RGB',(w,h),(47,53,60))
    original.paste(master,(0,0),master.getchannel('A'))
    def iou(end):
        return round(float((mask&alpha)[:end].sum()/(mask|alpha)[:end].sum()),6)
    stop=[0,0,0,0,0,0,921,921,935,875,935][i] or h
    score=dict(iou=iou(stop),full=iou(h),cut=stop)
    if i in (1,2,3,4):
        top=np.nonzero(mask)[0].min()
        score['shoulder_pct']=round(float(max(distance(a,b,top,np.ptp(y)+1)
                                             for a,b in [(alpha,mask),(mask,alpha)])),4)
    if i in (8,10):
        side=1 if i==8 else -1
        diff=alpha[:,::side].argmax(1)-mask[:,::side].argmax(1)
        score['profile_px']=int(np.abs(diff[265:846]).max())
    label='%02d'%i
    pic.save(folder/f'clay_{label}.png')
    Image.blend(original,pic,.5).save(folder/f'overlay_{label}.png')
    if i in points:
        marks=landmarks(i,project,stats)
        stats['portraits'][i]=marks
        features(pic,original,marks).save(folder/f'features_{label}.png')
        score['worst_pct']=max(p['error_pct'] for p in marks.values())
        score['landmarks']=len(marks)
    print(label,score,flush=True)
    stats['views'][i]=score
    return pic,original,alpha,mask,project,score

from PIL import ImageFilter
from cameras import landmarks,points
stats=json.loads((work/'mesh.json').read_text())
stats['views']={}
stats['portraits']={}
from scipy.spatial import cKDTree
def outline(mask):
    # Both external contours. A one-row horizontal residual is unstable on sloping shoulders.
    y=np.where(mask.any(1))[0]
    return np.vstack([np.column_stack([y,col]) for col in
                      [mask[y].argmax(1),mask.shape[1]-1-mask[y,::-1].argmax(1)]])
def distance(a,b,top,h):
    contour=outline(a)
    z=(1-(contour[:,0]-top)/h)*1650
    return cKDTree(outline(b)).query(contour[(z>=1230)&(z<=1410)])[0].max()*100/h

def features(clay,master,marks):
    # Gradient maxima trace the master's feature lines. Coral crosses are the reference,
    # green circles are the projections, both at the same camera as the clay.
    canvas=clay.copy()
    g=np.array(master.convert('L').filter(ImageFilter.GaussianBlur(2)),float)
    mag=np.hypot(*np.gradient(g))
    mask=Image.fromarray(np.uint8(np.clip((mag-3)*20,0,180)))
    canvas.paste((248,176,81),(0,0,*canvas.size),mask)
    draw=ImageDraw.Draw(canvas)
    for m in marks.values():
        u,v=m['reference']
        x,y=m['projection']
        draw.line((x,y,u,v),fill='#c0d0e0')
        draw.ellipse((x-5,y-5,x+5,y+5),outline='#32e6bc',width=2)
        draw.line((u-5,v,u+5,v),fill='#ff5669',width=2)
        draw.line((u,v-5,u,v+5),fill='#ff5669',width=2)
    return canvas


if __name__=='__main__':
    for i in (list(map(int,sys.argv[1:])) or list(range(5))+list(range(6,11))):shot(i)
    if len(sys.argv)==1:
        from sheets import sheets
        from measure import gate
        sheets()
        gate(stats)
