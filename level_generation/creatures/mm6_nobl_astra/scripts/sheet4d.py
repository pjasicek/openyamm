"""Front and three-quarter views from one fixed Standing camera, at the actual switch sizes."""
from surface4d import *
from sheets4c import original,posed,poses,render,view,background,ImageDraw,ImageFont

def closeups():
    g=Glb(folder/actor)
    doc=Image.new('RGB',(1696,2740),'#1e252e')
    draw=ImageDraw.Draw(doc)
    def label(x,y,s,size=18,fg='#edf4f9',anchor='lm'):
        draw.text((x,y),s,font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',size),fill=fg,anchor=anchor)
    label(22,31,'SWORDSMAN     /     STANDING     ·     0.00 s     /     4× NEAREST',21)
    y=65
    for level,pixels in [(1,450),(1,300),(2,180),(3,72)]:
        n=sum(len(g.accessor(p['indices']))//3 for p in g.json['meshes'][level]['primitives'])
        label(22,y+17,f'L{level}   {pixels} px',18)
        labels=['LOD0   11,950','4b   '+['','5,041','2,341','1,283'][level],f'4c   {counts[level-1]:,}',*[f'4d   {n:,}   {tier}' for tier in 'ABC']]
        for i,name in enumerate(labels):
            label(257+i*260,y+17,name,18,'#8de6ca' if i>=3 else '#edf4f9','mm')
        y+=40
        w,h=np.ceil(np.array([234,282])*pixels/1700).astype(int)
        for angle in [0,-35,35]:
            label(20,y+2*h,{0:'Front',-35:'−35°',35:'+35°'}[angle])
            for i,src in enumerate([base,base,prior,g,g,g]):
                body=original(level if i else 0,'Standing',0,max(0,i-3),src)
                im=background(view(body,angle,w,h,[0,-35,1571],1700*h/pixels,aa=4))
                doc.paste(im.resize((4*w,4*h),Image.Resampling.NEAREST),(257+i*260-2*w,y))
            y+=4*h+6
        y+=15
    assert y<=doc.height
    doc.crop((0,0,doc.width,y)).save(results/'faces.png')

def silhouettes():
    g=Glb(folder/actor)
    current=[0]+[sum(len(g.accessor(p['indices']))//3 for p in mesh['primitives']) for mesh in g.json['meshes'][1:4]]
    stats={}
    for level,pixels in [(1,450),(2,180),(3,72)]:
        changes=[]
        for pose in poses:
            a,b=[np.array(render(j,current[j],pose,pixels=pixels,folder=folder if j<3 else work))[:,:,3]>127
                 for j in [level-1,level]]
            changes.append(round(float((a^b).sum()/(a|b).sum()*100),4))
        stats[level]=changes
        print(level,changes,flush=True)
    (results/'poses.json').write_text(json.dumps(dict(poses=poses,outline_pct=stats),indent=2))
    assert all(max(stats[i])<limit for i,limit in enumerate([2,4,5],1))

if __name__=='__main__':
    if '--outline' in sys.argv:silhouettes()
    else:closeups()
