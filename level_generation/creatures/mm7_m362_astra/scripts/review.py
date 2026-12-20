"""Calibrated comparisons of the triangulated Blender surface and study poses."""
from clay import *
import sys,json
v=surface['v']
normals=surface['normals']
tags=surface['tags']
# Portraits in the artwork coordinate system. Pixels per mm, axis, crown.
bust={6:(-2.2,3.50,620,42,-.22,-.25),7:(-31.071,3.31341,585.433,45.705,-.403,.408),
      8:(86.4,3.496,801.7,36,1.37,-1.44),9:(181.45,3.801,620.7,53.57,-4.53,.20),10:(-86.4,3.496,451.3,36,1.37,1.44)}
body=[(-25.15,2.66,512.62,.8597,39.85,-.34),(2.82,2.26,512.2,.8553,40,-.165),(174.4625,1.106,513.674,.85616,17.724,-.122),
      (89.51,7.08,518.13,.8582,25.14,-.28),(-87.51,10.079,496.049,.85288,29.794,-.5)]
def shot(i,flat=False):
    master=Image.open(next((P/'references_hd').glob('%02d_*'%i))).convert('RGBA')
    mask=np.array(master)[:,:,3]>127
    w,h=master.size
    if i<5:
        angle,pitch,cx,s,top,roll=body[i]
        p=np.deg2rad(pitch)
        y,x=np.nonzero(mask)
        z=v[:,2]*np.cos(p)+np.sin(p)*(v[:,1]*np.cos(np.radians(angle))-v[:,0]*np.sin(np.radians(angle)))
        center_z=(z.max()+(top-h/2)/s)/np.cos(p)
    else:
        angle,s,cx,top,pitch,roll=bust[i]
        center_z=1700-(h/2-top)/(s*np.cos(np.radians(pitch)))
    a=np.deg2rad(angle)
    offset=(w/2-cx)/s
    center=[offset*np.cos(a),offset*np.sin(a),center_z]
    lens={1:9890,2:12440}.get(i,0)
    depth=[] if i in points else None
    pic,project,alpha=photo(v,angle,w,h,center,h/s,pitch,lens,normals=normals,roll=roll,depth=depth,flat=flat)
    if flat:
        return master,pic
    original=Image.new('RGB',(w,h),(47,53,60))
    original.paste(master,(0,0),master.getchannel('A'))
    def iou(end):
        return round(float((mask&alpha)[:end].sum()/(mask|alpha)[:end].sum()),6)
    stop=[0,0,0,0,0,0,806,774,805,916,805][i] or h
    score=dict(iou=iou(stop),full=iou(h),cut=stop)
    if i in (1,2,3,4):
        top=np.nonzero(mask)[0].min()
        score['shoulder_pct']=round(float(max(distance(a,b,top,np.ptp(y)+1)
                                             for a,b in [(alpha,mask),(mask,alpha)])),4)
    if i in (8,10):
        from likeness import hair_mask
        bounds=hair_mask()
        art=mask & (bounds[:,::-1] if i==8 else bounds)
        hair_depth=[]
        photo(v,angle,w,h,center,h/s,pitch,lens,normals=normals,roll=roll,depth=hair_depth,mask=tags=='Hair')
        seen=(hair_depth[0]<=depth[0]+.001)&(depth[0]<19000)
        hair=seen.reshape(h,2,w,2).sum((1,3))>=2
        score['hair_iou']=float((art&hair)[:stop].sum()/(art|hair)[:stop].sum())
        side=1 if i==8 else -1
        diff=alpha[:,::side].argmax(1)-mask[:,::side].argmax(1)
        score['profile_px']=int(np.abs(diff[265:780]).max())
        score['chin_return_px']=int(np.abs(diff[780:798]).max())
    label='%02d'%i
    pic.save(folder/f'clay_{label}.png')
    Image.blend(original,pic,.5).save(folder/f'overlay_{label}.png')
    if i in points:
        marks=landmarks(i,project,stats)
        stats['portraits'][i]=marks
        features(pic,original,marks,project(v),depth[0]).save(folder/f'features_{label}.png')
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
    z=(1-(contour[:,0]-top)/h)*1700
    return cKDTree(outline(b)).query(contour[(z>=1270)&(z<=1450)])[0].max()*100/h

def features(clay,master,marks,xy,depth):
    # Gradient maxima trace the master's feature lines. Coral crosses are the reference,
    # green circles are the projections, both at the same camera as the clay.
    canvas=clay.copy()
    g=np.array(master.convert('L').filter(ImageFilter.GaussianBlur(2)),float)
    mag=np.hypot(*np.gradient(g))
    mask=Image.fromarray(np.uint8(np.clip((mag-3)*20,0,180)))
    canvas.paste((248,176,81),(0,0,*canvas.size),mask)
    draw=ImageDraw.Draw(canvas)
    # Visible edges of the actual brow, lid, mouth, ear and hair patches.
    patches={'Brow','Eye','Lip','Hair','Ear'}
    edges={}
    for t,tag in zip(tri,tags):
        if tag not in patches:continue
        for a,b in zip(t,[t[1],t[2],t[0]]):
            pair=tuple(sorted((a,b)))
            if edges.get(pair)==tag:del edges[pair]
            else:edges[pair]=tag
    for a,b in edges:
        p,q=xy[a],xy[b]
        n=max(2,int(np.linalg.norm((q-p)[:2])))
        for x,y,z in np.linspace(p,q,n):
            if 0<=x<canvas.width and 0<=y<canvas.height and z-depth[int(2*y),int(2*x)]<1.6:
                draw.ellipse((x-1,y-1,x+1,y+1),fill='#00bced')
    for m in marks.values():
        u,v=m['reference']
        x,y=m['projection']
        draw.line((x,y,u,v),fill='#c0d0e0')
        draw.ellipse((x-5,y-5,x+5,y+5),outline='#32e6bc',width=2)
        draw.line((u-5,v,u+5,v),fill='#ff5669',width=2)
        draw.line((u,v-5,u,v+5),fill='#ff5669',width=2)
    return canvas


def portrait_comparison():
    # Keep both photographs in the registered camera frame, including the back of the hair.
    comparison=Image.new('L',(2*794,3*550),49)
    for row,i in enumerate((6,7,10)):
        art,pic=shot(i,flat=True)
        master=Image.new('L',art.size,49)
        master.paste(art.convert('L'),mask=art.getchannel('A'))
        for col,photo in enumerate((master,pic.convert('L'))):
            tile=photo.crop((0,0,1254,868)).resize((794,550),Image.Resampling.LANCZOS)
            comparison.paste(tile,(col*794,row*550))
    comparison.save(folder/'head_master_side.png')


if __name__=='__main__':
    for i in (list(map(int,sys.argv[1:])) or list(range(5))+list(range(6,11))):shot(i)
    if len(sys.argv)==1:
        from sheets import sheets
        from measure import gate
        portrait_comparison()
        sheets()
        gate(stats)
