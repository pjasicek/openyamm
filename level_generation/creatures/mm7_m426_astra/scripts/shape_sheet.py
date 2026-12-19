from review import *
old=work/'s1b_scripts'
panels=[]
names=[]
for title,angle,centre,span,i,crop in [
    ('Collar',0,[0,0,1410],432,1,(324,140,700,516)),
    ('Hair',90,[0,22,1487],602,3,(287,29,795,537)),
    ('Hairline',0,[0,0,1664],246,6,(230,0,1024,794)),
    ('Chin and nose',-14,[0,-90,1580],182,6,(335,348,919,932)),
    ('Bodice',-44,[0,-63,1309],367,0,(259,258,575,574)),
    ('Hand',0,[480,-55,870],258,1,(797,677,1015,895)),
    ('Wand',28,[0,0,323],185,0,(125,114,148,137))]:
    for src,label in [(old,'1b'),(work,'2')]:
        with np.load(src/('wand.npz' if title=='Wand' else 'surface.npz')) as d:
            panels.append(draw(d['v'],d['tri'],d['normals'],d['tone'],camera(angle),centre,512,512,512/span)[0])
            names.append(title+'   /   '+label)
    if title=='Wand':
        ref=Image.open(P.parent/'mm7_m426/native/m426sa0.png').convert('RGB')
    else:ref=reference(i)[0]
    panels.append(ref.crop(crop).resize((512,512), Image.Resampling.NEAREST if title=='Wand' else Image.Resampling.LANCZOS))
    names.append(title+'   /   '+('m426sa0' if title=='Wand' else 'HD %02d'%i))
sheet('s2/shape',panels,3,names)
for angle in [-45,0,45,180]:
    panels.append(draw(V,T,N,tone,camera(angle),[0,0,1430],512,512,1.14)[0])
sheet('s2/collar',panels[-4:],2)
