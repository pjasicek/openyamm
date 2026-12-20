"""Comparisons use the same camera and light for every tier and both sides of each A/B."""
from dyes import *

looks=json.loads((tex/'m372_ramps.json').read_text())['variants']
def look_maps(look):
    return {p:np.load(temp/f'{look}_{p}.npy',mmap_mode='r') for p in parts}

def label(img,x,y,title,size=20):
    ImageDraw.Draw(img).text((x,y),title,font=ImageFont.truetype('DejaVuSans.ttf',size),fill='#e8ede8')

def reduce(im,w,h):return im.resize((w,h),Image.Resampling.LANCZOS)
def enlarge(im,n):return im.resize((im.width*n,im.height*n),Image.Resampling.NEAREST)
def canvas(w,h):return Image.new('RGB',(w,h),'#18202b')

def full():
    board=canvas(6*428+24,3*923+88)
    label(board,24,21,'M372    /    Standing at 3 m',30)
    for row,(angle,name) in enumerate([(0,'Front'),(180,'Back'),(90,'Side')]):
        v=full_view(angle)
        for i,k in enumerate(looks):
            im=v.render(look_maps(k))
            x,y=16+i*428,81+row*923
            label(board,x,y,f'{k[-2:].upper()}    /    {373+i}    /    {name}')
            board.paste(reduce(im,420,870),(x,y+33))
    board.save(plates/'textured_looks.png')

def faces():
    board=canvas(3*754+20,2*694+86)
    label(board,20,20,'M372    /    1 m portraits and 70 px crops',29)
    label(board,1430,27,'The small crop is shown at actual size and at 4× nearest neighbour.',20)
    v=head_view()
    for i,k in enumerate(looks):
        im=v.render(look_maps(k))
        x,y=20+i%3*754,80+i//3*694
        label(board,x,y,f'{k[-2:].upper()}    /    Palette {373+i}')
        board.paste(im.crop((36,0,540,648)),(x,y+32))
        small=reduce(im.crop((80,45,496,605)),52,70)
        board.paste(small,(x+596,y+141))
        board.paste(enlarge(small,4),(x+518,y+237))
    board.save(plates/'face_looks.png')

def compare():
    board=canvas(1188,1408)
    sources=[load_raw(),look_maps('m372_aa')]
    for j,title in enumerate(['Raw Meshy    /    one downsample','Final    /    AA, palette 373']):
        x=12+j*588
        label(board,x,17,title,23)
        for i,v in enumerate([head_view(),chest_view()]):
            board.paste(v.render(sources[j]),(x,60+i*662))
    board.save(plates/'raw_vs_final.png')
    # Match the crop around the eyes, chin and bead frame, including the old close shot.
    master=reference(6)[0].crop((312,26,942,836))
    before=Image.open(out/'ingame/before_a/01-close.png').crop((1237,437,1293,509))
    current=head_view().render(sources[1]).crop((78,42,498,582))
    board=canvas(6*270+18,396)
    for i,(title,image) in enumerate([('Master 06',master),('Old game AA',before),('Painted AA',current)]):
        for j,h in enumerate([60,80]):
            x=16+(2*i+j)*270
            label(board,x,13,f'{title}   /   {h} px')
            small=reduce(image,round(h*7/9),h)
            large=enlarge(small,4)
            board.paste(large,(x+(254-large.width)//2,214-large.height//2))
    board.save(plates/'small_faces.png')

if __name__=='__main__':
    faces()
    compare()
    full()
