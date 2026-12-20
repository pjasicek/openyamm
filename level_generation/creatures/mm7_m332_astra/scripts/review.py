"""Calibrated shape review. The masks come from the original RGBA masters and the saved surface."""
import json,sys
from PIL import ImageFilter
from clay import *
from cameras import body,bust,points,height,orient,stance
from sheets import grid,details,lineup,motion
v=surface['v'].astype(float)
sections=json.loads((work/'sections.json').read_text())
stats=json.loads((work/'mesh.json').read_text())
stats['views']={}
stats['stance_deg']=stance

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



def observations(i,mask,alpha,project,p):
    y=np.flatnonzero(mask.any(1))
    unit=height.get(i,np.ptp(y)+1)
    marks={}
    def add(name,a,b):
        err=np.linalg.norm(np.array(a)-b)*100/unit
        marks[name]=dict(reference=np.round(a,2).tolist(),projection=np.round(b,2).tolist(),
                         error_pct=round(float(err),4))
    if i in points:
        for name,obs in points[i].items():
            k=stats['landmark_vertices'][name]
            pos=p[k]
            if i==9 and name.startswith('rim_upper'):
                # The rear marks are halfway down the long upper rim towards the scalp.
                pos=.48*pos+.52*p[k+1]
            add(name,obs,project(pos)[:2])
    if i==9:
        belt=np.vstack([p[row] for row in sections['tail'][1:3]])
        add('tie',(643,501),project(belt.mean(0))[:2])
        for x,s in [(610,-1),(676,1)]:
            pos=project(p[sections['tail'][2]])[:,:2]
            add('tie_edge_'+str(s),(x,502),pos[(s*pos[:,0]).argmax()])
    if i in (0,1):
        for name,pos,a,b in [
            ('clasp',(0,-142,1036.5),(597,619),(538,619)),
            ('pommel',(-148,-146,1149),(473,516),(419,520)),
            ('chape',(-231,3,815),(365,792),(341,779)),
            ('eye_R',stats['landmarks_mm']['eye_R'],(551,126),(498,140)),
            ('ear_top_R',stats['landmarks_mm']['ear_top_R'],(443,101),(431,117))]:
            k=np.argmin(np.linalg.norm(v-pos,axis=1))
            add(name,a if i==0 else b,project(p[k])[:2])
    # Surface outline at fixed anatomical stations. Measure along the contour normal on sloping edges.
    if i<5:
        levels=[.06,.12,.17,.19,.21,.23,.26,.30,.34,.39,.45,.5,.55,.60,.68,.73,.77,.81,.89,.94,.98]
    elif i in (7,9):
        levels=[.04,.07,.10,.14,.18,.22,.26,.30,.34,.38,.42,.46,.50,.54,.58,.62,.66,.70,.74,.78,.82,.86,.90,.94]
    else:levels=[]
    for side in (-1,1):
        def edge(m,y):
            return m[y].argmax(axis=-1) if side==-1 else m.shape[1]-1-m[y,::-1].argmax(axis=-1)
        yy=np.flatnonzero(alpha.any(1))
        boundary=np.column_stack((edge(alpha,yy),yy))
        for t in levels:
            row=int(y[0]+t*unit)
            ref=[int(edge(mask,row)),row]
            j=np.argmin(np.linalg.norm(boundary-ref,axis=1))
            add(f'outline_{side}_{t}',ref,boundary[j])
    return marks

def shot(i):
    master=Image.open(next((P/'references_hd').glob('%02d_*'%(10 if i==8 else i)))).convert('RGBA')
    if i==8:master=master.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
    mask=np.array(master)[:,:,3]>127
    w,h=master.size
    original=Image.new('RGB',master.size,(47,53,60))
    original.paste(master,(0,0),master.getchannel('A'))
    def shoot(p,cam):
        a,e,x,s,y,r,d=cam
        pos=875 if i<5 else 1630
        if i<5:y+=875*s
        return photo(p,a,w,h,(0,0,pos),h/s,e,distance=10000/d if d else 0,
                     normals=surface['normals'] if p is v else None,roll=r,principal=(x,y))
    cam=body[i] if i<5 else bust[i]
    pic,project,alpha=shoot(v,cam)
    def iou(end):
        return round(float((mask&alpha)[:end].sum()/(mask|alpha)[:end].sum()),6)
    stop={6:674,7:654,8:700,9:692,10:700}.get(i,h)
    score=dict(camera=list(cam),raw_iou=iou(stop),full_iou=iou(h),cut=stop)
    p=v
    if i==0:
        p=orient(v,sections,tri,surface['tags'],stance)
    if p is not v:
        pic.save(folder/f'bind_{i:02}.png')
        bind=pic
        pic,project,alpha=shoot(p,cam)
        np.save(work/f'compare_{i}.npy',p)
        grid('stance',3,[(label,im.resize((505,758),Image.Resampling.LANCZOS))
             for label,im in [('00    HD',original),('A pose    same lens',bind),('00    joint alignment',pic)]])
    score['iou']=iou(stop)
    marks=observations(i,mask,alpha,project,p)
    limit=3 if i<5 else 2.5
    score.update(landmarks=len(marks),worst_pct=max(q['error_pct'] for q in marks.values()),
                 within=sum(q['error_pct']<=limit for q in marks.values()))
    print(i,score,flush=True)
    print('outside',[(k,q['error_pct']) for k,q in marks.items() if q['error_pct']>limit],flush=True)
    score['points']=marks
    stats['views'][i]=score
    pic.save(folder/f'clay_{i:02}.png')
    overlay=features(pic,original,marks)
    if i>=6:
        box={6:(324,90,949,760),7:(317,55,942,725),8:(235,40,910,740),
             9:(323,90,948,760),10:(344,40,1019,740)}[i]
        overlay=overlay.crop(box)
    overlay.save(folder/f'features_{i:02}.png')
    return original,pic,score

def comparisons():
    for batch,name in [(range(5),'body'),(range(6,11),'head')]:
        panels=[]
        for i in batch:
            ref,pic,q=shot(i)
            for label,im in [('HD' if i!=8 else 'Reflected 10',ref),('Elf   %.4f'%q['iou'],pic)]:
                if i>=6:
                    box={6:(260,85),7:(255,32),8:(178,27),9:(257,84),10:(316,27)}[i]
                    im=im.crop((*box,box[0]+760,box[1]+760))
                size=(375,375) if i>=6 else (367,550)
                panels.append((f'{i:02}   {label}',im.resize(size,Image.Resampling.LANCZOS)))
            if i in (2,4,8,10):
                number=1 if len(panels)==6 else 2
                grid(f'{name}_{number}',2 if i>=6 else len(panels)//2,
                     panels if i>=6 else panels[::2]+panels[1::2])
                panels=[]

if __name__=='__main__':
    if len(sys.argv)>1:
        for i in map(int,sys.argv[1:]):shot(i)
    else:
        comparisons()
        details()
        motion()
        old=lineup()
        from measure import gate
        gate(stats,old)
