"""Paired review crops from the two isolated cooks and the source head maps."""
from pixels4c import *
from studio import render
import zipfile,io

def board(name,title,rows):
    margin=14
    width=max(sum(i.width+margin for _,i in row) for row in rows)+margin
    height=52+sum(max(i.height for _,i in row)+48 for row in rows)
    b=Image.new('RGB',(width,height),(26,30,34))
    pen=ImageDraw.Draw(b)
    pen.text((margin,12),title,font=ImageFont.truetype('DejaVuSans-Bold.ttf',22),fill='#f1e4ce')
    y=52
    for row in rows:
        x=margin
        for label,pic in row:
            pen.text((x,y),label,font=ImageFont.truetype('DejaVuSans.ttf',17),fill='#bcd7d0')
            b.paste(pic,(x,y+30))
            x+=pic.width+margin
        y+=max(i.height for _,i in row)+48
    b.save(proof/name)

def enlarge(rgb,scale):
    return Image.fromarray(rgb).resize(tuple(np.array(rgb.shape[1::-1])*scale),Image.Resampling.NEAREST)

def comparisons():
    capture=np.asarray(Image.open(out/'ingame/after_v2/01-close.png').convert('RGB'))
    def crop(rgb):
        return enlarge(rgb[603:749,1155:1211],6)
    cols=[('v2   /   game capture',crop(capture))]
    data={'capture_rgb':capture[699,1181].tolist()}
    title=['v2','Round 4c']
    for label,key in zip(title,['old','new']):
        scene=Scene(key,0)
        scene.pose('Standing',147)
        pic,tags=scene.render('tour',0)
        assert tags[699,1181]==3
        cols.append((label+'   /   desktop cook',crop(pic)))
        x,y,k,f,lod,color,coord,edge=scene.trace
        i,=np.flatnonzero((x==1181)&(y==699))
        data[key]=dict(x=1181,y=699,face=int(f[i]),part='cloak return',mip=float(lod[i]),
                       rgb=pic[699,1181].tolist(),unlit=color[i].tolist(),facing=float(edge[i]))
        print(key,data[key])
    assert data['new']['mip']<1 and data['old']['mip']>6
    (proof/'dot.json').write_text(json.dumps(data,indent=2)+'\n')
    board('cloak.png','Tier A    /    Front roll    /    6×    /    x 1155–1210, y 603–748',[cols])
    rows=[]
    for level in [3,2]:
        head=[]
        pair=[]
        for label,key,path in zip(title,['old','new'],[backup,job/'candidate.glb']):
            s=Scene(key,level)
            s.pose('Standing',147)
            rgb,_=s.render(2,0)
            pair.append((label+f'    /    LOD{level}    /    2 m',enlarge(rgb[115:227,748:852],5)))
            g=Glb(path)
            pr=g.json['meshes'][level]['primitives'][1]
            a,t,v=geometry(g,pr)
            texture=np.asarray(img(g,g.json['materials'][pr['material']]['pbrMetallicRoughness']['baseColorTexture']['index']))
            mesh=blender(a['POSITION']),t,blender(a['NORMAL'])[t],a['TEXCOORD_0'][t]
            head.append((label+'    /    source texels',render(texture,0,(0,-.045,1.52),.26,(600,540),mesh,aa=1)))
        rows.append(pair)
        board(f'head_lod{level}.png',f'LOD{level}    /    Forehead, eyes and mouth    /    Unfiltered',[head])
    board('hairline.png','Tier A    /    Desktop cook    /    5×    /    No anti-aliasing',rows)

def views():
    with zipfile.ZipFile(proof/'pixels.zip') as archive:
        rows=[]
        for clip,frame,d in [('Standing',0,2),('Walking',14,3),('Attack',42,5)]:
            row=[]
            for l in range(4):
                name=f'LOD{l}/{clip}_{frame:03d}_{d}m_+0.png'
                im=Image.open(io.BytesIO(archive.read(name)))
                row.append((f'LOD{l}    /    {clip}    /    {d} m',im.crop((618,100,982,776)) if d==2 else
                            im.crop((618,207,982,683)) if d==3 else im.crop((618,276,982,606))))
            rows.append(row)
        board('pixels.png','Tier A    /    Native pixel crops    /    Magenta world and back faces',rows)

if __name__=='__main__':
    comparisons()
    views()
