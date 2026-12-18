"""Preserve drawn fibres and folds. Work in bind-space millimetres on both sides of each garment."""
import json
import numpy as np
from numpy import exp,sin,clip
from scipy.ndimage import gaussian_filter
from scipy.spatial import cKDTree
from texels import P,boundary,tier
from pigment import skin,LUMA,fade

def stitch_lines(a):
    paths=json.loads((P/'work/rings.json').read_text())
    v=np.load(P/'work/bound.npz')['v']*1000
    # Trace the actual knuckles of each finger, rather than a common level across the hand.
    rings=[v[path[i]] for path in paths for i in [0,4,7]]
    points=np.concatenate([np.linspace(r,np.roll(r,1,axis=0),15).reshape(-1,3) for r in rings])
    return {'wrist':boundary(a,'Hand',['Cuff edge']),'joints':cKDTree(points),'nail':boundary(a,'Nail','Hand'),
            **{name:boundary(a,left,right) for name,left,right in [
        ('Bodice','Bodice',['Sleeve','Blouse','Sash edge']),
        ('Apron',['Apron','Apron back'],['Apron edge','Sash edge']),
        ('Cuff','Cuff',['Cuff edge']),('Sleeve','Sleeve',['Bodice','Cuff edge']),
        ('Collar','Collar',['Blouse','Collar edge']),('Skirt','Skirt',['Hem','Sash edge'])]}}

def thread_map(a,face,xyz,lum):
    """Split the wool's round flecks into short fibres following each panel even on rotated UV islands."""
    # Retain short bands of warp and weft from different places in the grey-brown draw.
    # The source of each strand is an actual section of wool at full resolution.
    e=a['positions'][:,1:]-a['positions'][:,:1]
    normal=np.cross(e[:,0],e[:,1])
    dominant=abs(normal).argmax(1)
    take=(a['tags']=='Skirt')[face]
    grain=lum-gaussian_filter(lum,2.4)
    centres=np.flatnonzero(take & (lum<153) & (lum>33))
    rng=np.random.default_rng(789)
    out=np.zeros_like(lum)
    selection=np.flatnonzero(np.isin(a['tags'],['Bodice','Skirt','Hem','Lining'])[face])
    # Stable, irregular picks across each panel. Use a new pick per 1.5–2.5 mm length
    # without a repeating tile. The two interleaved layers share the same scale.
    for j in range(2):
        picks=rng.choice(centres,(3200,1800))
        fibre=grain.ravel()[picks]
        lengths=rng.uniform(1.5,2.5,len(picks))
        phase=rng.uniform(0,20,len(picks))
        for i in range(0,len(selection),240000):
            m=np.unravel_index(selection[i:i+240000],face.shape)
            x,y,z=xyz[m].T
            # The projection switches to the shoulder plane at the top of each strap.
            k=dominant[face[m]]
            u=np.where(k==0,y+1900*np.sign(x),x+620*np.sign(y))
            v=np.where(k==2,y,z)
            across,along=(u,v) if j==0 else (v,u)
            row=across/1.03+np.clip(grain[m]*.006,-.19,.19)
            k=np.rint(row).astype(int)%len(picks)
            col=(along+phase[k])/lengths[k]
            f=fibre[k,np.floor(col).astype(int)%fibre.shape[1]]
            out[m]+=clip(f,-29,52)*clip(1.32-1.6*abs(row-np.rint(row)),.38,1)
    return out

def surface(tag,p,rgb,low,lines,fibres):
    x,y,z=p.T
    zero=x*0
    lum=rgb@LUMA
    local=(rgb-low)@LUMA
    if tag=='Neck':
        # The lower neck in the body draw is entirely dyed blue by the collar.
        return skin+(.08*clip(local,-18,18))[:,None],zero
    if tag in ('Hand','Nail'):
        d=lines['joints'].query(p,distance_upper_bound=15)[0]
        nail=lines['nail'].query(p,distance_upper_bound=5)[0]
        # The sleeve weave leaked across the back of the hand. Compress only the pale linen flecks.
        c=rgb-[20,19,27]-.35*(low-[242,171,137])
        c-=(.76*clip(local-1,0,26))[:,None]
        c-=.46*clip(rgb-low,-14,14)
        c+=exp(-(d/6.2)**2)[:,None]*[3,-4,-1]
        c-=(9*exp(-(d/.76)**2)+14*exp(-(nail/.62)**2))[:,None]
        # A second, painted cuff from the draw crossed the wrist below the sewn edge.
        wrist=lines['wrist'].query(p,distance_upper_bound=16)[0]
        c+=fade((16-wrist)/6)[:,None]*([221,150,108]-c)
        if tag=='Nail':c+=[1,12,16]
        return c,zero
    if tag=='Button':return rgb-[15,22,44],zero
    wool=tag in ('Bodice','Skirt','Hem','Lining')
    apron=tag in ('Apron','Apron back','Apron edge')
    cloth=tag in ('Sleeve','Blouse','Collar','Collar edge','Cuff','Cuff edge')
    seam=zero
    if tag in lines or tag=='Apron back':
        tree=lines['Apron' if tag=='Apron back' else tag]
        d=tree.query(np.stack([x,y,z],1),distance_upper_bound=14)[0]
        offset=8.5 if apron or tag=='Skirt' else 4.7
        dash=clip(1.65*sin((x+y+z)*1.12)+.87,0,1)
        seam=-21*exp(-(d/1.35)**2)-18*exp(-((d-offset)/1.44)**2)+dash*53*exp(-((d-offset-.8)/.85)**2)
    if tag in tier:
        shift={'Sash edge':98,'Apron edge':164,'Apron back':142}.get(tag,143)
        v=166+clip(lum-shift,-37,37)-.32*clip(low@LUMA-shift,-22,22)
        if tag in ('Apron edge','Sash edge'):
            v=158+.23*clip(local,-49,48)
        if apron:
            # A crease below the knot, a shallow return to the left, and wear on the working side.
            t=(z-430)/630
            crease=x-54+21*t*t
            v+=(-10*exp(-(crease/12)**2)+6*exp(-((crease-18)/15)**2))*fade(t*1.6)
            v+=(-7*exp(-((x+69-34*t)/21)**2)+4*exp(-((x+44-34*t)/15)**2))*(1-.65*t)
            wear=exp(-((z-538)/76)**2)*(exp(-((x+51)/48)**2)+exp(-((x-87)/34)**2))
            v-=wear*(10-.16*clip(local,-20,20))
        col=np.repeat((v+seam)[:,None],3,1)
    elif wool:
        # Keep the grey-brown drawn ground, with the original highs broken up into short crossing fibres.
        base=rgb-.79*(low-[103,78,61])
        cast=base-(base@LUMA)[:,None]
        ground=[101,81,69] if tag!='Lining' else [86,68,56]
        fleck=clip(.105*local+.51*fibres,-26,49)
        tone=.33*clip(low@LUMA-79,-19,25)+fleck+seam
        if tag=='Bodice':tone-=clip((lum-160)*.36,0,22)
        if tag in ('Hem','Skirt'):tone+=6*exp(-((z-103)/23)**2)
        col=ground+tone[:,None]+.32*clip(cast-[18,-4,-16],-16,16)
    elif cloth:
        col=[178,142,91]+.59*clip(rgb-low,-28,28)
        if tag.startswith("Collar"):col=[178,142,91]+.49*clip(local,-29,29)[:,None]
        col+=seam[:,None]
        if tag=='Sleeve':
            under=z-1104-.51*(abs(x)-274)-.50*y
            col+=((.56*(low@LUMA-196))+exp(-((z-1114)/106)**2)*(
                -17*exp(-(under/9)**2)+8*exp(-((under-13)/12)**2)-8*exp(-((under+44)/11)**2)))[:,None]
        if tag in ('Collar edge','Cuff edge'):col-=13
    else:
        ground={'Foot':[82,50,31],'Shoe':[94,58,37],'Sole':[59,39,27],'Calf':[136,108,76]}[tag]
        col=ground+clip(rgb-low,-36,38)
    return col,clip(local*.00042+seam*.0016,-.04,.04)
