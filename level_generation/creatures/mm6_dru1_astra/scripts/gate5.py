"""Check both GLBs on the identical sampled poses and reference landmarks."""
from profile5 import *
from features import points
spans=json.loads((cache/'spans.json').read_text())

def arm_gate(label):
    x=np.load(cache/f'{label}_skin.npy',mmap_mode='r')
    p=np.load(cache/f'{label}_joints.npy')
    centres=[]
    rims=[]
    thickness=[]
    angles=[]
    profiles=[]
    for rows,(sign,i) in zip(section['arms'],sides):
        wrist=np.arange(16)+rows[-1][-1]+1
        radii=[]
        for j,row in enumerate([*rows,wrist]):
            if j<3:continue  # shoulder dome
            n=i+(j>=13)
            center=x[:,row].astype(float).mean(1)
            radii.append(norm(x[:,row]-center[:,None],axis=2).mean(1))
            dist=norm(np.cross(center-p[:,n],unit(p[:,n+1]-p[:,n])),axis=1)
            centres.append(np.where(norm(center-p[:,i+1],axis=1)>40,dist,0))
            if j in (6,7,8,9,17,18,19,20):rims.append(dist)
        profiles.append(np.array(radii)[:,0])
        if label=='new':
            # Check the taper of the armlet, forearm and bracer at every sample.
            # Elbow flexion can move the crest from 38.5 to 60 mm below the joint.
            assert np.all(np.maximum(radii[14-3],radii[15-3])>radii[13-3])
            for j in (6,7,8,15,17,18,19):
                assert np.all(radii[j-3]>radii[j-2]),(sign,j)
        for u,h in [(5,6),(10,9),(16,17),(21,20)]:
            thickness.append(norm(x[:,rows[u]]-x[:,rows[h]],axis=2))
        upper,lower=np.diff(p[0,i:i+3],axis=0)
        angles.append(np.degrees([np.arctan2(sign*lower[0],-lower[2]),
            np.arctan2(upper[1],-upper[2])-np.arctan2(lower[1],-lower[2])]))
    c,r,g=np.max(centres,0),np.max(rims,0),np.hstack(thickness)
    clips={}
    for name,(a,b) in spans.items():
        clips[name]=dict(centre_mm=c[a:b].max(),rim_mm=r[a:b].max(),gap_mm=[g[a:b].min(),g[a:b].max()],
                         floor_mm=x[a:b,:,2].min())
    return dict(passed=bool(c.max()<=4 and r.max()<=2 and g.min()>=4 and g.max()<=6),
                standing_front_bend_deg=angles,standing_mean_radii_mm=profiles,peak_mm=c.max(),rim_mm=r.max(),gap_mm=[g.min(),g.max()],clips=clips)

def chest_gate(v):
    u=tri[np.isin(tags,['Bodice','Skin','Leather edge','Neck'])]
    z=np.arange(1142.1,1304,.5)
    y=np.array([sections(v[u],h)[:,:,1].min() for h in z])
    peak=y.argmin()
    data=dict(waist_mm=-y[0],peak_mm=-y[peak],above_belt_mm=z[peak]-1142,
              belt_mm=115,projection_mm=-y[peak]-115)
    # Align to the tip of the upper gold trim. Mirror 04 into left profile.
    for no,y0,x0,angle in [(3,470,403,-1.),(4,480,401,1.3)]:
        a=np.array(Image.open(next((P/'references_hd').glob('%02d*.png'%no))))
        if no==4:a=a[:,::-1]
        rows=np.arange(y0-126,y0+1)
        edge=(a[rows,:,3]>=128).argmax(1)
        ref=dense(np.c_[edge-x0,rows-y0])
        surf=np.vstack([[0.,0.],np.c_[y+115,1142-z]*.844])
        a=np.radians(angle)
        model=dense(surf@[[np.cos(a),np.sin(a)],[-np.sin(a),np.cos(a)]])
        errors=[]
        for src,dst in [(model,ref),(ref,model)]:
            src=src[src[:,1]>=-126]
            errors.append(cKDTree(dst).query(src)[0].max())
        data[str(no)]=dict(anchor_px=[x0,y0],pitch_deg=angle,master_to_belt_mm=(x0-edge.min())/.844,
                           master_above_belt_mm=(y0-rows[edge.argmin()])/.844,
                           deviations_px=errors,maximum_px=max(errors))
    return data

def surface(l,v):
    t=np.load(cache/f'tri{l}.npy')
    def area(v):
        a,b,c=v[t].transpose(1,0,2)
        return np.cross(b-a,c-a)
    old,cur=area(base),area(v)
    cos=(unit(old)*unit(cur)).sum(1)
    mask=np.isin(t,part('Skin','Bodice','Leather edge')).all(1)&(base[t,2].min(1)>1100)
    ratio=np.sqrt(norm(old,axis=1)/norm(cur,axis=1))
    return dict(triangles=len(t),min_normal_dot=cos.min(),density_range=[ratio[mask].min(),ratio[mask].max()])

def parity():
    g,old=Glb(new),Glb(v4)
    for k in old.json:
        if k!='accessors':assert old.json[k]==g.json[k],k
    allowed=set()
    levels=[np.load(cache/f'level{l}.npz') for l in range(4)]
    positions=[a['v'] for a in levels]
    weights=[a['w'] for a in levels]
    geo=[surface(l,v) for l,v in enumerate(positions)]
    for l,pr,a,t,ids in attributes(old,Glb(backup)):
        attrs=pr['attributes']
        allowed.update(attrs[key] for key in ('POSITION','NORMAL','WEIGHTS_0','JOINTS_0'))
        q={k:g.accessor(x) for k,x in attrs.items()}
        delta=1000*blender(q['POSITION'].astype(float)-a['POSITION'])
        assert abs(delta-(positions[l%4]-base)[ids]).max()<.0002
        wts=weights[l%4][ids]
        w=np.zeros_like(wts)
        np.add.at(w,(np.arange(len(ids))[:,None],q['JOINTS_0'].astype(int)),q['WEIGHTS_0'])
        assert abs(w-wts).max()<1e-6,(l,abs(w-wts).max())
        assert abs(norm(q['NORMAL'],axis=1)-1).max()<.0001
    for anim in g.json['animations']:
        for c in anim['channels']:
            if c['target']['node'] in (8,37) and c['target']['path']=='rotation':
                allowed.add(anim['samplers'][c['sampler']]['output'])
    changed={g.json['accessors'][i]['bufferView'] for i in allowed}
    for i,b in enumerate(old.json['bufferViews']):
        if i in changed:continue
        pos=b.get('byteOffset',0)
        end=pos+b['byteLength']
        assert old.bin[pos:end]==g.bin[pos:end],i
    return geo

def face_pixels(path,l=0):
    ids,colour,points=head(path,level=l,aa=1,debug=True)
    pixels=np.zeros((*ids.shape,3))
    pixels[ids>=0]=colour
    r,g,b=pixels[270:318,161:280].transpose(2,0,1)
    y,x=np.where((r-g)/np.maximum(1,r)>.36)
    cheeks=np.where(pixels[222,105:345,0]>165)[0]+105
    m=np.zeros((*ids.shape,3))
    m[ids>=0]=points*1000

    # The peasant has exposed ears. Mask those, and use the pupil line of each front view.
    if path==pfem:cheeks=cheeks[cheeks>=124]
    eye=202 if path==pfem else 193
    chin=np.diff(m[320:370,222,1]).argmax()+320
    lips=np.ptp(x)+1
    width=np.ptp(cheeks)+1
    lower=y.max()+270
    return dict(width=lips/width,lower=(chin-lower)/(chin-eye),mouth_px=lips,cheeks_px=width,
                eye_y=eye,lip_y=lower,chin_y=chin)

def face_gate(v):
    return dict(chin_forward_mm=base[310,1]-v[310,1],jaw_rise_mm=v[340,2]-v[325,2],
                lower=(v[660,2]-v[325,2])/(v[361,2]-v[325,2]),profiles=shape(v))

def expansion(v):
    data={}
    for k,m in [('lids',np.isin(tags,['Eye','Lash','Brow','Iris'])),('lips',tags=='Lip'),
                ('nose',(tags=='Face')&(base[tri,2].min(1)>1495)&(base[tri,2].max(1)<1519)
                 &(abs(base[tri,0]).max(1)<21))]:
        def area(x):
            a,b,c=x[tri[m]].transpose(1,0,2)
            return norm(np.cross(b-a,c-a),axis=1)
        data[k]=np.percentile(np.sqrt(area(v)/area(base)),[0,5,50,95,100])
    return data

def motion():
    p,q=[np.load(cache/f'{tag}_joints.npy') for tag in ('old','new')]
    out={}
    for key,start,end in [('Attack',19,72),('Cast',38,74),('Walking',0,48),('Jog',0,42)]:
        a=spans[key][0]
        s=slice(a+start,a+end+1)
        error=norm(p[s]-q[s],axis=2).max()
        assert error<.0001
        out[key]=dict(first=start,last=end,max_joint_delta_mm=error)
    for k in ('Standing','Attack','Cast','Hit','Fidget','Death'):
        a,b=spans[k]
        for j in ([a] if k=='Death' else [a,b-1]):
            assert abs(q[j]-q[0]).max()<.01,(k,j,abs(q[j]-q[0]).max())
    return out

def main():
    assert sha(target)==sha(v4)==archive
    v=np.load(cache/'shape.npy')
    geo=parity()
    for g in geo:
        assert g['min_normal_dot']>0 and .85<=g['density_range'][0]<=g['density_range'][1]<=1.15
    assert geo[0]['triangles']<=12600
    data=dict(v4_sha256=archive,candidate_sha256=sha(new),lod=geo,unchanged=motion(),
              linear_stretch_min_p05_median_p95_max=expansion(v))
    ref=points[6]
    data['06']=dict(width=(ref['corner'][0]-ref['corner_R'][0])/324,lower=(707-638)/(707-452))
    data['pfem']=face_pixels(pfem)
    for tag,label,path,coords in [('v4','old',v4,base),('5a','new',new,v)]:
        levels=json.loads((folder/(label+'_contacts.json')).read_text())
        stats=[c for level in levels.values() for c in level.values()]
        contacts=dict(triangle_pairs=sum(sum(c['pairs'].values()) for c in stats),
                      lock_mm=[min(min(c['gap_min']) for c in stats),max(max(c['gap_max']) for c in stats)])
        assert len(levels)==4 and all(sum(c['samples'] for c in level.values())==713 for level in levels.values())
        data[tag]=dict(arms=arm_gate(label),chest=chest_gate(coords),face=face_gate(coords),contact=contacts,
                       front=[face_pixels(path,l) for l in range(3 if tag=='5a' else 1)])
    n=data['5a']
    assert not data['v4']['arms']['passed'] and n['arms']['passed']
    for front,bend in n['arms']['standing_front_bend_deg']:assert 5<=front<=10 and 10<=bend<=18
    assert contacts['triangle_pairs']==0 and contacts['lock_mm'][1]<=5
    assert all(n['chest'][i]['maximum_px']<=6 for i in ['3','4'])
    assert all(row['maximum_mm']<=3 for row in n['face']['profiles'].values())
    assert abs(n['face']['lower']-data['06']['lower'])<=.015
    for row in n['front']:
        assert .36<=row['width']<=.38
        assert all(abs(row[k]-data['06'][k])<=.015 for k in ['width','lower']),row
    assert (folder/'gait.txt').read_text().strip().endswith('PASSED')
    assert (folder/'winding.txt').read_text().strip().endswith('inverted closed parts: 0')
    (folder/'measurements.json').write_text(json.dumps(data,indent=2,default=lambda a:a.tolist())+'\n')
    print('Passed',sha(new),n['front'],contacts)

if __name__=='__main__':main()
