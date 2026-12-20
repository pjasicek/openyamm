"""One resample from the downloads. Grade in place, clone corresponding cloth over projection errors."""
import hashlib
from scipy import ndimage as nd
from scipy.sparse import coo_matrix,csgraph
from texels import sample
from paint_view import *
from gutter_fill import pad,coverage

SKIN_GAIN=1.18

def read_sources():
    jobs=json.loads((P/'creature_3d_progress.json').read_text())['meshy']['jobs']
    assert set(jobs)==set(parts)
    for part,size in parts.items():
        job=jobs[part]
        assert job['consumed_credits']==10 and len(job['downloads'])==6
        for key,item in job['downloads'].items():
            file=work/'meshy_raw'/part/Path(item['path']).name
            assert hashlib.sha256(file.read_bytes()).hexdigest()==item['sha256']
            if not key.startswith('texture_urls_0_'):continue
            kind=key.removeprefix('texture_urls_0_')
            src=Image.open(file).convert('RGB' if kind in ('normal','base_color') else 'L')
            if kind=='base_color':
                assert src.size==(4096,4096)
                kind='raw'
            src.resize((size,size),Image.Resampling.LANCZOS).save(temp/f'{part}_{kind}.png')

def patch(target,source,raw,rgb):
    # Mirror the largest clean square of the same cloth, preserving its actual texture scale.
    dist=nd.distance_transform_cdt(source,metric='chessboard')
    y,x=np.unravel_index(dist.argmax(),source.shape)
    d=dist[y,x]-1
    assert d>=6,d
    i,j=np.nonzero(target)
    src=y-d+abs(i%(4*d)-2*d),x-d+abs(j%(4*d)-2*d)
    rgb[i,j]=raw[src]
    return (i,j),src

def gem_normals(xyz,face,beads):
    tri=T[np.unique(face[beads])]
    a,b=tri.ravel(),np.roll(tri,1,1).ravel()
    graph=coo_matrix((np.ones(len(a)),(a,b)),shape=(len(V),len(V)))
    count,labels=csgraph.connected_components(graph,directed=False)
    centre=np.stack([nd.mean(col,labels,np.arange(count)) for col in V.T],1)
    return unit(xyz[beads]-centre[labels[T[face[beads],0]]])

def face_grade(rgb,xyz,tag,detail,mask):
    x,y,z=xyz.transpose(2,0,1)
    r,g,b=rgb.transpose(2,0,1).copy()
    # Follow the painted fringe onto the temples. Preserve the skin between individual wisps.
    hair=(tag=='Hair')
    edge=(tag=='Face')&(z>1540)&(abs(x)>54)&(y<4)
    strand=np.clip((143-g)/55,0,1)*np.clip((r-g)/20,0,1)
    # The fringe is painted across both sides of the mesh boundary.
    dyed=(hair|edge)&(r>g)&(g-b<46)
    mask[:,:,2]=dyed*strand
    rgb[hair&~dyed&(y<-10)&(z<1617)]*=[.82,.73,.85]
    # Resolve pooled hair/skin colour before applying the tier. A bright mixed texel
    # would otherwise map to the very top of the blonde ramp and leave a pale halo.
    blend=dyed&(z<1620)
    rgb[blend]*=1-.22*np.minimum(1,4*strand[blend,None]*(1-strand[blend,None]))
    jaw=(tag=='Face')&(z<1526)&(g>r-23)
    patch(jaw,(tag=='Face')&(z<1517)&(y<-50)&(r>g+36)&(g>117),rgb.copy(),rgb)
    # Gold spill from the band projected on the forehead.
    spill=(tag=='Face')&(z>1608)&(g-b>56)&(y<-32)
    rgb[spill]*=[.82,.70,1.04]
    face=(tag=='Face')|(tag=='Brow')
    rgb[face]*=[.904,.913,.914]
    rgb[hair]*=1-(1-mask[hair,2,None])*[.096,.087,.086]
    rgb[face]+=detail[face,None]*.46
    rose=np.exp(-((abs(x)-36)/16)**2-((z-1555)/12)**2)
    rgb[face]+=rose[face,None]*[7,-3,-1]
    # Dodge the broad orbital shadow without wiping out the crease and the painted lids.
    a=abs(x)
    front=face&(y<-41)&(z>1485)
    under=front&(z>1554)&(z<1580)&(a>6)&(a<53)
    feather=np.clip((a-6)/9,0,1)*np.clip((53-a)/10,0,1)
    fade=feather*np.clip((z-1554)/10,0,1)*np.clip((1579-z)/4.8,0,1)
    light=nd.gaussian_filter(rgb@LUMA.astype('f'),2.1)
    lift=np.clip(142-light[under],0,52)*fade[under]
    rgb[under]+=lift[:,None]*[1.04,.98,1.04]
    rgb[under]+=detail[under,None]*.21
    # Rose undertone, with the cheek left close to the accepted exposure.
    zone=np.exp(-((a-32)/24)**2-((z-1555)/19)**2)
    skin=(face|hair)&(y<-27)&(z>1480)&(z<1614)&(g>85)
    fair=np.clip((g[skin]-85)/46,0,1)*(1-.83*zone[skin])
    falloff=np.clip((-27-y[skin])/35,0,1)*np.clip((z[skin]-1480)/29,0,1)
    falloff*=np.clip((1614-z[skin])/4,0,1)*(1-mask[skin,2])
    rgb[skin]+=falloff[:,None]*(fair[:,None]*[10,9,16]+[0,-1,3])
    # Lift the outer bristles more strongly than the core of each painted arch.
    brow=front&(z>1591)&(z<1606)&(a>10)&(a<54)&(g<143)
    tail=np.clip((a[brow]-28)/22,0,1)
    soft=np.clip((g[brow]-39)/61,0,1)
    rgb[brow]+=(.13+tail*(.18+.41*soft))[:,None]*np.maximum(0,[193,145,132]-rgb[brow])
    lip=(tag=='Lip')
    rgb[lip]+=np.clip((111-g[lip,None])/76,0,1)*[-7,15,12]
    gloss=np.exp(-((z-1516)/1.6)**2-((abs(x)-6)/7)**2)
    rgb[lip]+=gloss[lip,None]*[53,33,32]*(2/3)+detail[lip,None]*.55
    rgb[tag=='Lash']*=[.44,.43,.48]
    rgb[tag=='Eye']+=np.clip(178-g[tag=='Eye'],0,90)[:,None]*.32
    iris=tag=='Iris'
    rgb[iris]+=np.clip((1586-z[iris])/6,0,1)[:,None]*[20,45,68]
    rgb[tag=='Limbus']*=.51
    rgb[tag=='Pupil']*=.54
    eyes=iris|(tag=='Pupil')|(tag=='Limbus')
    glint=np.exp(-((abs(x+1.9)-29.1)/1.15)**2-((z-1584.8)/1.18)**2)
    rgb[eyes]+=glint[eyes,None]*305
    # Match the circlet's warm upper edge and shadow to the gold waist cord.
    gold=(tag=='Gold')&(z>1608)&(z<1620)&(y<-11)
    rgb[gold&(g>=r)]=np.median(rgb[gold&(r>240)&(g>195)],axis=0)
    band=(tag=='Gold')&~gold
    rgb[band]*=[.55,.47,.42]
    rgb[gold]*=[.95,.77,.50]
    rgb[gold]*=(.62+.51*np.exp(-((z[gold]-1615)/1.15)**2))[:,None]
    rgb[gold]+=(183*np.exp(-((x[gold]+.88)/1.45)**2-((z[gold]-1614.3)/1.5)**2))[:,None]
    # The painted arches cross the brow mesh onto the forehead. Protect the strokes, feather at skin.
    temple=hair&(y<-27)&(z<1614)&(g>=143)&(r>g+30)
    skin=((face|temple|(tag=='Nostril'))&(mask[:,:,2]==0)).astype('f')
    arch=brow&(z>1591.6+.27*np.clip(a-13,0,15))
    skin[arch]=np.clip((g[arch]-108)/19,0,1)
    return skin

def grade(part,size):
    raw=np.asarray(Image.open(temp/f'{part}_raw.png'),np.float32)
    local,xyz,inside=sample(part,size)
    a=layout(part)
    face=a['which'][local]
    tag=tags[face]
    rgb=raw.copy()
    mask=np.zeros((size,size,4),'f')
    luma=raw@LUMA.astype('f')
    detail=luma-nd.gaussian_filter(luma,1)
    r,g,b=raw.transpose(2,0,1)
    green=g-np.maximum(r,b)
    # Opponent colour and brightness distinguish the green paint and its pale, low-chroma lining.
    gown=np.isin(tag,['Skirt','Bodice','Sleeve','Seam','Hem','Underskirt'])
    veil=np.isin(tag,['Roll','Lining','Veil','Veil inside'])
    bead=np.isin(tag,['Bead','Necklace'])
    good=(green>21)&(luma<74)
    pale=(green>3)&(green<32)&(luma>110)&(abs(r-b)<15)
    repairs=[]
    def clone(target,source):
        repairs.append(patch(target,source,raw,rgb))
    if part=='body':
        # The projection painted pale returns over the OUTSIDE of the lower bells.
        wrong=gown&~good
        wrong|=(tag=='Sleeve')&nd.binary_dilation(wrong,iterations=12)
        clone(wrong,inside&(tag=='Skirt')&good)
        grain=rgb@LUMA.astype('f')
        # Acutance at cloth scale. Limit the correction at seams and preserve the wide folds.
        fine=nd.gaussian_filter(grain,1)
        weave=fine-nd.gaussian_filter(grain,3.8)
        gain=.63*(grain-fine)+1.26*weave
        gain[tag=='Skirt']+=.63*weave[tag=='Skirt']
        rgb[gown]+=np.clip(gain[gown,None],-7,7)
        rgb[tag=='Skirt']*=1.027
        rgb[gown]*=[1.29,1.31,1.27]
        rgb[tag=='Underskirt']*=.80
        mask[:,:,0]=gown*(.977+.023*np.clip((rgb[:,:,1]-rgb[:,:,0]-19)/26,0,1))
        # Remove the second painted face from the inside of the hood.
        wrong=veil&~pale&((tag!='Lining')|(green>31)|(green<1)|(luma<79))
        clone(wrong,inside&(tag=='Veil')&pale)
        rgb[tag=='Veil inside']*=.80
        skin=np.isin(tag,['Neck','Skin','Arm','Hand','Nail'])
        flesh=(r>174)&(r-g>36)&(g-b<44)
        flesh&=(tag!='Neck')|(r>219)
        clone(skin&~flesh,inside&(tag=='Hand')&flesh)
        rgb[skin]*=[.78,.815,.783]
        rgb[tag=='Nail']+=[8,2,1]
        cord=(tag=='Cord')|(tag=='Gold')
        metal=(r>179)&(g>113)&(b<137)
        clone(cord&~metal,inside&metal&cord)
        rgb[cord]*=[.93,.84,.72]
        jewel=tag=='Stone'
        x,y,z=xyz[jewel].T
        spark=np.exp(-((x+106)/2.8)**2-((z-1147)/3.2)**2)
        rgb[jewel]*=(.54+.43*np.exp(-((z-1132)/8)**2))[:,None]
        rgb[jewel]+=spark[:,None]*[181,215,242]
    else:
        skin=face_grade(rgb,xyz,tag,detail,mask)
        # Bead reflections projected onto the narrow fabric roll.
        clone(veil&~pale,inside&pale)
    veil_y=rgb@LUMA.astype('f')
    rgb[veil]+=np.clip((veil_y-nd.gaussian_filter(veil_y,1))[veil,None],-10,10)*.65
    mask[:,:,1]=veil*(.97+.03*np.clip((luma-80)/58,0,1))
    # Keep the new bead paint. Correct spill using its own midtone, dodge the spherical catchlight.
    valid=bead&inside&(green>23)&(luma<100)
    centre=np.median(raw[valid],axis=0)
    rgb[bead&~valid]=centre+np.clip(detail[bead&~valid,None],-5,5)
    n=gem_normals(xyz,face,bead)
    h=np.maximum(0,n@unit(np.array([-.31,-.85,.43])))
    rgb[bead]*=((.56+.64*h**3)*77/(centre@LUMA))[:,None]
    rgb[bead]+=(74*h**36+82*h**154)[:,None]
    mask[:,:,3]=bead*(.956+.044*np.clip(green/36,0,1))
    # Fill from actual chart centres first, then use the house conservative coverage for every map.
    covered=coverage(uv[a['which']],size,size)
    near=tuple(nd.distance_transform_edt(~inside,return_distances=False,return_indices=True))
    # Use one multiplier on all channels before gutter fill and all distance bakes.
    base=byte(rgb)
    lift=skin>0
    assert lift.any() and not mask[lift].any()
    pixels=base[lift]
    gain=np.minimum(1+(SKIN_GAIN-1)*skin[lift],255/np.maximum(pixels.max(1),1))
    base[lift]=byte(pixels*gain[:,None])
    images={'base_color':base,'region_mask':byte(mask*255)}
    for k in ['normal','metallic','roughness']:
        channel=np.array(Image.open(temp/f'{part}_{k}.png'))
        for dst,src in repairs:channel[dst]=channel[src]
        if k=='normal':
            channel=byte(127.5+127.5*unit(channel.astype(float)-127.5))
        elif k=='metallic':
            channel[~np.isin(tag,['Gold','Cord'])]=0
        images[k]=channel
    assert images['region_mask'].sum(2).max()<=255
    for k,image in images.items():
        filled=pad(image[near],covered)
        assert np.array_equal(filled[inside],image[inside])
        Image.fromarray(filled).save(tex/f'm372_{part}_{k}.png',compress_level=3)
    print(part,centre,'beads',int(inside.sum()),'covered texels',flush=True)

if __name__=='__main__':
    if len(sys.argv)==1:read_sources()
    for part in sys.argv[1:] or parts:
        grade(part,parts[part])
