"""Aligned 06–10 portraits, guide overlays and clay at the shoulder."""
from frozen import *
from regions import rgb
colors=np.array([rgb[k] for k in G],np.float32)
folder=out/'s3b'
grid=np.load(w/'loft.npz')['grids']
pal=['#ff7658','#ffa729','#ffe270','#8ce48b','#54ded8','#649bff','#dc92e4']
pairs=[]
guides=[]
front=[]
for i in range(6,11):
    ref=Image.open(next((P/'references_hd').glob(f'{i:02}*.png'))).convert('RGBA')
    art=Image.new('RGB',ref.size,(135,145,159))
    art.paste(ref,mask=ref.getchannel('A'))
    a,scale,cx,cy,limit=bust[i]
    el=np.radians({7:7,8:-9.65,10:2.505}.get(i,0))
    a=np.radians(a)
    q,b=camera(V,[np.sin(a)*np.cos(el),-np.cos(a)*np.cos(el),np.sin(el)],(0,0,1.686),dist={8:36.5,10:4.765}.get(i))
    if i in (8,10):
        roll=np.radians(.345 if i==8 else -1.565)
        matrix=np.array([[np.cos(roll),np.sin(roll),0],[-np.sin(roll),np.cos(roll),0],[0,0,1]])
        q,b=q@matrix,matrix.T@b
    clay,_,p=paint(q,b,scale*1000,cx,cy,*ref.size,aa=2,grey=np.full(len(G),.42))
    pairs.extend((art,clay))
    if i==6:
        front.append(art.crop((153,60,1103,760)))
        look=Image.open(folder/'hair_look.png')
        front.append(look.crop((44,60,424,340)).resize((950,700),Image.Resampling.LANCZOS))
        front.append(clay.crop((153,60,1103,760)))
        mosaic(front,3,'s3b/hairfront')
    if i in (6,8,10):
        for pic in (art.copy(),clay.copy()):
            draw=ImageDraw.Draw(pic)
            for ix in (grid if i==6 else [grid[int(i==10)]]):
                for path,c in zip(ix.T[::2],pal):
                    coords=[tuple(x) for x in p[path,:2]]
                    draw.line(coords,c,4,joint='curve')
                    for x,y in coords[::15]:draw.ellipse((x-5,y-5,x+5,y+5),c)
            guides.append(pic.crop((110,40,1140,840)))
mosaic(pairs,2,'s3b/head_pairs')
mosaic(guides,2,'s3b/hair_guides')
mosaic([view(a,(0,0,1.44),.55,(680,680),grey=np.full(len(G),.42)) for a in (0,25,45)],3,'s3b/clay')
mosaic([view(a,(0,0,1.46),.52,(580,600),colors=colors,grey=np.full(len(G),.42)) for a in (0,25,80,180,-80,-25)],3,'s3b/busts')
mosaic([view(a,(0,-.02,1.542),dist*.379,(572,520),dist=dist) for dist in (1,1.5) for a in [-25,0,25]],3,'s3b/close')
