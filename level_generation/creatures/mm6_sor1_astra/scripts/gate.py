"""Check the model and disposable fixtures and assemble the stage-one review."""
import json
from sheets import *
from cameras import projections,points,height

def read(name):
    return json.loads((work/(name+'.json')).read_text())
stats=read('mesh')
def box(im):
    x,y,r,b=im.getchannel('A').point(lambda i:255*(i>127)).getbbox()
    return (x+r)/2,y,b-y
def align(im,target):
    x,y,h=box(im)
    tx,ty,th=box(target)
    s=h/th
    return im.transform(target.size,Image.Transform.AFFINE,(s,0,x-tx*s,0,s,y-ty*s),Image.Resampling.BICUBIC)
# Polygon on the master isolates the head from the costume at neck height.
cut={
6:[(0,511),(319,511),(412,623),(435,851),(813,851),(833,650),(926,511),(1254,511)],
7:[(0,535),(291,535),(306,621),(306,731),(330,798),(353,840),(539,840),(820,788),(937,682),(966,542),(1254,542)],
8:[(0,835),(380,835),(448,764),(655,738),(815,655),(896,613),(970,489),(1254,489)],
9:[(0,666),(1254,666)],
10:[(0,492),(299,492),(368,605),(487,651),(682,725),(814,741),(892,833),(1254,833)]}

def face_width():
    m=np.load(work/'surface.npz')
    t=m['v'][m['tri'][np.isin(m['tags'],['Face','Lip','Beard','Brow'])]]
    result={}
    for z in [1559,1517,1496]:
        # Intersect the actual triangles first with the horizontal plane, then at fixed depth from this slice's front.
        a=t[(t[:,:,2].min(1)<=z)&(t[:,:,2].max(1)>z)]
        b=np.roll(a,1,1)
        ix=(a[:,:,2]<=z)!=(b[:,:,2]<=z)
        a,b=a[ix],b[ix]
        p=(a+(b-a)*((z-a[:,2])/(b[:,2]-a[:,2]))[:,None]).reshape(-1,2,3)
        front=float(p[:,:,1].min())
        width=[]
        for d in [40,55,70]:
            y=front+d
            a,b=p.transpose(1,0,2)
            sel=(a[:,1]<=y)!=(b[:,1]<=y)
            a,b=a[sel],b[sel]
            x=a[:,0]+(b[:,0]-a[:,0])*(y-a[:,1])/(b[:,1]-a[:,1])
            width.append(round(float(np.ptp(x)),2) if len(x)>=2 else None)
        result[z]=dict(front_y_mm=round(front,2),width=width)
    return result

def anchors(i,A,B,clay):
    marks={}
    def add(name,a,b):
        err=np.linalg.norm(np.array(a)-b)
        marks[name]=dict(master=list(map(float,a)),clay=np.round(b,2).tolist(),error_pct=round(float(err*100/height[i]),4))
    predicted=projections(i,stats)
    for k,target in points.get(i,{}).items():
        add(k,target,predicted[k])
    # In oblique and rear views measure paired outline crossings as well.
    if i in (7,9):
        for row in (range(120,361,40) if i==7 else range(120,581,40)):
            a,b=[np.flatnonzero(mask[row]) for mask in [A,B]]
            for side,j in [('left',0),('right',-1)]:
                add(side+str(row),(a[j],row),(b[j],row))
    if i!=6:
        for col in (range(400,861,40) if i in (7,9) else range(520,721,40)):
            a,b=[np.flatnonzero(mask[:,col])[0] for mask in [A,B]]
            add('crown'+str(col),(col,a),(col,b))
    # Show and retain every additional diagnostic even if a view has more than 30 correspondences.
    draw=ImageDraw.Draw(clay)
    for k,item in marks.items():
        x,y=item['master']
        a,b=item['clay']
        ink=(128,236,215) if item['error_pct']<=2.5 else (249,112,92)
        draw.line((x,y,a,b),fill=ink,width=3)
        draw.ellipse((x-6,y-6,x+6,y+6),outline=ink,width=3)
        draw.ellipse((a-3,b-3,a+3,b+3),fill='white')
    return marks

def compare():
    sheets={k:[] for k in ['body','head','body_mix','head_mix','lines','points']}
    data={}
    for p in sorted(P.glob('references_hd/[01]*.png')):
        i=int(p.name[:2])
        ref=Image.open(p)
        clay=Image.open(work/p.name)
        assert not any(clay.getchannel('A').getpixel((x,y)) for x in range(clay.width) for y in (0,clay.height-1))
        if i<5:clay=align(clay,ref)
        assert clay.size==ref.size
        A,B=[np.array(im.getchannel('A'))>=128 for im in [ref,clay]]
        if i>=6:
            mask=Image.new('L',ref.size)
            ImageDraw.Draw(mask).polygon([(0,0)]+cut[i]+[(1254,0)],fill=1)
            A&=np.array(mask)>0
            B&=np.array(mask)>0
        score=round(float((A&B).sum()/(A|B).sum()),6)
        name=p.stem.replace('_',' ')
        data[i]=dict(iou=score,master_px=int(A.sum()),clay_px=int(B.sum()))
        key='body' if i<5 else 'head'
        c=grey(clay) if i<5 else get('portrait_'+p.stem)
        r=grey(ref)
        if i==6:
            pair=Image.new('RGB',(2*r.width,r.height))
            pair.paste(r,(0,0))
            pair.paste(c,(r.width,0))
            pair.save(review/'head_front.png')
        sheets[key].append((name+'    /    HD',r))
        sheets[key].append((f'Clay    /    IoU {score:.4f}',c))
        sheets[key+'_mix'].append((name,Image.blend(r,c,.5)))
        if i>=6:
            sheets['lines'].append((name,edge_overlay(r,c)))
            overlay=grey(clay)
            m=anchors(i,A,B,overlay)
            errs=sorted(j['error_pct'] for j in m.values())
            count=sum(v<=2.5 for v in errs)
            data[i].update(landmarks=m,count=count,total=len(m),error_30_pct=errs[29],max_pct=errs[-1])
            sheets['points'].append((f'{name}    /    {count} of {len(m)} within 2.5%',overlay))
        print(i,score,data[i].get('count'),data[i].get('error_30_pct'),flush=True)
    for name in ['body','head']:
        cells=sheets[name]
        sheets[name]=cells[::2]+cells[1::2]
    board('body_pairs','BODY   /   ALPHA FIT',sheets['body'],5,(480,720))
    board('head_pairs','PORTRAITS   /   HD AND CLAY',sheets['head'],5,(622,622))
    board('body_overlay','BODY   /   HALF MIX',sheets['body_mix'],5,(442,663))
    board('head_overlay','HEAD   /   HALF MIX',sheets['head_mix'],3,(641,641))
    board('feature_lines','MASTER EDGES OVER CLAY',sheets['lines'],3,(695,695),'Gold traces the desaturated HD reference.')
    board('landmarks','HEAD   /   REPROJECTION',sheets['points'],3,(692,692),
          'Ring = HD landmark     White point = projection     Teal ≤ 2.5% of head height     Coral > 2.5%')
    return data

def check():
    data=compare()
    staff=read('staff')
    grip=read('grip')['27.6mm']
    trial=read('trial')
    seat=read('seat')
    standing=np.load(work/'standing.npy')
    sec=read('sections')
    edge=standing[sec['outer'][-1]]
    hem=dict(width_mm=float(np.ptp(edge[:,0])),opening_mm=float(edge[0,0]-edge[-1,0]),low_mm=float(edge[:,2].min()))
    rim=np.load(work/'surface.npz')['v'][sec['outer'][-1]]
    tangents=np.diff(rim,axis=0)
    tangents/=np.linalg.norm(tangents,axis=1)[:,None]
    hem.update(height_range_mm=float(np.ptp(rim[:,2])),
               max_turn_deg=float(np.rad2deg(np.arccos((tangents[:-1]*tangents[1:]).sum(1))).max()))
    assert 20<=hem['height_range_mm']<=40 and hem['max_turn_deg']<=25
    assert 108<=face_width()[1496]['width'][-1]<=115
    fingers=np.array(stats['digit_lengths_mm']).reshape(2,5)
    ratios=fingers/fingers[:,2,None]
    report=dict(mesh=stats,staff=staff,portrait_width_mm=face_width(),comparisons=data,grip=grip,
                trials=trial,seating=seat,hem=hem,length_ratios=ratios.tolist())
    (review/'stage1.json').write_text(json.dumps(report,indent=2))
    print(report['portrait_width_mm'],hem,ratios)
    assert stats['triangles']<=12000 and staff['triangles']<=900
    for m in [stats,staff]:
        assert min(m['component_volumes_m3'])>0
        for key in ['zero_area','nonmanifold_edges','nonmanifold_vertices','inconsistent','loose',
                    'reversed_triangles','self_intersections','inside_faces']:
            assert m[key]==0,(key,m[key])
        assert all(t['maximum_deg']<=35 for t in m['dihedrals'].values())
    assert stats['height_m']==1.695 and stats['floor_m']==0
    assert staff['floor_m']==-1.05 and staff['height_m']==.71
    assert len(data)==10 and min(data[i]['iou'] for i in range(5))>=.90
    assert min(data[i]['iou'] for i in [6,8,10])>=.93
    assert min(data[i]['count'] for i in range(6,11))>=30
    assert len(stats['tips_after_cuts'])==10 and min(stats['tips_after_cuts'])>=24
    assert (np.abs(ratios-[.845,.905,1,.95,.778])<.025).all()
    for g in grip.values():
        assert g['staff_triangle_hits']==g['shaft_hits']==g['hand_self_hits']==0
        assert max(g['adjacent_mm'])<.5
        assert 0<g['palm_mm']<1 and 0<=g['thumb_to_index_mm']<1
    assert max(seat['rosettes_mm'])<=4
    assert len(trial)==16
    for name,q in trial.items():
        assert q['body_hits']==q['staff_hits']==0,(name,q)
        assert all(d<4 for d in q['wing_gap_mm'])
    assert .31<hem['width_mm']/1695<.35 and 70<hem['opening_mm']<110
    panels()
    print('Stage 1 checks passed.')

if __name__=='__main__':check()
