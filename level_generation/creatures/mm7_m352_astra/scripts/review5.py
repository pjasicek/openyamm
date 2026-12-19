"""Refresh Astra's plates and turntable directly from the accepted export."""
import hashlib
import io
import subprocess
import sys
import plates
from plates import P, work, folder, looks, np, Image, ImageDraw, ImageFont, unit, render
from sheets import Glb, Model

path=P/'export/mm7_m352_astra.glb'
assert hashlib.sha256(path.read_bytes()).hexdigest()=='1706bb6aa5ecfa18fdcc068ccea3c0006a6eb6dadb282b74dd3cb644abae8896'
g=Glb(path)
doc=g.json
model=Model(g)
world=model.world(model.sample('Standing',0))
palette=world[model.joints]@model.inverse_binds
ext='KHR_materials_variants'
assert [v['name'] for v in doc['extensions'][ext]['variants']]==looks

def texture(ref,g=g):
    doc=g.json
    im=doc['images'][doc['textures'][ref['index']]['source']]
    v=doc['bufferViews'][im['bufferView']]
    i=v.get('byteOffset',0)
    return np.asarray(Image.open(io.BytesIO(g.bin[i:i+v['byteLength']])))

def xyz(a):
    return a[:,[0,2,1]]*[1,-1,1]

def level(index,g=g,palette=palette):
    doc=g.json
    standing,bind,images=[],[],[]
    offset=0
    for part,p in enumerate(doc['meshes'][index]['primitives']):
        a={key:g.accessor(k) for key,k in p['attributes'].items()}
        t=g.accessor(p['indices']).astype(int).reshape(-1,3)
        pos,n=a['POSITION'],a['NORMAL']
        blend=np.einsum('vk,vkij->vij',a['WEIGHTS_0'],palette[a['JOINTS_0'].astype(int)])
        def rotate(x):
            return np.einsum('vij,vj->vi',blend[:,:3,:3],x)
        for group,vectors,normals in ((bind,pos,n),(standing,rotate(pos)+blend[:,:3,3],unit(rotate(n)))):
            group.append((xyz(vectors)*1000,t+offset,xyz(normals)[t],a['TEXCOORD_0'][t],np.full(len(t),part)))
        offset+=len(pos)
        mat=doc['materials'][p['material']]
        ramps={looks[k]:doc['materials'][m['material']]['extras']['openyamm_region_ramps']
               for m in p['extensions'][ext]['mappings'] for k in m['variants']}
        assert set(ramps)==set(looks)
        images.append((texture(mat['pbrMetallicRoughness']['baseColorTexture'],g),
                       texture(mat['extras']['openyamm_region_mask'],g),ramps))
    def join(group):
        return tuple(np.concatenate(items) for items in zip(*group))
    posed=join(standing)
    if g is model.glb:assert len(posed[1])==[12000,4626,1900,1000][index]
    return posed,images,join(bind)

pose,plates.images,plates.mesh=level(0)
assert np.allclose(pose[0],np.vstack([xyz(v)*1000 for v,t in model.skinned_positions(world)]))
assert abs(pose[0][:,2].max()-1650)<4
if 'sheets' in sys.argv:
    plates.lineups(pose)
    plates.heads()
    plates.close(pose)
    plates.pairs()
    plates.lods([(pose,plates.images)]+[level(i)[:2] for i in doc['meshes'][0]['extras']['openyamm_lods']])

if 'turntable' in sys.argv:
    frames=work/'s5/frames'
    frames.mkdir(parents=True,exist_ok=True)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19)
    for j in range(150):
        angle=j*360/150
        view=render(pose,plates.images,angle,[0,0,825],1750,1050,2100,looks[0],ss=1)
        frame=Image.new('RGB',(1280,720),(51,59,68))
        frame.paste(view.resize((336,672),Image.Resampling.LANCZOS),(152,48))
        frame.paste(view.crop((205,0,845,672)),(640,48))
        draw=ImageDraw.Draw(frame)
        draw.rectangle((0,0,1279,47),fill=(32,36,41))
        draw.line((639,48,639,719),fill=(32,36,41),width=2)
        draw.text((24,12),'M352    /    Installed B    /    m352_aa',fill='white',font=font)
        draw.text((664,12),'Head and shoulders',fill='white',font=font)
        draw.text((1255,12),f'{angle:03.0f}°',fill='white',font=font,anchor='rt')
        frame.save(frames/f'{j:03}.png',compress_level=1)
        if j%30==0:print('Turntable',j,flush=True)
    subprocess.run(['ffmpeg','-nostdin','-v','error','-y','-framerate','30','-i',str(frames/'%03d.png'),
        '-frames:v','150','-c:v','libx264','-threads','3','-crf','16','-pix_fmt','yuv420p','-movflags','+faststart',
        str(frames/'Turntable.mp4')],check=True,timeout=140)
    (frames/'Turntable.mp4').replace(folder/'Turntable.mp4')
    for j in range(150):(frames/f'{j:03}.png').unlink()
