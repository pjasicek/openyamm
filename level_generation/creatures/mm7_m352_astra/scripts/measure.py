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
    # The shaven cage is a construction surface only. No second skin under the beard.
    t=tri[np.isin(surface['tags'],['Face','Lip','Beard'])]
    result={}
    for dz in [20,30,40,45,50]:
        z=stats['landmarks_mm']['nose'][2]-dz
        q=section(surface['skin'],t,[0,0,1],z)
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
    sleeve=json.loads((work/'sections.json').read_text())['sleeve']
    lip=v[sleeve[9]]
    _,_,axes=np.linalg.svd(lip-lip.mean(0),full_matrices=False)
    normal=axes[-1]
    t=tri[(surface['tags']=='Arm')&(v[tri[:,0],0]>0)]
    arm=section(v,t,normal,lip.mean(0)@normal).reshape(-1,3)
    widths=np.ptp(lip@axes[:2].T,0)
    forearm=np.ptp(arm@axes[:2].T,0)
    stats['cuff']=dict(opening_mm=widths.round(2).tolist(),forearm_mm=forearm.round(2).tolist(),
                       ratio=(widths/forearm).round(4).tolist())
    stats['deltoid_mm']=round(float(2*poses['hang'][np.ravel(sleeve[:3]),0].max()),2)
    stats['stand_mm']=round(float(np.ptp(poses['stand'][:,2])),3)
    stats['skin_half_widths_mm']=cheeks(stats)
    sample=np.array([70.8,75.8,83.8,79.6,65.2])
    lengths=np.array(stats['digit_lengths_mm']).reshape(2,5)
    ratios=lengths/lengths[:,2,None]
    stats['digits']=dict(target=(sample/sample[2]).round(4).tolist(),ratios=ratios.round(4).tolist(),
                         max_error=round(float(np.abs(ratios-sample/sample[2]).max()),5))
    for k in ('cuff','deltoid_mm','stand_mm','skin_half_widths_mm','digits'):print(k,stats[k])

def expression(stats):
    m=np.array
    v=surface['v']
    p={k:m(q) for k,q in stats['landmarks_mm'].items()}
    lid=p['lid_top'][2]-p['lid_low'][2]
    brow=(p['brow'][2]+p['brow_base'][2])/2-p['lid_top'][2]
    length=p['brow_end'][0]-p['brow_inner'][0]
    thickness=p['brow'][2]-p['brow_base'][2]
    # 06, left of the sitter. The thickness is taken through the main body of the brow.
    delta=3.43*m([lid,brow,length,thickness])-m([31,29,127,23])
    # Least squares circumcircle through the tip and its two neighbouring profile arcs.
    q=v[[84,99,115,131,147],1:]
    a,b,c=np.linalg.lstsq(np.c_[2*q,np.ones(len(q))],(q*q).sum(1),rcond=None)[0]
    radius=float(np.sqrt(a*a+b*b+c))
    drop=p['seam'][2]-p['corner'][2]
    hair=sum(stats['material_triangles'][k] for k in ('Hair','Forelock'))
    result=dict(lid_mm=lid,brow_mm=brow,brow_length_mm=length,brow_thickness_mm=thickness,
                corner_drop_mm=drop,tip_radius_mm=radius,alar_width_mm=p['alar'][0]*2,
                worst_pct=float(np.abs(delta).max()/7.7),hair_triangles=hair)
    print('Portrait',result)
    stats['expression']={k:round(float(u),4) for k,u in result.items()}
    return .0<=drop<=1 and 8<=brow<=10 and radius>=8 and 1900<=hair<=2300 and max(abs(delta))<=7.7

def gate(stats):
    stats['trials']=json.loads((work/'trial.json').read_text())
    stats['blend_sha256']=hashlib.sha256((work/'mm7_m352_astra.blend').read_bytes()).hexdigest()
    dimensions(stats)
    face_ok=expression(stats)
    (folder/'gate.json').write_text(json.dumps(stats,indent=2)+'\n')
    assert face_ok
    assert 3<=len(stats['notch_depths_mm'])<=5 and stats['max_lock_step_deg']<=12
    assert all(12<=d<=25 for d in stats['notch_depths_mm']) and stats['forehead_roll_mm']<=9
    for g in stats['locks']:
        assert 20<=g['tip_width_mm']<=45 and g['tip_gap_mm']<=8
        assert 3<=g['tip_thickness_mm'][0]<=g['tip_thickness_mm'][1]<=5
    assert all(stats[k]==0 for k in ('nonmanifold_edges','nonmanifold_vertices','reversed_triangles',
                                      'zero_area','inside_faces','loose','self_intersections','inconsistent','floor_m'))
    assert len(stats['components'])==2 and min(stats['component_volumes_m3'])>0
    assert stats['triangles']<=12000 and stats['height_m']==1.65 and stats['stand_mm']==1650
    assert all(x['maximum_deg']<=35 for x in stats['dihedrals'].values())
    assert len(stats['tips_after_cuts'])==10 and stats['digits']['max_error']<=.035
    assert stats['deltoid_mm']<=500 and max(stats['cuff']['ratio'])<=1.6
    assert len(stats['trials'])==13 and stats['trials']['reach']['hand_cuff_mm']<=5
    assert all(not x['intersections'] and x['min_mm2']>0 and x.get('rigid_mm',0)<.1 for x in stats['trials'].values())
    assert stats['material_triangles']['Brass']==44*12
    assert min(stats['welded_armhole_edges'])>0
    for dz,minimum in [(20,52),(30,50),(40,48),(45,46),(50,44)]:
        row=stats['skin_half_widths_mm'][dz]
        assert min(row[40])>=minimum-2 and min(row[55]+row[70])>=minimum+2
    assert len(stats['views'])==10
    assert all(stats['views'][i]['profile_px']<=.015*807 for i in (8,10))
    for i in (1,2,3,4):
        assert stats['views'][i]['iou']>=.90 and stats['views'][i]['shoulder_pct']<=1.5
    for i in (6,7,8,10):
        view=stats['views'][i]
        assert view['iou']>=.93 and view['landmarks']>=30 and view['worst_pct']<=2.5
    print('Stage 1 checks passed.')

if __name__=='__main__':
    dimensions(json.loads((work/'mesh.json').read_text()))
