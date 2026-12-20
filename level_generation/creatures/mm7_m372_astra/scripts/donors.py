"""Source bodies only. Fixed party camera per strip and 61-sample motion_strength measurements."""
from company import Glb, Model, P, out, Image, ImageFont, ImageDraw, draw, camera, normals, np
from functools import lru_cache

src=P.parents[2]/'assets_source/worlds/mm9/models'
dest=out/'s2'
dest.mkdir(exist_ok=True)
groups=[
    ('Standing','s',['peasantf1 Standing','pfem Standing']),
    ('Walk2 / Walking','w',['peasantf1 Walking','ebora Walking']),
    ('Jog','w',['peasantf1 Running','ebora Running']),
    ('Hit','n',['peasantf1 Hit','nobleman Hit']),
    ('Fidget','f',['peasantf1 Fidget','peasantf1 Talk','peasantf1 Conv1','ebora Fidget2']),
    ('Death','d',['peasantf1 Death','ebora Death']),
    ('Dead','x',['peasantf1 Death','ebora Death'])]
width,height=170,210
n=8
left=205
font=ImageFont.truetype('DejaVuSans.ttf',15)
if __name__=='__main__':
    board=Image.new('RGB',(left+2*width*n+6,64+sum(1+len(rows) for _,_,rows in groups)*(height+4)),(25,30,37))
    pen=ImageDraw.Draw(board)
    title=ImageFont.truetype('DejaVuSans-Bold.ttf',18)
    font=ImageFont.truetype('DejaVuSans.ttf',15)
    pen.text((14,20),'MM7   /   M372',fill='#eece91',font=title)
    for j,angle in enumerate([0,-90]):
        pen.text((left+j*(width*n+6),20),('FRONT','SIDE')[j]+'     /     1.5 m eye height     /     eight samples',font=title)

@lru_cache(None)
def actor(key):
    path=P.parent/'mm6_pfem_astra/export/mm6_pfem_astra.glb' if key=='pfem' else src/f'mm9_{key}.glb'
    return Model(Glb(path))

def strength(m,who,clip,duration):
    # Same ranges, horizontal shoulder angle and peak wrist speed as pmn2's motion_strength.
    prefix='FHP ' if who=='peasantf1' else 'Bip01 '
    names=['Pelvis','Chest','UpperL','UpperR','HandL','HandR'] if who=='pfem' else [
        prefix+k for k in ('Pelvis','Spine2','L UpperArm','R UpperArm','L Hand','R Hand')]
    ids=[node.get('name') for node in m.glb.json['nodes']]
    indices=[ids.index(k) for k in names]
    t=np.linspace(0,duration,61)
    q=np.array([m.world(m.sample(clip,s))[indices,:3,3] for s in t])
    assert np.isfinite(q).all() and duration>0
    sh=q[:,2]-q[:,3]
    twist=np.degrees(np.ptp(np.unwrap(np.arctan2(sh[:,2],sh[:,0]))))
    speed=np.linalg.norm(np.diff(q[:,4:],axis=0),axis=2).max(0)/t[1]
    travel=[' / '.join(f'{a:.1f}' for a in v) for v in np.ptp(q[:,:2],axis=0)*100]
    return f'| {who} | {clip} | {duration:.3f} | {travel[0]} | {travel[1]} | {twist:.1f} | {speed[0]:.2f} / {speed[1]:.2f} |'

def pose(m,clip,t):
    vtx=[];tri=[]
    for v,t1 in m.skinned_positions(m.world(m.sample(clip,t))):
        tri.append(t1+sum(map(len,vtx)))
        vtx.append(v[:,[0,2,1]]*[1000,-1000,1000])
    v,t=np.vstack(vtx),np.vstack(tri)
    return v,t,normals(v,t),np.full(len(t),.4)

def render(frames,view):
    axes=camera(view)
    eye=np.array([0,0,1500])
    d=4000
    points=(np.vstack([a[0] for a in frames])-eye)@axes.T
    screen=points[:,:2]*d/(d-points[:,2,None])
    mid=.5*(screen.max(0)+screen.min(0))
    scale=min(.088,*((np.array([width,height])-15)/np.maximum(np.ptp(screen,0),1)))
    offset=mid*[-scale,scale]
    return [draw(*obj,axes,eye,width,height,scale,d,offset,2)[0] for obj in frames]

def sprite(key,angle):
    seq=sorted((P.parent/'mm7_m372/native').glob(f'm372{key}?{4 if angle==180 else 2 if angle else 0}.png'))
    images=[]
    if not seq:
        blank=Image.new('RGB',(width,height),(44,48,54))
        ImageDraw.Draw(blank).text((15,95),'Front only',font=font,fill='#c0b9a7')
        return [blank]*n
    for i in np.rint(np.linspace(0,len(seq)-1,n)).astype(int):
        path=seq[i]
        im=Image.open(path).convert('RGBA')
        im=im.crop(im.getbbox())
        im.thumbnail((width-4,height-22),Image.Resampling.NEAREST)
        frame=Image.new('RGB',(width,height),(44,48,54))
        frame.paste(im,((width-im.width)//2,height-im.height-3),im)
        ImageDraw.Draw(frame).text((6,1),path.stem,font=font,fill='#ead7b3')
        images.append(frame)
    return images

if __name__=='__main__':
    table=['| Source | Clip | s | Pelvis cm | Chest cm | Twist ° | Peak hand m/s L / R |',
           '|---|---|---:|---|---|---:|---:|']
    y=64
    for role,key,rows in groups:
        for entry in ['sprite',*rows]:
            native=entry=='sprite'
            if not native:
                who,clip=entry.split()
                m=actor(who)
                duration=m.clip_times(clip)[-1]
                held=role=='Dead'
                if not held:table.append(strength(m,who,clip,duration))
                times=np.full(n,duration) if held else np.linspace(0,duration,n,endpoint=clip not in ('Walking','Running','Standing'))
                frames=[pose(m,clip,t) for t in times]
            pen.text((14,y+64),role if native else who,font=title,fill='#efcc89' if native else 'white')
            pen.text((14,y+92),'Native' if native else clip+('   /   last' if held else f'   /   {duration:.2f} s'),font=font,fill='#bfc9d3')
            for j,angle in enumerate([0,-90]):
                pictures=sprite(key,angle) if native else render(frames,angle)
                assert len(pictures)==n
                for i,im in enumerate(pictures):board.paste(im,(left+(j*n+i)*width+j*6,y))
            y+=height+4
        print(role,flush=True)
    assert len(table)==16 and y==board.height
    board.save(dest/'donors.png')
    with Image.open(dest/'donors.png') as im:im.verify()
notes="""# M372 donor audition

Each source in `donors.png` performs on its own body. Front and side use the same eight times at a 1.5 m
eye height, 4 m away, with framing fixed for each strip. Native frames repeat when there are fewer than
eight. The sprite has one gait, so Jog shows the walk for reference. Fidget, Death and Dead have only
a front sprite. Both Dead rows hold the last sample of Death for one second with zero travel, twist or speed.

## Recommendations for the lead

| Role | Source | Reason |
|---|---|---|
| Standing | peasantf1 Standing | Quiet upright stance with free hands by the thighs. Pfem clasps hers. |
| Walk2 | peasantf1 Walking | The knee carries the skirt forward with no lateral pelvis drift. Ease 0.90 s to 1.00 s. Ebora walks on high heels. |
| Walking | Same as Walk2 | The native set supplies one civilian walk. There is no separate attack gesture to preserve. |
| Jog | ebora Running | Clear forward lean, high knee and push-off. Peasantf1 leans back. The heels and 7.3 cm lateral travel warrant a foot check on transfer. |
| Hit | nobleman Hit | The head goes back and both arms fly wide. Shorten to 0.875 s. Peasantf1 has the initial fold that this clip lacks. |
| Fidget | peasantf1 Conv1, mirrored | Both elbows bend and the gaze turns aside. Mirroring leads with the left. The hands open out and would need fitting to the hips. |
| Death | peasantf1 Death | Arms rise together, the body falls supine and settles in 1.867 s. Ebora tucks the legs and falls in 1.10 s. |
| Dead | peasantf1 Death, final sample | The arms stay spread and the legs straighten. The gown needs to settle over the legs before the hold. |

None of the four Fidgets puts both hands on the hips. Fidget reaches forward, Talk gestures with one hand,
and Fidget2 turns the shoulders through 92°. Conv1 is the closest arm action. No clips have been transferred.

## Native clip measurements

61 equally spaced samples including both endpoints. Travel is the peak-to-peak range of pelvis and
upper spine positions in glTF X / Y / Z order (lateral / vertical / depth), in cm. Twist is the range
of the unwrapped horizontal shoulder angle. Hand speeds are the largest successive wrist displacements
divided by elapsed time, in m/s. All values precede any proposed retiming.

"""
if __name__=='__main__':(dest/'strength.md').write_text(notes+'\n'.join(table)+'\n')
