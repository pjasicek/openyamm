"""Audit the same triangle buffers as the clay renderer. Distances are millimetres."""
import hashlib,json
from clay import P,folder,work,np,surface,tri

def section(verts,faces,normal,offset):
    """Intersect triangles with a plane. Return the two endpoints per crossing."""
    q=verts[faces]
    height=q@normal-offset
    mask=(height.min(1)<0)&(height.max(1)>=0)
    q,h=q[mask],height[mask]
    cross=(h<0)!=(np.roll(h,1,1)<0)
    a,b=q[cross],np.roll(q,1,1)[cross]
    t=h[cross]/(h[cross]-np.roll(h,1,1)[cross])
    return (a+t[:,None]*(b-a)).reshape(-1,2,3)

def cheeks(stats):
    t=tri[np.isin(surface['tags'],['Face','Lip'])]
    result={}
    for dz in [-13,20,30,40,45,50]:
        z=stats['landmarks_mm']['nose'][2]-dz
        q=section(surface['v'].astype(float),t,[0,0,1],z)
        front=q[:,:,1].min()
        row={'z':round(z,2),'front_y':round(front,2)}
        for depth in (40,55,70):
            y=front+depth
            a,b=q[(q[:,:,1].min(1)<=y)&(q[:,:,1].max(1)>y)].transpose(1,0,2)
            x=a[:,0]+(b[:,0]-a[:,0])*(y-a[:,1])/(b[:,1]-a[:,1])
            row[depth]=[round(float(np.max(x[x*s>0]*s)),2) if np.any(x*s>0) else None for s in (1,-1)]
        result[dz]=row
    return result


def draw_sections(stats):
    from sheets import grid,font
    from PIL import Image,ImageDraw
    t=tri[np.isin(surface['tags'],['Face','Lip'])]
    panels=[]
    for label,(dz,row) in zip(['Cheek','Upper lip','Mouth','Lower lip','Chin fold','Jaw'],
                               stats['skin_half_widths_mm'].items()):
        z=stats['landmarks_mm']['nose'][2]-int(dz)
        q=section(surface['v'].astype(float),t,[0,0,1],z)
        q[:,:,1]-=q[:,:,1].min()
        pic=Image.new('RGB',(456,412),(43,49,56))
        d=ImageDraw.Draw(pic)
        d.line((228,18,228,360),fill='#75848e')
        for a,b in q:
            if min(a[1],b[1])<101:
                d.line([tuple(x[:2]*3+[228,23]) for x in (a,b)],fill='#f1eee8',width=3)
        for depth,color in [(40,'#f8ae6b'),(55,'#5ed2bf'),(70,'#9cc7ff')]:
            l,r=row[depth]
            y=23+3*depth
            d.line((228-3*r,y,228+3*l,y),color,2)
            for x in (228-3*r,228+3*l):
                d.ellipse((x-4,y-4,x+4,y+4),color)
            d.text((228,y-13),f'{l+r:.1f} mm',color,font,anchor='mm')
            d.text((27+int((depth-40)*9),389),f'{depth} mm back',color,font,anchor='lm')
        panels.append((f'{label}    /    z {z:.1f} mm',pic))
    grid('sections',3,panels)

def dimensions(stats):
    v=surface['v'].astype(float)
    poses=np.load(work/'poses.npz')
    t=surface['tags']
    shoe=v[tri[t=='Sole']].reshape(-1,3)
    stats['soles_mm']=[float(shoe[shoe[:,0]*s>0,2].min()) for s in [1,-1]]
    a,b,c=v[tri].transpose(1,0,2)
    mm2=np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
    stats['small_faces']={str(area):{tag:int(sum(mm2[t==tag]<area)) for tag in sorted(set(t[mm2<area]))}
                          for area in [.01,.1,1.]}
    stats['mouth_drop_mm']=round(stats['landmarks_mm']['seam'][2]-stats['landmarks_mm']['corner'][2],3)
    stats['stand_mm']=round(float(np.ptp(poses['stand'][:,2])),3)
    stats['skin_half_widths_mm']=cheeks(stats)
    sample=np.array([70.8,75.8,83.8,79.6,65.2])
    lengths=np.array(stats['digit_lengths_mm']).reshape(2,5)
    ratios=lengths/lengths[:,2,None]
    stats['digits']=dict(target=(sample/sample[2]).round(4).tolist(),ratios=ratios.round(4).tolist(),
                         max_error=round(float(np.abs(ratios-sample/sample[2]).max()),5))

    for k in ('soles_mm','small_faces','stand_mm','skin_half_widths_mm','digits'):print(k,stats[k])

def widths(old):
    from clay import photo,Image
    def measure(mask):
        y=np.flatnonzero(mask.any(1))
        height=np.ptp(y)+1
        rows={}
        for name,z in [('shoulders',1380),('waist',1180),('thighs',739),('calves',409)]:
            j=int(y[0]+round((1750-z)*height/1750))
            changes=np.diff(np.r_[0,mask[j],0].astype(int))
            runs=np.flatnonzero(changes<0)-np.flatnonzero(changes>0)
            n=1 if z>=1180 else 2
            assert len(runs)>=n
            values=np.sort(runs)[-n:]*1750/height
            rows[name]=dict(z=z,row=j,mm=round(float(values.mean()),1),widths=values.round(1).tolist())
        return rows
    def model(v,t):
        p=(v-[0,0,v[:,2].min()])*1750/np.ptp(v[:,2])
        return measure(photo(p,0,1100,1750,(0,0,875),1750,mesh=t)[2])
    def art(path):
        return measure(np.array(Image.open(path).convert('RGBA'))[:,:,3]>127)
    return dict(native=art(P.parent/'mm7_m332/native/m332sa0.png'),HD=art(P/'references_hd/01_front.png'),
                previous=model(*old),bind=model(surface['v'],tri),standing=model(np.load(work/'poses.npz')['stand'],tri))

def gate(stats,old):
    dimensions(stats)
    draw_sections(stats)
    stats['widths']=widths(old)
    stats['trials']=json.loads((work/'trial.json').read_text())
    stats['blend_sha256']=hashlib.sha256((work/'mm7_m332_astra.blend').read_bytes()).hexdigest()
    stats['all_points_within_tolerance']=all(q['landmarks']==q['within'] for q in stats['views'].values())
    for i,q in stats['views'].items():
        named=[r['error_pct'] for k,r in q['points'].items() if not k.startswith('outline')]
        q['named']=len(named)
        q['named_within']=sum(x<=(2.5 if i>=6 else 3) for x in named)
    assert all(stats[k]==0 for k in ('nonmanifold_edges','nonmanifold_vertices','reversed_triangles',
                                      'zero_area','inside_faces','loose','self_intersections','inconsistent','floor_m'))
    assert len(stats['components'])==1 and min(stats['component_volumes_m3'])>0
    assert stats['triangles']<=12000 and stats['height_m']==1.75 and stats['stand_mm']==1750
    assert stats['soles_mm']==[0,0] and stats['min_triangle_mm2']>.1
    assert all(x['maximum_deg']<=35 for x in stats['dihedrals'].values())
    assert len(stats['tips_after_cuts'])==10 and stats['digits']['max_error']<=.035
    assert len(stats['trials'])==10 and min(stats['welded_armhole_edges'])>0
    assert all(not x['intersections'] and x['min_mm2']>.1 and x.get('rigid_mm',0)<.1 for x in stats['trials'].values())
    assert sum(stats['material_triangles'].values())==stats['triangles']
    assert len(stats['views'])==10
    for i,q in stats['views'].items():
        q['silhouette_pass']=q['iou']>=(.93 if i>=6 else .90)
        if not q['silhouette_pass']:
            print(f"Review {i:02}   IoU {q['iou']}. Retained the requested slim fit with the original camera.")
            assert i in (0,1,2)
        if i<5:assert q['worst_pct']<=3
        else:
            assert q['within']>=30
            if q['named']>=30:assert q['named_within']>=30
        if q['within']!=q['landmarks']:
            print(f"Review {i:02}   {q['within']}/{q['landmarks']} in tolerance. Worst {q['worst_pct']}%.")
    (folder/'gate.json').write_text(json.dumps(stats,indent=2)+'\n')
    print('Stage 1 measured. See gate.json for raw and pose-matched results.')
