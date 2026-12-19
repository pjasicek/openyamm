"""Grade the body draw on the frozen UVs. Coordinates used for local repairs are bind mm."""
from raw_body import *
from texels import sample
from scipy import ndimage as nd
sys.path.insert(0,str(P.parents[2]/'tools'))
import material_classes_to_orm as classes,normal_map_convention
Y=rv.LUMA.astype('f')
regions=np.array(json.loads((out/'s3a/regions.json').read_text())['triangles'])[body['which']]
tags=body['tags']
cloth=np.isin(regions,['cloak outside','hood','cloak lining'])
def pixels(x):return Image.fromarray(np.clip(x+.5,0,255).astype('uint8'))
def sample_art(i,sx,sy):
    art=np.asarray(Image.open(next((P/'references_hd').glob(f'0{i}*'))).convert('RGB'),'f')
    return np.stack([nd.map_coordinates(a,[sy,sx],order=1) for a in art.transpose(2,0,1)],-1)
def scales(x,y,z,tag,draw):
    # The source has no hip scales under the arm and two rows of cut-off studs
    # at the waist. Reproject intact ranks at the same pitch around the torso.
    panel=np.isin(tag,['Panel','Panel back'])
    a=np.arctan2(x,-y)
    u=np.where(panel,x/16.8,a*21/np.pi)
    # Match the leading rows on either side of the panel junction.
    hip=(z<1050)&~panel
    blend=np.clip((1.33-abs(a))/.4,0,1)*hip
    u+=blend*(x/16.8-u)
    v=(1000-z)/27.5
    i,j=np.rint(u),np.rint(v)
    # Centre on the actual copper pin in each cell. The 02 camera only sees the cape.
    def patch(view,cols,rows,dx,dy):
        return sample_art(view,np.take(cols,i.astype(int)%len(cols))+(u-i)*dx,
                         np.take(rows,j.astype(int)%len(rows))+(v-j)*dy)
    art=patch(1,[502,517,531,487],[625,651],14.7,25.5)
    for right,src in [(True,patch(3,[429,443,458],[425,447],14.2,22.4)),
                      (False,patch(4,[563,578,592],[413,435],14,22))]:
        use=(~panel)&(np.abs(a)>.95)&((x>0)==right)
        art[use]=src[use]
    # Keep the low frequency variation of the draw, suppress the duplicate, much larger studs.
    # A rim glint at the bottom of the sampled cell reads as a second pin.
    falloff=np.clip((np.abs(v-j)-.31)/.15,0,1)*np.clip((art[:,1]-75)/60,0,1)
    art*=1-.48*falloff[:,None]
    tone=(art@Y)
    pin=np.clip((tone-88)/82,0,1)
    color=art*np.minimum(1,108/np.maximum(tone,1))[:,None]
    color*=np.array([1.04,.98,.89])
    color+=pin[:,None]*[9,-3,-1]
    color*=np.clip(1+(np.clip(draw,18,53)-35)[:,None]*.005,.9,1.1)
    return color
def albedo():
    face,pos,inside=sample('body',2048)
    raw=np.array(load('base_color').convert('RGB').resize((2048,2048),Image.Resampling.LANCZOS),'f')
    lum=raw@Y
    soft=nd.gaussian_filter(lum,7)
    high=lum-nd.gaussian_filter(lum,1)
    rgb=raw.copy()
    # Recover local colour from the same material where the draw left foreign paint.
    def repair(m,valid):
        bad=m&~valid
        if bad.any():
            p=nd.distance_transform_edt(~(m&valid&inside),return_distances=False,return_indices=True)
            rgb[bad]=raw[tuple(p[:,bad])]
    r,g,b=raw.transpose(2,0,1)
    def zone(*names):return np.isin(regions,names)[face]
    def group(*names):return np.isin(tags,names)[face]
    skin=zone('skin')
    repair(skin,(r>214)&(g>147)&(r>g+40)&(b>114)&(g>b+18))
    # Keep natural skin shading and creases, remove the contact shadows under the missing head.
    c=rgb[skin]
    x,y,z=pos[skin].T
    knee=np.exp(-((z-527)/52)**2)*np.clip(-y/55,0,1)
    knuckle=np.exp(-((z-865)/21)**2)*(abs(x)>300)
    nails=group('Nail')[skin].astype(float)
    blush=(knee+.83*knuckle)
    skin_y=c@Y
    gain=1+.64*np.tanh((skin_y-184)/20)*.076
    gain-=.047*knee+.014*knuckle
    gain+=.044*nails
    # Remove the ghost of hair and embossed scales from the open chest.
    chest=group('Skin')[skin]
    gain[chest]=1+.22*(gain[chest]-1)
    chroma=c/skin_y[:,None]
    chroma[chest]=.82*np.array([1.267,.925,.766])+.18*chroma[chest]
    rgb[skin]=(gain*169)[:,None]*(.73*np.array([1.323,.946,.663])+.27*chroma)
    rgb[skin]+=blush[:,None]*[6,-3,-1]+nails[:,None]*[1,-5,9]
    # The draw smooths over both finger joints. Localize the creases to the palmar halves.
    m=group('Hand')
    palm=pos[m]
    d=np.load(w/'motion.npz')
    joints={k:v*1000 for k,v in zip(d['names'],d['H'])}
    crease=np.zeros(len(palm))
    warmth=np.zeros(len(palm))
    for side in 'LR':
        for digit in ['Thumb','Index','Middle','Ring','Pinky']:
            j1,j2,j3=[joints[f'B_{side}_{digit}{k}'] for k in (1,2,3)]
            for start,end in [(j1,j2),(j2,j3)]:
                delta=palm-end
                longitudinal=delta@unit(end-start)
                distance=np.linalg.norm(delta,axis=1)
                ring=np.clip((13-distance)/5,0,1)
                back=np.clip((delta[:,0]*(1 if side=='L' else -1)+4)/8,0,1)
                crease=np.maximum(crease,ring*(1-back)*np.exp(-.5*(longitudinal/1.35)**2))
                warmth=np.maximum(warmth,ring*np.exp(-.5*(longitudinal/4.5)**2))
    rgb[m]+=warmth[:,None]*[4,-5,-3]-crease[:,None]*[19,23,17]
    leather=zone('red leather')
    repair(leather,(r>74)&(r<145)&(r>2.25*g)&(g<53)&(b<25))
    # A second set of painted studs lies next to the modelled ones on cuffs and belt.
    brass=(lum>86)&leather&inside
    halos=nd.distance_transform_edt(~brass)<8
    for part in ('Cuff','Belt','Bracer'):
        area=group(part)
        m=area&halos
        good=area&~halos&(r>87)&(r<131)&(g<46)&(b<18)&inside
        if good.any():
            p=nd.distance_transform_edt(~good,return_distances=False,return_indices=True)
            fixed=raw[tuple(p[:,m])]
            rgb[m]=fixed
    c=rgb[leather]
    rgb[leather]=c*[.99,1.09,.86]+[5,7,17]
    # Replace painted duplicate bosses and green cape spill in the belt behind the raised hardware.
    belt=group('Belt')
    x,y,z=pos[belt].T
    band=sample_art(1,476+5*np.sin(np.arctan2(x,-y)*5),530+(1072-z)*.27)
    band*=55/np.maximum(band@Y,1)[:,None]
    band=.48*band+.52*rgb[leather].mean(0)
    band_y=rgb[belt]@Y
    valid=np.clip(1-abs(band_y-55)/15,0,1)*np.clip((rgb[belt,0]-rgb[belt,1]-25)/22,0,1)
    valid*=1-nd.gaussian_filter(halos.astype('f'),3)[belt]
    rgb[belt]=rgb[belt]*valid[:,None]+band*(1-valid)[:,None]
    m=zone('scales')
    x,y,z=pos[m].T
    rgb[m]=scales(x,y,z,tags[face[m]],soft[m])
    # Recover the outlines softened by resampling the reference into the chart.
    residual=rgb-nd.gaussian_filter(rgb,(.91,.91,0))
    rgb[m]=np.clip(rgb[m]+np.clip(residual[m]*.55,-8,9),[8,4,3],[166,116,75])
    # Isolate the original black scroll from the light body of the armlet.
    metal=zone('gold','studs')
    x,y,z=pos[metal].T
    bright=np.clip((lum[metal]-42)/163,0,1)
    engraved=group('Armlet')[metal]&(abs(x)>130)
    bright=np.where(engraved,bright,.73+.27*bright)
    bright[group('Armlet')[metal]&(abs(x)<60)]=.14
    bright[group('Scroll')[metal]]=1.
    bright[group('Stud')[metal]]=.64
    bright[z>1340]=.89
    bright[(np.abs(x)>35)&(np.abs(x)<120)&(abs(z-1072)<26)]=.9
    relief=high[metal].copy()
    relief[~engraved]*=.19
    rgb[metal]=np.array([65,36,13])+bright[:,None]*[100,77,32]+np.clip(relief,-25,25)[:,None]*.27
    # Grade the original wool, retaining the nap and broad folds. Suppress the hot rim.
    m=cloth[face]
    repair(m,(g>r*1.35)&(g>49)&(g<121)&(b<85))
    for label in ('cloak outside','cloak lining','hood'):
        mask=zone(label)
        c=rgb[mask]
        l=c@Y
        med=np.median(l)
        value=1+.19*np.tanh((l-med)/(.215*med))
        value+=.025*np.tanh(high[mask]/5)
        value=np.clip(value,.73,1.18)
        # The return carries isolated specks near the sewn edge. The plain 02 wool fills the damaged band.
        if label!='cloak lining':
            x,y,z=pos[mask].T
            flecks=(np.abs(l-med)>med*.21)
            if flecks.any():
                patch=sample_art(2,512+np.clip(x[flecks]*.38,-110,110),650+(1100-z[flecks])*.32)
                value[flecks]=np.clip((patch@Y)/np.median(patch@Y),.91,1.10)
        value*= (62 if label=='cloak lining' else 88)/value.mean()
        rgb[mask]=c*(value/l)[:,None]
    sole=zone('sole')
    rgb[sole]*=np.clip(27/np.maximum(1,lum[sole]),.45,1.27)[:,None]
    # Preserve the measured contrast within each swatch.
    for mask,target in [(group('Boot'),56),(group('Bracer'),56),(group('Belt'),55),
                        (group('Cuff'),55),(group('Panel','Panel back'),42),(group('Bodice','Leather edge'),42),
                        (metal,103),(group('Leg'),169)]:
        rgb[mask]*=target/(rgb[mask&inside]@Y).mean()
    assert np.isfinite(rgb).all()
    result=pixels(gutter_fill.pad(rgb,inside))
    result.save(tex/'dru1_basecolor.png')
    rv.write_mask([m.astype(float)],tex/'dru1_region_mask.png',size=2048)
    for tag in np.unique(tags):
        q=rgb[(tags==tag)[face]&inside]
        print(tag,np.round(q.mean(0),1),np.round(np.percentile(q@Y,[5,50,95]),1))
def auxiliary():
    face,pos,inside=sample('body',1024)
    code=np.select([tags=='Nail',regions=='skin',np.isin(regions,['gold','studs'])],[4,1,9],8)[face].astype('uint8')
    covered=gutter_fill.coverage(gutter_fill.uv_triangles(w/'body.glb'),1024,1024)
    Image.fromarray(code*covered).save(tex/'dru1_material_classes.png')
    rough=np.asarray(load('roughness').convert('L').resize((1024,1024),Image.Resampling.LANCZOS),'f')/255
    spec=np.array([0]+[classes.TABLE[i][3] for i in range(1,12)])[code]
    roughness=classes.roughness_map(code,rough,1)
    fabric=cloth[face]
    roughness[fabric]=np.clip(roughness[fabric]+.09,.8,.86)
    roughness[code==9]=.45
    spec[code==9]=.63
    spec[fabric]=.12
    roughness[(regions=='red leather')[face]]=.66
    pixels(255*np.stack((spec,roughness,np.zeros_like(spec)),axis=-1)).save(tex/'dru1_orm.png')
    normal=load('normal').convert('RGB')
    correlation=normal_map_convention.measure(np.array(normal))
    print('raw normal',correlation)
    assert abs(correlation)>.15
    n=np.asarray(normal.resize((1024,1024),Image.Resampling.LANCZOS),'f')/127.5-1
    if correlation<0:n[:,:,1]*=-1
    scale=(regions=='scales')[face]
    n[:,:,:2]*=np.select([scale,code==1,code==9,fabric],[0,.09,.26,.11],.19)[:,:,None]
    n[np.isin(tags,['Belt','Cuff','Bracer'])[face],:2]*=.12
    n[:,:,2]=np.maximum(n[:,:,2],.6)
    # The old studs no longer coincide with the new leather rows.
    h=np.array(Image.open(tex/'dru1_basecolor.png').convert('L').resize((1024,1024)),'f')
    dy,dx=np.gradient(h)
    n[scale,:2]=np.clip(np.stack([-dx,dy],-1)[scale]*.008,-.32,.32)
    pixels(127.5+127.5*unit(n)).save(tex/'dru1_normal.png')
if __name__=='__main__':
    albedo()
    auxiliary()
