"""Studio comparisons at fixed orthographic scales, including the matching sword LOD."""
from runtime4 import *
import swatch as studio
from swatch import titled,sheet
from shutil import copyfile
from PIL import ImageDraw,ImageFont
steel=np.array(get_image(blade,blade.json['materials'][1]['pbrMetallicRoughness']['baseColorTexture']).convert('RGB'))
height=np.ptp(np.load(D/'Standing_actual.npy')[0,:,2])
def trials(level,count,role,k):
    folder=tex if level<2 else D/f'lod{level}'
    if studio.tex!=folder:
        studio.tex=folder
        studio.images.clear()
    if level:
        a=np.load(D/f'mesh{count}.npz')
        f,u,no=a['faces'],a['uv'],a['norm']
    else:f,u,no=t,uv,norm
    sel=f[:,0]>=0
    f=f[sel]
    body=np.load(D/f'{role}_actual.npy',mmap_mode='r')[k]
    r=data[role+'R'][k]
    rot=np.einsum('ij,ijkl->ikl',weights,r[idx])
    if level==3:body=body+np.einsum('ijk,ik->ij',rot,grip(level,f)-v)
    normal=unit(np.einsum('...ij,...j->...i',rot[f],no[sel]@C.T))
    pr=blade.json['meshes'][level]['primitives'][0]
    attr=pr['attributes']
    B=blade.accessor(pr['indices']).astype(int).reshape(-1,3)
    Q=r[-1]@axes[-1]
    sword=blade.accessor(attr['POSITION'])*1000@Q.T+data[role+'X'][k,-1]*1000
    if level==0:assert np.max(abs(sword-np.load(W/f'{role}_prop.npy',mmap_mode='r')[k]))<.01
    studio.v=np.vstack((body,sword))
    studio.t=np.vstack((f,B+len(body)))
    studio.n=np.concatenate((normal,blade.accessor(attr['NORMAL'])[B]@Q.T))
    studio.bd={'head':np.r_[head[sel].astype(int),np.full(len(B),2)]}
    studio.uv=np.vstack((u[sel],blade.accessor(attr['TEXCOORD_0'])[B]))
    studio.uv[:,:,1]=1-studio.uv[:,:,1]
    tri=studio.v[studio.t]
    studio.basis=np.linalg.pinv(studio.uv[:,1:]-studio.uv[:,:1])@(tri[:,1:]-tri[:,:1])
    return len(f),len(B),int((sel&face).sum())

def table(rows):
    im=Image.new('RGB',(max(r.width for r in rows),sum(r.height for r in rows)),(36,40,48))
    y=0
    for row in rows:
        im.paste(row,((im.width-row.width)//2,y))
        y+=row.height
    return im

def poses():
    for l in [2,3]:
        copyfile(tex/'m406_ramps.json',D/f'lod{l}/m406_ramps.json')
    for level,size in [(3,72),(2,180),(1,450)]:
        rows=[]
        for role,k,yaw,elev in [('Standing',0,0,0),('Attack',24,-42,10),('Attack',45,-50,13),
              ('Walking',10,-35,7),('Hit',19,14,9),('Death',40,-66,32),('Dead',0,0,68)]:
            seq=[]
            for j,count in enumerate(([0]+levels)[level-1:level]+targets[level]):
                l=level if j else level-1
                nt,ns,nf=trials(l,count,role,k)
                if j==0:
                    a,b=np.deg2rad([yaw,elev])
                    view=np.array([[np.cos(a),np.sin(a),0],[-np.sin(a)*np.sin(b),np.cos(a)*np.sin(b),np.cos(b)]])
                    proj=studio.v@view.T
                    center=(proj.min(0)+proj.max(0))/2@view
                    w,h=np.ceil(np.ptp(proj,axis=0)*size/height+14).astype(int)
                    w=max(w,104)
                img=studio.view('b',yaw,w,h,center,h*height/size,elev,aa=3 if size<450 else 2,prop=steel)
                seq.append(titled(img,f'{nt} + {ns}'))
            rows.append(titled(sheet(seq,4),f'{role}   {k}/60 s    ·    LOD {level-1}   /   LOD {level} trials    ·    {size} px'))
        table(rows).save(out/f'trial{level}.png')
        print('switch',size,flush=True)
    portraits=[]
    hands=[]
    for level,c in enumerate([0]+levels):
        nt,ns,nf=trials(level,c,'Standing',0)
        frames=[]
        for size in [450,300,180]:
            h=int(np.ceil(434*size/height))
            img=studio.view('b',0,h,h,(0,-160,1495),h*height/size,aa=4,prop=steel)
            frames.append(img)
        band=Image.new('RGB',(262,124),(53,60,71))
        x=6
        for img in frames:
            band.paste(img,(x,(124-img.height)//2))
            x+=img.width+6
        portraits.append(titled(band,f'LOD {level}    ·    {nf} face triangles'))
        hands.append(titled(studio.view('b',-18,303,290,studio.v[s['hands'][1]].mean(0),254,10,prop=steel),f'LOD {level}    ·    {nt} + {ns}'))
    band=sheet(portraits,4)
    table([titled(band,'Standing    ·    450 / 300 / 180 px    ·    actual size, then 2×'),
           band.resize((2*band.width,2*band.height),Image.Resampling.NEAREST)]).save(out/'faces.png')
    sheet(hands,4).save(out/'grip.png')

def compare():
    old=studio.v
    for name,entries in [
      ('plate', [(-22,(-158,-20,528),442,0,'Knee and greave'),(10,(-132,-49,165),420,0,'Sabatons'),
                (0,(0,0,770),578,0,'Front hem'),(180,(0,0,770),578,0,'Back hem')]),
      ('glove',[(a,old[s['hands'][j]].mean(0)+(0,0,31),318,e,label) for a,j,e,label in
              [(48,0,28,'Left'),(-48,1,28,'Right'),(-150,0,-12,'Left palm'),(150,1,-12,'Right palm')]])]:
        pairs=[]
        for yaw,center,extent,elev,label in entries:
            for folder,points,stage in [(tex.parent,old,'S3'),(tex,v,'S3b')]:
                studio.images.clear()
                studio.tex=folder
                studio.v=points
                w,h=(450,460) if name=='glove' else (482,486)
                pairs.append(titled(studio.view('b',yaw,w,h,center,extent,elev),f'{stage}   /   {label}'))
        sheet(pairs,4).save(out/f'{name}.png')
        print(name,flush=True)
    sheet([titled(studio.body(k,a),f'{title}   /   {palette}') for a in [0,180] for k,title,palette in
           zip('abc',['Swordsman','Guard','Adventurer'],[70,74,409])],3).save(out/'tiers.png')

if __name__=='__main__':
    if 'compare' in sys.argv:compare()
    else:poses()
