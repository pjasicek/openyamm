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

def overhang(stats):
    # Compare every point on the front sweep to the welded skin seam at the same x.
    # Each edge is linear between the seam's knots, so extrema occur at a knot or vertex.
    v=surface['v']
    hair=tri[surface['tags']=='Hair']
    seam=np.intersect1d(hair,tri[surface['tags']=='Face'])
    seam=v[seam]
    seam=seam[(seam[:,2]>1620)&(abs(seam[:,0])<=abs(stats['landmarks_mm']['recession'][0])+1)]
    seam=seam[seam[:,0].argsort()]
    points=v[np.unique(hair)]
    points=points[(points[:,0]>=seam[0,0])&(points[:,0]<=seam[-1,0])]
    section_max=max(y-section(v,hair,[1,0,0],x)[:,:,1].min() for x,y,z in seam)
    return round(float(max(section_max,(np.interp(points[:,0],*seam[:,:2].T)-points[:,1]).max())),3)

def cheeks(stats):
    t=tri[np.isin(surface['tags'],['Face','Lip'])]
    result={}
    for dz in [20,30,40,45,50,55,60]:
        z=stats['landmarks_mm']['nose'][2]-dz
        q=section(surface['v'],t,[0,0,1],z)
        front=q[:,:,1].min()
        row={'z':round(z,2),'front_y':round(front,2)}
        for depth in (40,55,70):
            y=front+depth
            a,b=q[(q[:,:,1].min(1)<=y)&(q[:,:,1].max(1)>y)].transpose(1,0,2)
            x=a[:,0]+(b[:,0]-a[:,0])*(y-a[:,1])/(b[:,1]-a[:,1])
            row[depth]=[round(float(np.max(x[x*s>0]*s)),2) if np.any(x*s>0) else None for s in (1,-1)]
        result[dz]=row
    return result

def dimensions(stats):
    v=surface['v'].astype(float)
    poses=np.load(work/'poses.npz')
    sections=json.loads((work/'sections.json').read_text())
    sleeve=sections['sleeve']
    chin=stats['landmarks_mm']['chin'][2]
    # Front V where the skin meets linen. Pixel stations on 01 and unscaled sa0.
    model=[1700-chin,chin-v[sections['neck'][-1][0],2],np.ptp(v[:sections['head'],0])]
    stats['proportions_pct']={k:(100*np.array(q)/h).round(3).tolist() for k,h,q in [
        ('M362',1700,model),('01',1479,[187,95,163]),('sa0',194,[30,12,26])]}
    print('Proportions',stats['proportions_pct'])
    widths=[]
    for row in sleeve[5:12]:
        q=v[row]
        widths.append(np.linalg.norm(q[:,None]-q[None,:],axis=2).max())
    stats['sleeve_mm']=round(float(max(widths)),2)
    stats['stand_mm']=round(float(np.ptp(poses['stand'][:,2])),3)
    stats['skin_half_widths_mm']=cheeks(stats)
    sample=np.array([70.8,75.8,83.8,79.6,65.2])
    lengths=np.array(stats['digit_lengths_mm']).reshape(2,5)
    ratios=lengths/lengths[:,2,None]
    stats['digits']=dict(target=(sample/sample[2]).round(4).tolist(),ratios=ratios.round(4).tolist(),
                         max_error=round(float(np.abs(ratios-sample/sample[2]).max()),5))
    for k in ('sleeve_mm','stand_mm','skin_half_widths_mm','digits'):print(k,stats[k])

def expression(stats):
    m=np.array
    v=surface['v']
    p={k:m(q) for k,q in stats['landmarks_mm'].items()}
    lid=p['lid_top'][2]-p['lid_low'][2]
    brow=(p['brow'][2]+p['brow_base'][2])/2-p['lid_top'][2]
    length=p['brow_end'][0]-p['brow_inner'][0]
    thickness=p['brow'][2]-p['brow_base'][2]
    # 06, left of the sitter. The thickness is taken through the main body of the brow.
    delta=3.5*m([lid,brow,length,thickness])-m([30,29,134,23])
    # Least squares circumcircle through the tip and its two neighbouring profile arcs.
    q=m([p[k][1:] for k in ('tip_high','supratip','nose','tip_low','infratip')])
    a,b,c=np.linalg.lstsq(np.c_[2*q,np.ones(len(q))],(q*q).sum(1),rcond=None)[0]
    radius=float(np.sqrt(a*a+b*b+c))
    drop=p['seam'][2]-p['corner'][2]
    # The visible width just below the chin in 06 is 386 px at row 810.
    skin=tri[np.isin(surface['tags'],['Face','Neck'])]
    neck=np.ptp(section(v,skin,[0,0,1],1478)[:,:,0])
    jaw=2*p['jaw_angle'][0]
    neck_error=100*abs(neck/jaw*379/386-1)
    tip_spread=np.ptp(v[[2398,2395,1207,1211,2022,2023,820,810],2])
    iris=np.ptp(v[np.unique(tri[(surface['tags']=='Limbus')&(v[tri,0].mean(1)>0)]),0])
    ratio=iris/(p['outer'][0]-p['inner'][0])
    assert neck_error<=5 and 30<=tip_spread<=40 and .43<=ratio<=.47
    hair=stats['material_triangles']['Hair']
    result=dict(lid_mm=lid,brow_mm=brow,brow_length_mm=length,brow_thickness_mm=thickness,
                corner_drop_mm=drop,tip_radius_mm=radius,alar_width_mm=p['alar'][0]*2,
                worst_pct=float(np.abs(delta).max()/7.62),hair_triangles=hair)
    result.update(neck_mm=neck,jaw_mm=jaw,neck_error_pct=neck_error,tip_spread_mm=tip_spread,
                  iris_mm=iris,iris_fraction=ratio)
    print('Portrait',result)
    stats['expression']={k:round(float(u),4) for k,u in result.items()}
    return 0<=drop<=1 and 8<=brow<=10 and radius>=8 and max(abs(delta))<=7.62

def gate(stats):
    stats['trials']=json.loads((work/'trial.json').read_text())
    stats['blend_sha256']=hashlib.sha256((work/'mm7_m362_astra.blend').read_bytes()).hexdigest()
    dimensions(stats)
    face_ok=expression(stats)
    stats['overhang_mm']=overhang(stats)
    from likeness import calipers
    calipers(stats,surface['v'],json.loads((work/'sections.json').read_text())['neck'])
    (folder/'gate.json').write_text(json.dumps(stats,indent=2)+'\n')
    assert face_ok and stats['overhang_mm']<=10
    assert max(a[2] for a in stats['calipers'].values())<=4
    assert 100<=stats['throat_angle']<=115
    assert 1600<=stats['material_triangles']['Hair']<=2200
    assert min(stats['views'][i]['hair_iou'] for i in [8,10])>=.90
    assert all(stats[k]==0 for k in ('nonmanifold_edges','nonmanifold_vertices','reversed_triangles',
                                      'zero_area','inside_faces','loose','self_intersections','inconsistent','floor_m'))
    assert min(stats['component_volumes_m3'])>0
    assert stats['triangles']<=12000 and stats['height_m']==1.7 and stats['stand_mm']==1700
    assert all(x['maximum_deg']<=35 for x in stats['dihedrals'].values())
    assert len(stats['tips_after_cuts'])==10 and stats['digits']['max_error']<=.035
    assert len(stats['digit_gaps_mm'])==8 and min(stats['digit_gaps_mm'])>0
    assert stats['sleeve_mm']<=1.9*112
    assert len(stats['trials'])==14 and stats['trials']['reach']['hand_mm']<=5
    assert all(not x['intersections'] and x['min_mm2']>0 and x.get('rigid_mm',0)<.1 for x in stats['trials'].values())
    assert stats['material_triangles']['Brass']==26*14+10*20
    assert min(stats['welded_armhole_edges'])>0
    for dz,minimum in [(20,52),(30,50),(40,48),(45,46),(50,44)]:
        row=stats['skin_half_widths_mm'][dz]
        assert min(row[40])>=minimum-2 and min(row[55]+row[70])>=minimum+2
    assert len(stats['views'])==10
    for i in (1,2,3,4):
        assert stats['views'][i]['iou']>=.90 and stats['views'][i]['shoulder_pct']<=1.5
    for i in (6,7,8,10):
        view=stats['views'][i]
        assert view['iou']>=.93 and view['landmarks']>=30 and view['worst_pct']<=2.5
    print('Stage 1 checks passed.')

if __name__=='__main__':
    stats=json.loads((work/'mesh.json').read_text())
    dimensions(stats)
    expression(stats)
