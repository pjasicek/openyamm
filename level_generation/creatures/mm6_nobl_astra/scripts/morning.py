"""Stage 4b colour pass. Distances are millimetres on the frozen bind surfaces."""
import json, sys
import numpy as np
from numpy import exp, sin, cos
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from paint import Paint, Image, W, Y, out, sat, blend, linear, srgb, img, verify
from silver import flow
from regions import channels

old = W/'before_4b/textures'
gains = (1.07, 1.05, 1.10)

def gold(value):
    # Brown at the bottom of a groove, yellow in the light.
    shade = sat((154-value)/60)
    glint = sat((value-178)/48)
    return value[:,None]*np.column_stack([np.ones_like(value), .785-.145*shade+.09*glint,
                                          .199-.068*shade+.24*glint])

def hairline(a, mask):
    # Trace the actual shared hair/face edges, including the near-vertical sides of the temples.
    def edges(tag):
        f = a.t[a.tags == tag]
        return {tuple(v) for v in np.sort(np.column_stack([f.ravel(),np.roll(f,1,1).ravel()]),axis=1)}
    border = np.array(sorted(edges('Hair') & edges('Face')))
    start,end = a.v[border].transpose(1,0,2)
    assert np.ptp(start[:,2])>130 and np.ptp(start[:,0])>120
    curve = np.linspace(start,end,64).reshape(-1,3)
    return cKDTree(curve).query(a.p[mask],distance_upper_bound=18)[0]

def head(a):
    rgb = a.rgb
    m = a.mask('Face Brow') & a.inside
    x,y,z = a.p[m].T
    u = abs(x)
    d = u-27
    dist = hairline(a,m)
    # Start with the existing complexion. Keep the pink in the cheeks, restoring the skin under the old brow.
    old_skin = rgb[m]
    brow = (u>6)&(u<53)&(z>1591)&(z<1603)
    temple = sat((u-42)/10)*sat((z-1591)/12)*sat((1632-z)/7)
    skin = blend(old_skin, np.array([198,142,109]), np.maximum(brow*.92,temple*.92))
    skin = srgb(linear(skin)*.66)
    skin = (skin@Y)[:,None] * np.array([1.383,.933,.674]) + .36*(skin-(skin@Y)[:,None]*[1.305,.934,.716])
    arc = np.interp(u,[0,7,10,17,25,32,39,45,51],[1593,1593.4,1594.2,1596.1,1598.3,1599,1598.4,1596,1592.6])
    # Cast shapes follow the planes of the face even under frontal fill.
    shade = 1-.25*exp(-((z-arc+5)/7.4)**2-(d/20)**4)
    shade -= .13*exp(-((z-1582)/7)**2-(d/19)**4)
    shade -= .14*exp(-((u-9.5-.14*(1566-z))/4.6)**2-((z-1562)/24)**4)
    shade -= .15*exp(-((z-1545-.40*(u-36))/8.5)**2-((u-39)/13)**2)
    shade -= .14*exp(-((z-1605)/24)**2-((u-52)/8)**2)
    shade -= .17*exp(-((z-1507)/3.7)**2-(u/17)**4)
    shade -= .23*exp(-((z-1527+.019*u*u)/5.7)**2-(u/32)**6)
    shade -= .19*exp(-((z-1538)/3)**2-(u/12)**4)
    for k in (1612,1619,1627):
        line = z-k-.0016*u*u-.4*sin(.32*x+.14*k)
        shade += (.034*exp(-((line-1.6)/1.07)**2)-.093*exp(-(line/1.12)**2))*exp(-(u/33)**4)
    for slope in (-.58,-.21,.23):
        line = z-1583-slope*(u-40)+.02*(u-43)**2
        shade -= .136*exp(-(line/.97)**2-((u-45)/5.7)**2)
    line = u-16-.54*(1550-z)+.007*(1550-z)**2
    shade += (.048*exp(-((line-2.8)/2.2)**2)-.129*exp(-(line/1.87)**2))*exp(-((z-1534)/16)**4)
    # Use the surrounding forehead and cheek colour to compensate the mean of the cast shadows.
    skin *= (1.077*shade)[:,None]
    hair = 1+.082*sin(3.43*z-1.6*u+.8*sin(.53*x))+.06*sin(4.35*z-1.12*u)+.071*a.noise[m]
    width = 2.67-.061*np.maximum(u-29,0)
    weight = sat((u-5)/4)*sat((51-u)/5)*sat(.5+(width-abs(z-arc))*.53+.10*a.noise[m])
    skin = blend(skin,hair[:,None]*[98,95,90],weight)
    # The cast shadow has a diffuse outer edge and short silver roots reaching onto the face.
    skin *= (1-.32*exp(-(dist/5.5)**2))[:,None]
    tuft = sin(2.42*x+.23*z+1.12*sin(.55*x)+.7*a.noise[m])+.37*sin(5.2*y+.2*z)
    rgb[m] = blend(skin, (1+.051*tuft[:,None])*[106,103,97],sat((3.5+1.09*tuft-dist)/3.72))
    rgb[a.mask('Neck')] *= [.895,.818,.78]
    rgb[a.mask('Lip')] *= [.81,.78,.76]
    m = a.mask('Eye Iris Pupil') & a.inside
    x,y,z = a.p[m].T
    dx,dz = abs(x)-26.73,z-1583.95
    r = np.hypot(dx,dz)
    iris = (1+.125*cos(3*r)+.11*sin(39*np.arctan2(dx,dz))+.06*a.noise[m])*(1-.55*sat((r-3.98)/.95))
    eye = blend(np.array([156,150,141]),iris[:,None]*[79,102,91],sat((5.5-r)/.72))
    eye = blend(eye,np.array([15,14,12]),sat((2.72-r)/.54))
    eye *= 1-.4*sat((dz[:,None]+.5)/3)
    spark = exp(-((dx*np.sign(x)+1.55)**2+(dz-.89)**2)/.38)
    rgb[m] = blend(eye,np.array([240,238,215]),spark)
    rgb[a.mask('Lash')] = [37,24,19]

    m = a.inside & a.mask('Hair')
    x,y,z = a.p[m].T
    _,_,field,phase,rear,wave = flow(x,y,z)
    # Reinforce the existing locks. Keep the fine bands parallel to the same part and nape paths.
    value = rgb[m]@Y
    trough = (1-rear)*exp(-((cos(phase)+1)/.31)**2) + rear*exp(-((cos(.61*wave+.66*sin(.14*wave))+1)/.31)**2)
    filament = (1-rear)*sin(2.52*field+.42*sin(phase))+rear*sin(2.61*wave)
    tone = 140 + 1.31*(value-139.5) + 3.4-12*trough+3.1*filament
    tips = sat((1515-z+4*sin(.29*field))/22)
    tone -= tips*(8+21*trough+6*cos(.37*field))
    tone = np.clip(tone,88,166)
    tone += (104-tone)*sat(1-hairline(a,m)/7)
    rgb[m] = tone[:,None]*[1.009,1,.975]
    m = a.mask('Gold')
    rgb[m] = gold(rgb[m,0]*.80)
    m = a.mask('Collar')
    # Separate the brocade from the red ground by chroma, including the woven half-tones.
    p = rgb[m]
    w = sat((p[:,1]/p[:,0]-.21)/.57)
    rgb[m] = blend(p,gold(.81*p[:,0]),w)

def wool(a):
    # Separate the complete high-frequency signal, including grain already in the 4K source.
    # Normalize at garment boundaries so the cord and clasp never tint the wool.
    cape = (a.zone == 1) & a.inside
    weight = nd.gaussian_filter(cape.astype('f'),2.6)[cape]
    for channel in a.rgb.transpose(2,0,1):
        folds = nd.gaussian_filter(channel*cape,2.6)[cape]/weight
        channel[cape] = folds+.70*(channel[cape]-folds)
    normal = np.asarray(Image.open(old/'body_normal.png'),dtype='f')
    from texels import sample
    f,p,_ = sample('body',1024)
    masks = channels('body',f,p)
    # Attenuate the final tangent-space perturbation so this includes both source and added relief.
    for region,factor in [(1,.40),(2,.50)]:
        m = masks == region
        xy = factor*(normal[m,:2]/127.5-1)
        normal[m,:2] = 127.5*(1+xy)
        normal[m,2] = 127.5*(1+np.sqrt(1-(xy**2).sum(1)))
    img(normal).save(out/'body_normal.png')

def body(a):
    wool(a)
    x,y,z = a.p.transpose(2,0,1)
    rgb = a.rgb
    rgb[a.mask('Neck')] *= [.895,.818,.78]
    cord = a.mask('Cord') & a.inside
    c = rgb[cord]
    rgb[cord] = c*(130/(201-45.4)) + (60-45.4*130/(201-45.4))
    m = a.mask('Steel') & a.inside
    q = abs(x[m])-np.interp(z[m],[0,150,500],[179,177,148])
    q -= .17*sat((144-z[m])/55)*(-y[m]+20)
    ridge = exp(-(q/4.5)**2)
    rim = sat((abs(q)-39)/20)
    lift = 1+.13*ridge-.096*rim
    lum = rgb[m]@Y
    rgb[m] *= (1.07*lift/np.average(lift,weights=lum))[:,None]

    # The outer 1.5 mm on each sash edge is gold. Keep the glove welts in plain leather.
    trim = a.mask('Gold') & ~((abs(x)>220)&(z>965))
    trim |= a.mask('Sash') & (rgb[:,:,0]>115)
    m = trim & a.inside
    value = rgb[m,0]
    # Distance to a change in material, respecting the original chart gutters.
    d = nd.distance_transform_edt(trim)[m]
    rim = 1-.20*exp(-(d/1.6)**2)+.18*exp(-((d-2.6)/.98)**2)
    rgb[m] = gold(.80*value*rim)

def sword(a):
    rgb = a.rgb
    # The central blade facets share the Gold tag but carry only the two narrow inlaid lines.
    blade = (a.t.max(1)<86)[a.f]
    m = a.inside & blade & (rgb[:,:,0]>rgb[:,:,2])
    strength = sat((rgb[m,0]-rgb[m,2])/144)
    rgb[m] += strength[:,None]*(gold(np.array([182.]))-[221,189,78])
    m = a.inside & ~blade & a.mask('Gold')
    x,y,z = a.p[m].T
    u = abs(x)
    # Across each quillon, follow the offset and thickness of its forged sections.
    span = [0,26,36,41,72,107,131,139]
    centre = np.interp(u,span,[49,49,49,50,57,71,85,91])
    half = np.interp(u,span,[12.7,12.7,11.8,8,7,9,16,15])
    t = (y-centre)/half
    light = 1-.16*t-.18*t**2+.23*exp(-((t+.43)/.16)**2)+.086*sin(.082*x)
    light -= .34*exp(-((u-38)/2.3)**2)+.28*exp(-((y-36)/1.8)**2)
    light += .15*exp(-((u-34)/1.45)**2)-.16*sat((u-135)/4)
    # Roll the highlight round the pommel, with a dark join at the neck and its two collars.
    r = np.sqrt(((y+105)/23)**2+(x/24)**2)
    sphere = 1.05-.29*r**2-.10*x/24+.14*(y+105)/23
    sphere += .31*exp(-((x+8)**2+(y+97)**2)/35)+.12*exp(-((r-.88)/.064)**2)
    ring = 1.02+.11*cos(.21*x)+.13*exp(-((y+80)/1.08)**2)
    base = np.where(y<-83,sphere,ring)
    for join in [-84,-77,-60,31]:
        base -= .30*exp(-((y-join)/1.57)**2)
    light = np.where(y<36,base,light)
    rgb[m] = gold(169*light.clip(.42,1.35)*(1+.008*a.noise[m]))
    m = a.inside & a.mask('Recess') & (a.p[:,:,1]<-120)
    rgb[m] = gold(rgb[m,0]*.78)

def tunic():
    # Keep every stop and range except for the value of the second ramp in each actor tier.
    ramps = json.loads((old/'ramps.json').read_text())
    for tier,gain in zip(ramps,gains,strict=True):
        stops = srgb(np.array(tier[1]['colors']))*gain
        # Limit the whole stop together where saturated blues reach the edge of sRGB.
        stops /= np.maximum(1,stops.max(axis=1,keepdims=True)/255)
        tier[1]['colors'] = linear(stops).round(7).tolist()
    (out/'ramps.json').write_text(json.dumps(ramps,indent=2))

def grade(part):
    a = Paint(part)
    a.rgb = np.array(Image.open(old/f'{part}_basecolor.png'),dtype='f')
    {'head':head,'body':body,'sword':sword}[part](a)
    iy,ix = nd.distance_transform_edt(~a.inside,return_distances=False,return_indices=True)
    img(a.rgb[iy,ix]).save(out/f'{part}_basecolor.png')

if __name__ == '__main__':
    verify()
    tunic()
    for part in sys.argv[1:] or ['body','head','sword']:
        grade(part)
