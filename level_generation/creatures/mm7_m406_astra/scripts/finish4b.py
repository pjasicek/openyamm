"""Polished armour on the approved S4 surfaces. Distances in bind millimetres."""
import json
import shutil
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image
from paint import P, work, sample, gutter_fill, parts
from finish4 import energy
from spread4b import charts,smooth,steel_names,Y
from numpy import exp, sin, cos

src = P/'textures/s4'
dst = P/'textures/s4b'
out = P/'review/s4b'
stage = work/'s4b'

def boundary(triangles, points):
    # Physical edges between plate and other materials. Do not mark the UV cuts.
    verts, f = np.unique(triangles.reshape(-1, 3), axis=0, return_inverse=True)
    f = f.reshape(-1, 3)
    pairs = np.stack((f, np.roll(f, 1, 1)), 2).reshape(-1, 2)
    edges, n = np.unique(np.sort(pairs, axis=1), axis=0, return_counts=True)
    edge = verts[edges[n == 1]]
    a = np.linspace(0, 1, 100)[None,:,None]
    rail = edge[:,0,None]*(1-a)+edge[:,1,None]*a
    return cKDTree(rail.reshape(-1,3)).query(points)[0]

def bell(x, width):
    return exp(-(x/width)**2)

def polish(p, tags, edge, paint):
    x, y, z = p.T
    u = abs(x)
    w = u-np.interp(z, [0,95,180,300,380,460,520,600,740,900], [180,172,168,157,153,142,137,124,105,85])
    arm = (u>250)&(z>500)
    foot = z < 115
    along = .42*(u-397)-.116*(y-55)-.90*(z-850)
    wrist = arm & np.where(x>0,along > -10,u>505)
    # Light rolls across the longitudinal ridge, fading and returning around the calf.
    d = w+5*sin(z*.039)+.075*y
    s = 31*bell(d+3,23)-21*bell(d-37,20)+15*bell(d+61,24)
    s += 15*sin(.041*z+.021*w)+11*cos(.045*y+.034*z+.018*w)
    s -= 27*bell(z-470,32)+21*bell(z-560,34)+18*bell(z-350,11)
    s += 47*bell(d+6,4.3)*bell(z-380,400)
    s -= 44*bell(d-1.6,2.1)*bell(z-380,400)
    # Carry light up the outer calf, above the ankle taper.
    s += 34*bell(z-283,48)+16*bell(z-238,76)*bell(w-39,27)
    s -= 8*bell(z-169,35)
    s += (tags=='Rim')*(16+14*cos(.052*w))
    # Forearm roll bends into the flared wrist. The last scale is much smaller than the cuff.
    a = .906*(u-397)+.423*(z-850)
    b = y-55+.116*along
    phase = np.arctan2(b, a)
    s[arm] = (16*cos(3*phase+.3*sin(along*.048))+9*sin(phase*5-.018*along)
              +12*cos(.052*along+.026*y)+6*sin(.08*a+.011*z)
              +30*bell(a-14,4)-24*bell(a-21,3))[arm]
    s[wrist] = (22*cos(.112*a+.036*along)+24*sin(.079*along+.039*b)
                +18*cos(.162*b+.04*z))[wrist]
    # Corresponding distances on the sword hand, closed in bind.
    along = np.where(x<0,.88*(u-506)-.18*(y-35)-.44*(z-956),along)
    # The transverse lips of the hand lames turn towards the light.
    s += wrist*sum(27*bell(along-k,2.4)-25*bell(along-k-4,2.1) for k in (9,33,55,76))
    toe = u-172-.199*(52-y)
    s[foot] = (30*cos(.057*toe-.013*y)+17*sin(.057*y+.009*u)+.62*(z-50))[foot]
    # Roll a narrow glint over a darker bevel. Keep the recesses on each side.
    s += 78*bell(edge-3,1.7)-53*bell(edge-8,3.4)-36*bell(edge,1.7)
    s += 31*bell(z-364+.13*w,2.6)*(~arm)
    scratches = np.zeros_like(s)
    for h, slope, start in [(313,.65,-14),(426,-.35,27),(639,-.52,5),(667,.24,39),
                             (157,-.8,10),(270,.17,-1),(199,-.55,26),(192,-.55,21)]:
        scratches += bell(z-h+slope*w,.82)*bell(w-start,33)
    scratches += arm*bell(along+83-.52*a,.85)*bell(a,30)
    # Retain soft tonal wear from the Meshy return without the cellular relief.
    s += 28*scratches+paint
    dirt = foot*exp(-np.maximum(z-12,0)/27)*(.5+.5*bell(edge,9))
    value = 185+s-42*(arm&~wrist)-17*wrist
    value = np.where(arm&~wrist,np.maximum(value,125),value)
    # A narrow polished crest and its unlit bevel follow the ridge of the leg.
    ridge = (z>120)&~arm&(y<6)
    value += ridge*(42*bell(w,3.8)-38*bell(w-6,2.4))
    return value[:,None]+[-4,0,5]-dirt[:,None]*[47,59,76]

def brass(p, tags, edge, paint):
    x,y,z = p.T
    w = abs(x)-137
    # Dome, turned groove, burnished bead and studs sit on the same brass ground.
    shine = bell(w+6,27)*bell(z-531+.16*w,22)
    value = 87+105*shine+13*sin(.052*w+.031*z)+11*cos(.075*z-.018*w)
    value += 118*bell(w-48,30)*bell(z-518,32)+39*bell(w+14,39)*bell(z-513,20)
    value += 46*bell(w+45,29)*bell(z-528,36)
    value += (14*bell(w+30,42)+16*bell(w-46,23))*bell(z-510,30)
    value += 45*bell(w+6,10)*bell(z-529,15)-18*bell(y-15,44)
    value += 111*bell(edge-3.1,2.1)-51*bell(edge-8.5,3.3)-36*bell(edge,1.5)
    value += paint*.9
    stud = tags=='Rivet'
    value[stud] = 143+108*(1-exp(-edge[stud]/1.58))
    return value.clip(52,249)[:,None]*[1,.74,.22]

def finish(part):
    head = part=='head'
    stem = 'm406_head' if head else 'm406'
    a = np.load(work/f'{part}_uv.npz')
    labels = parts(a)
    pos = a['positions']*1000
    size = 1024 if head else 2048
    face, xyz, inside = sample(part,size)
    name = stem+'_basecolor.png'
    color = np.array(Image.open(src/name))
    raw = np.array(Image.open(P/'textures'/name))@Y
    check = {}
    def save(name, image):
        hit = gutter_fill.coverage(gutter_fill.uv_triangles(work/f'{part}.glb'),len(image),len(image))
        Image.fromarray(gutter_fill.pad(image,hit)).save(dst/name)
    for names, shade in [(['Gold','Rivet'],brass)] + ([] if head else [(steel_names,polish)]):
        use = np.isin(labels,names)
        hit = use[face]
        p = xyz[hit]
        edge = boundary(pos[use],p)
        den = nd.gaussian_filter(hit.astype('f'),1.4)
        wear = nd.gaussian_filter(raw*hit,1.4)[hit]/den[hit]
        # The grain comes from the same raw metal, smoothed at the scale of the old cells.
        wear = .76*(wear-np.median(wear)).clip(-38,38)+.24*(raw[hit]-wear)
        # A soft, irregular brushed finish breaks up flat reflections at game distance.
        noise = np.random.default_rng(406).standard_normal(hit.shape,dtype='f')
        wear += (0.44 if shade is brass else 0.73)*(
            14*nd.gaussian_filter(noise,.65)[hit]+56*nd.gaussian_filter(noise,1.8)[hit])
        rgb = shade(p,labels[face[hit]],edge,wear)
        if head:
            # The helmet studs are tiny. Retain the original highlight distribution under the brass tint
            # so the compressed texture keeps the accepted grain on the surrounding dome.
            rgb = .88*color[hit,:1]*[1,.74,.22]+.12*rgb
        color[hit] = np.uint8(rgb.clip(0,255)+.5)
    if not head:
        # Balance only the broad response on the small split islands. Keep sharp edge highlights.
        for i,box,m,density,area in charts():
            y = smooth(color[box],m,density)
            ratio = y.std()/y.mean()
            if .085 < ratio < .155:
                continue
            target = np.clip(ratio,.098,.142)
            for _ in range(5):
                adj = (y-y.mean())*(target*y.mean()/y.std()-1)
                color[box][m] = np.uint8((color[box][m]+adj[:,None]).clip(0,255)+.5)
                y = smooth(color[box],m,density)
                if abs(y.std()/y.mean()-target)<.005: break
    save(name,color)
    if head:
        return
    hit = np.isin(labels,steel_names)[face]&inside
    x,_,z = xyz.transpose(2,0,1)
    sections = json.loads((work/'sections.json').read_text())
    tris = np.load(work/'bound.npz')['tri'][a['which']]
    glove = np.isin(tris,np.ravel(sections['hands'])).any(1)[face]
    for field, where in dict(Greave=(z>115)&(z<460),Cuisse=(abs(x)<245)&(z>560),
                             Vambrace=(abs(x)>250)&(z>500)&~glove,Sabaton=z<=115,
                             Gauntlet=glove).items():
        use = hit&where
        check[field] = dict(fine=energy(color,use),mean=float((color[use]@Y).mean()))
    orm = np.array(Image.open(src/'m406_orm.png'))
    index, xyz, interior = sample(part,len(orm))
    small = np.isin(labels,steel_names)[index]
    # The helmet's roughness and metallic values. Vary specular response at worn edges.
    light = (color@Y).reshape(1024,2,1024,2).mean((1,3))
    spec = 76+1.6*(light-182)
    u,y,h = xyz.transpose(2,0,1)
    spec += 116*bell(h-278,62)+35*bell(h-230,51)
    spec -= 19*bell(h-177,41)
    spec = np.where(h>865,47+.95*(light-147),spec)
    w = abs(u)-np.interp(h,[95,180,300,380,460,520,600,740,900],[172,168,157,153,142,137,124,105,85])
    spec += ((y<6)&(h>120))*(136*bell(w,4)-65*bell(w-6,3))
    orm[small] = [55,125,128]
    orm[small,0] = np.uint8(spec[small].clip(18,245))
    save('m406_orm.png',orm)
    normal = np.array(Image.open(src/'m406_normal.png'))
    assert (normal[small & interior]==[128,128,255]).all()
    assert max(c['fine'] for c in check.values())<1.5*json.loads((P/'review/s4/energy.json').read_text())['Dome']['after']
    print(check,flush=True)
    (out/'fine.json').write_text(json.dumps(check,indent=2))

if __name__=='__main__':
    for folder in (dst,out,stage):
        folder.mkdir(exist_ok=True)
    for path in src.iterdir():
        if path.name not in ['m406_orm.png','m406_basecolor.png','m406_head_basecolor.png']:
            shutil.copyfile(path,dst/path.name)
    finish('head')
    finish('body')
