"""Filter actual OYTEX mips on the desktop GPU at the requested body heights."""
import os
from bake5e import *

def init():
    os.environ.update(EGL_PLATFORM='surfaceless',MESA_SHADER_CACHE_DISABLE='true',__GL_SHADER_DISK_CACHE='0')
    gpu=C.CDLL(str(stage/'far.so'))
    gpu.setup.restype=C.c_char_p
    return gpu,gpu.setup().decode()

gpu,renderer=init()
def path_for(key):return stage/key/'cooked/worlds/mm6/models/mm6_dru1.glb'

@lru_cache(None)
def upload(path):
    stream=path.read_bytes()
    h=struct.unpack_from('<8s14Q',stream)
    assert h[:2]==(b'OYTEX001',3) and h[2] in (1,3) and len(stream)==120+h[11]
    blocks=C.create_string_buffer(h[9])
    assert C.CDLL('libzstd.so.1').ZSTD_decompress(blocks,h[9],stream[120:],h[11])==h[9]
    return gpu.upload(h[2],*h[5:8],blocks,h[9])

def dyed(base,mask,ramps):
    # Only the surrounding clothes use the dye ramps. The head always uses the original BC blocks.
    levels,masks=decode(base),decode(mask)
    out=[]
    for i,level in enumerate(levels):
        size=level.shape[:2]
        j=max(0,i+round(np.log2(len(masks[0])/len(levels[0]))))
        layer=masks[min(j,len(masks)-1)]
        if layer.shape[:2]!=size:layer=np.array(Image.fromarray(layer).resize(size[::-1],Image.Resampling.BILINEAR))
        out.append(np.rint(ramp(level,layer,ramps)).astype('B').tobytes())
    pixels=b''.join(out)
    return gpu.upload(0,*levels[0].shape[1::-1],len(levels),pixels,len(pixels))

@lru_cache(None)
def model(key,l):
    path=path_for(key)
    g=Glb(path)
    m=Model(g)
    skin=m.world(m.sample('Standing',0))[m.joints]@m.inverse_binds
    parts=[]
    for k in range(len(g.json['meshes'][l]['primitives'])):
        pr,a,t=raw(g,l,k)
        b=np.einsum('vk,vkij->vij',a['WEIGHTS_0'],skin[a['JOINTS_0'].astype(int)])[:,:3]
        pos=blender(np.einsum('vij,vj->vi',b,np.c_[a['POSITION'],np.ones(len(b))]))*1000
        n=unit(blender(np.einsum('vij,vj->vi',b[:,:,:3],a['NORMAL'])))
        rest=blender(a['POSITION'])*1000
        tag=np.ones(t.shape)
        if key=='v6' and l==0 and k==1:
            # Identify the visible skin on the reference, independently of any candidate.
            _,a0,t0=raw(Glb(v6),0,1)
            ids=np.load(bs/'level0.npz')['head']
            distance,i=cKDTree(a0['POSITION'][t0].mean(1)).query(a['POSITION'][t].mean(1))
            assert distance.max()<1.e-6
            tag[(ids[i]>=offset).any(1)]=2
        if key=='new' and k==1:tag[(a['TEXCOORD_0'][t][:,:,0]<.5).all(1)]=2
        data=np.ascontiguousarray(np.dstack([np.c_[pos,n,a['TEXCOORD_0'],rest][t],tag]),'f')
        def texture(i):return path.parent/g.json['images'][g.json['textures'][i]['source']]['uri']
        mat=g.json['materials'][pr['material']]
        extra=mat.get('extras',{})
        base,_,normal=material_maps(g,pr)
        rgb=texture(base)
        if 'openyamm_region_mask' in extra:
            colour=dyed(rgb,texture(extra['openyamm_region_mask']['index']),extra['openyamm_region_ramps'])
        else:colour=upload(rgb)
        parts.append((data,colour,upload(texture(normal)),mat['normalTexture'].get('scale',1.)))
    return parts

def view(key,l,angle,height,dx=0.,dy=0.,aa=1):
    side=2*int(np.ceil(.158*height+3))
    parts=model(key,l)
    h=1685.608 if key!='pfem' else np.ptp(np.concatenate([p[0][:,:,2].ravel() for p in parts]))
    scale=2*height/(h*side)
    a=np.radians(angle)
    params=np.array([scale,scale,dx*2/side,-(1495 if key!='pfem' else 1480)*scale+dy*2/side,np.cos(a),np.sin(a)],'f')
    size=side*aa
    gpu.frame(size,C.c_void_p(params.ctypes.data))
    for data,c,n,s in parts:gpu.part(data.shape[0]*3,C.c_void_p(data.ctypes.data),c,n,C.c_float(s))
    def read(index):
        result=np.empty((size,size,4),'f')
        gpu.pixels(size,index,C.c_void_p(result.ctypes.data))
        return result[::-1]
    colour,rest=read(0),read(1)
    rgb=colour[:,:,:3].copy()
    rgb[rest[:,:,3]==0]=linear(np.array(background)/255)
    rgb=rgb.reshape(side,aa,side,aa,3).mean((1,3))
    return srgb(rgb)*255,rest,colour[:,:,3]

def compare(height,angle):
    l=2 if height>=80 else 3
    levels=[]
    errors=[]
    areas=[]
    patches=[]
    for dx,dy in np.ndindex(5,5):
        def pic(key,level=l,aa=1):return view(key,level,angle,height,(dx-2)/5,(dy-2)/5,aa)
        ref,rest,_=pic('v6',0,7)
        new,xyz,mip=pic('new')
        levels.extend(mip[xyz[:,:,3]>1.5].tolist())
        frames=np.stack([ref,pic('v5')[0],pic('v6')[0],new,pic('v6',1)[0]])
        # Coverage and contrast windows both follow the visible reference surface.
        mask=(rest[:,:,3]>1.5)&(rest[:,:,2]>1445)&(rest[:,:,1]<-27)
        area=mask.reshape(len(new),7,len(new),7).mean((1,3))
        diff=np.concatenate([frames[1:]-ref,(new-frames[4])[None]])
        errors.append((abs(diff)*area[None,:,:,None]).mean(3).sum((1,2)))
        areas.append(area.sum())
        x,y,z,k=rest[3::7,3::7].transpose(2,0,1)
        weight=np.exp(-.5*((abs(x)-28)/8)**2)*(k>1.5)*(y<-40)
        luma=frames@[.2126,.7152,.0722]
        for centre in (1550,1515):
            kernel=weight*np.exp(-.5*((z-centre)/8)**2)
            patches.append(np.r_[kernel.sum(),(luma*kernel).sum((1,2))])
        if dx==dy==2:
            pics=[frames[j] for j in (1,2,3,4,0)]+[pic('pfem')[0]]
            centre_mae=errors[-1]/areas[-1]
    eye,cheek=np.sum(np.array(patches).reshape(25,2,-1),0)
    assert eye[0]>0 and cheek[0]>0 and min(areas)>0
    contrast=cheek[1:]/cheek[0]-eye[1:]/eye[0]
    mae=np.sum(errors,0)/sum(areas)
    ratio=contrast[3]/contrast[0]
    labels=['v5','v6','5e','LOD1','5e_vs_LOD1']
    row=dict(height_px=height,yaw_deg=angle,lod=l,mae=dict(zip(labels,mae)),
             centre_mae=dict(zip(labels,centre_mae)),contrast=dict(zip(['LOD0',*labels[:4]],contrast)),
             retained=ratio,eye_weight_px=eye[0],cheek_weight_px=cheek[0],face_px_per_phase=np.mean(areas),
             face_mip_min_median_max=np.percentile(levels,[0,50,100]).tolist())
    print(height,angle,'MAE',mae.round(2),'centre',centre_mae.round(2),'retained',round(ratio,3),flush=True)
    assert mae[2]<min(mae[:2]) and centre_mae[2]<min(centre_mae[:2])
    assert contrast[0]>0 and ratio>=.7
    return row,pics

def sheet(rows,zoom,name):
    wide=zoom==6
    left,cell,band,font=(170,436,76,30) if wide else (80,84,38,12)
    total=sum(band*(row['yaw_deg']==0)+len(pics[0])*zoom+8 for row,pics in rows)
    panel=Image.new('RGB',(left+6*cell,total),(22,28,36))
    y=0
    for row,pics in rows:
        a=row['yaw_deg']
        if a==0:
            l=row['lod']
            text(panel,(8,y+5),str(row['height_px'])+' px',font,'white')
            text(panel,(8,y+band//2),'LOD'+str(l),font-2,'#9dacbf')
            for j,label in enumerate(['v5','v6','5e','LOD1','LOD0 ↓','pfem']):
                colour='#8be4c2' if j==2 else '#dde6f2'
                text(panel,(left+j*cell+cell//2-len(label)*font//3,y+band//4),label,font,colour)
            y+=band
        width=len(pics[0])*zoom
        text(panel,(10,y+width//2-font//2),f'{a}°',font,'#bccddd')
        for j,im in enumerate(pics):
            pic=Image.fromarray(np.rint(im).clip(0,255).astype('B'))
            panel.paste(pic.resize((width,width),Image.Resampling.NEAREST),
                        (left+j*cell+(cell-width)//2,y+4))
        y+=width+8
    assert y==total
    panel.save(review/name)

if __name__=='__main__':
    receipt=json.loads((review/'identity.json').read_text())
    for key,source in [('v6',v6),('v5',v5),('new',result)]:
        assert sha(stage/key/'source/worlds/mm6/models/mm6_dru1.glb')==sha(source)
    assert receipt['candidate']==sha(result) and receipt['v6']==sha(v6)
    rows=[compare(h,a) for h in (200,140,80,60,40) for a in (0,-40,40,90)]
    report=dict(renderer=renderer,candidate=sha(result),phases=25,reference_supersampling=7,
                units='sRGB code values, 0 to 255',views=[r for r,_ in rows])
    (review/'measurements.json').write_text(json.dumps(report,indent=2,allow_nan=False)+'\n')
    sheet(rows,1,'far.png')
    sheet(rows,6,'far_enlarged.png')
