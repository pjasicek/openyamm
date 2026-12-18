from clay import *
import sys
roles=['Standing','Walking','Running','Fidget','Attack','Hit','Death','Dead']
def strip(role,preview=False):
    data=np.load(P/f'work/{role}.npy')
    w,h=(210,309) if preview else (306,502)
    if role in ('Death','Dead'): w,h=(284,255) if preview else (382,364)
    if role=='Dead': h=h//2
    frames=np.rint(np.linspace(0,len(data)-1,6,endpoint=role not in roles[:3])).astype(int)
    if role=='Attack': frames=np.array([0,12,22,30,44,68])
    if role=='Death': frames=np.array([0,24,44,58,70,112])
    sheet=Image.new('RGB',(6*w,h*2+32),'#22262c')
    for row,angle in enumerate([0,90]):
        for i,j in enumerate(frames):
            center=(0,.43,.68) if role=='Death' else (0,.49,.06) if role=='Dead' else (0,0,.81)
            im,_=render(data[j],angle,w,h,center=center,span=2.28 if role=='Death' else 1.23 if role=='Dead' else 1.93)
            sheet.paste(im,(i*w,32+row*h))
            draw=ImageDraw.Draw(sheet)
            draw.text((i*w+8,8),f'{role}   {j/2:g} f    {j/60:.3f} s',fill='#e8ddc6')
            draw.line((i*w,32,i*w,h*2+32),fill='#242831')
            draw.line((i*w,32+h,i*w+w,h+32),fill='#242831')
    sheet.save((P/'work' if preview else folder)/(role+'.png'))
def details():
    # Clasp and outside of the raised sleeve are difficult to judge on the small contact strips.
    q=np.load(P/'work/Standing.npy')[0]
    # Compare the clasp from the matching three-quarter angle.
    master=Image.open(P/'references_hd/05_hero_native_pose.png').convert('RGBA')
    w,h=master.size
    target=Image.new('RGB',(w*2,h),'#2e333b')
    target.paste(master,(0,0),master)
    im,_=render(q,-40,w,h,center=(0,0,.83),eye=.88,distance=8,span=1.75)
    target.paste(im,(w,0))
    target.save(folder/'Standing_05.png')
    sheet=Image.new('RGB',(1740,570))
    for j,a in enumerate((0,-44,90)):
        im,_=render(q,a,580,570,center=(0,-.214,.909),span=.363,eye=1.04,distance=1.8)
        sheet.paste(im,(j*580,0))
    sheet.save(folder/'Clasp.png')
    for j,(role,f,angle) in enumerate([('Fidget',30,136),('Attack',15,214),('Hit',9,161)]):
        q=np.load(P/f'work/{role}.npy')[2*f]
        im,_=render(q,angle,580,570,center=(0,-.063,1.203),span=.885)
        sheet.paste(im,(j*580,0))
    sheet.save(folder/'Sleeves.png')

def turntable():
    q=np.load(P/'work/Standing.npy')
    images=[]
    for i in range(60):
        p=q[round(2.5*i)]
        im,_=render(p,i*6,384,544)
        images.append(im)
    images[0].save(folder/'Standing_turntable.webp',lossless=True,save_all=True,append_images=images[1:],
                   loop=0,duration=[42,42,41]*20)
    # Inspect the actual encoded turn, including timing.
    animation=Image.open(folder/'Standing_turntable.webp')
    assert animation.n_frames==60
    total=0
    for i,im in enumerate(images):
        animation.seek(i)
        assert animation.convert('RGB').tobytes()==im.tobytes()
        total+=animation.info['duration']
    assert total==2500
    # Inspection pages preserve each frame at the native resolution.
    for j in range(5):
        page=Image.new('RGB',(1536,1632))
        for i,im in enumerate(images[12*j:12*j+12]): page.paste(im,(384*(i%4),544*(i//4)))
        page.save(P/f'work/turn{j}.png')

if __name__=='__main__':
    for role in sys.argv[1:] or roles: strip(role,len(sys.argv)>1)
    if len(sys.argv)==1:
        details()
        turntable()
