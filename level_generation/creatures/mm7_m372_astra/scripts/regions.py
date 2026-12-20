"""One RGBA channel per native dye. Zero weights preserve the painted base."""
from review import *
from dyes import View,maps,byte
from texels import sample
tex=P/'textures'
tex.mkdir(exist_ok=True)
colours=np.array([(207,185,158),(38,161,142),(138,199,246),(238,143,69),(176,107,208)],np.uint8)
names=['Fixed','R    Gown','G    Veil and lining','B    Hair','A    Beads']
ids=np.zeros(len(T),np.uint8)
for i,labels in enumerate([['Bodice','Sleeve','Skirt','Seam','Hem','Underskirt'],
                            ['Roll','Veil','Veil inside','Lining'],['Hair'],['Bead','Necklace']],1):
    assert set(labels)<=set(tags)
    ids[np.isin(tags,labels)]=i
assert not ids[np.isin(tags,'Face Neck Skin Arm Hand Nail Gold Cord Stone Shoe Sole Brow'.split())].any()
board=Image.new('RGB',(1820,1280),'#19212c')
ink=ImageDraw.Draw(board)
def line(x,y,s,size=21):
    ink.text((x,y),s,font=ImageFont.truetype('DejaVuSans.ttf',size),fill='#e1ecf3')
line(34,24,'M372    /    Tint regions in Standing',30)
for j,label in enumerate(names):
    x=34+340*j
    ink.rectangle((x,95,x+31,126),fill=tuple(colours[j].tolist()))
    line(x+50,96,label)
# Show the final mask through the standing mesh, including its painted edges.
weights=maps("region_mask")
for column,angle in enumerate([0,180]):
    v=View(1490,2140,1.15,5000,[0,0,850],angle)
    channel=v.pixels(weights)/255
    rgb=np.full((2140,1490,3),[25,33,44],'u1')
    rgb[v.y,v.x]=byte(channel@colours[1:]+(1-channel.sum(1,keepdims=True))*colours[0])
    panel=Image.fromarray(rgb)
    if not column:
        face=panel.crop((557,62,933,408))
        board.paste(face.resize((430,396),Image.Resampling.LANCZOS),(1364,794))
    board.paste(panel.resize((650,934),Image.Resampling.LANCZOS),(column*650,196))
    line(34+column*650,172,'Front' if not angle else 'Back')
details={}
def mask(part):
    a=np.load(work/f'{part}_uv.npz')
    labels=ids[a['which']]
    size=1024 if part=='head' else 2048
    face,_,valid=sample(part,size)
    m=weights[part]
    main=labels[face]
    assert not m[valid&(main==0)&(a['tags'][face]!='Face')].any()
    assert not m[valid&(a['tags'][face]=='Face')][:,[0,1,3]].any()
    for i in [1,2,4]:
        region=valid&(main==i)
        if region.any():assert m[region,i-1].min()>230
    assert m.shape==(size,size,4) and m.sum(2).max()<=257
    assert np.array_equal((m>0).any((0,1)),[part=='body',True,part=='head',True])
    details[part]={name:int((labels==i).sum()) for i,name in enumerate(names)}
    y=175 if part=='body' else 470
    line(1308,y,part.capitalize()+f'     /     {size}²',20)
    line(1575,y+16,'Triangles',16)
    # Display all four stored channels, including the alpha channel, without transparency.
    preview=m[::2 if part=='body' else 1,::2 if part=='body' else 1].astype(np.float32)/255
    rgb=preview@colours[1:]+(1-preview.sum(2,keepdims=True))*colours[0]
    rgb[~valid[::size//1024,::size//1024]]=[36,46,57]
    image=Image.fromarray(np.uint8(np.clip(rgb,0,255)))
    board.paste(image.resize((242,242),Image.Resampling.LANCZOS),(1308,y+45))
    for j,key in enumerate(names):line(1575,y+55+40*j,key.split('    ')[-1]+'    '+str(details[part][key]),16)

for part in ['body','head']:mask(part)
line(34,1170,'Both bead rows change with the native palettes. Spacers, stone, skin, shoes and cord stay fixed.',19)
line(34,1210,'The cuff returns share the veil channel. The inside of the hem shares the gown channel.',19)
(out/'s3/regions.json').write_text(json.dumps(details,indent=2)+'\n')
board.save(out/'s3/regions.png')
