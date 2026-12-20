"""Matched cameras on the two exports and the uncorrected 4K downloads."""
from textured import *
from proof import lineup,names,boxes,proof
from sheets4 import shot,final

dest=out/'s5'
before=Glb(W/'original_s4/mm7_m322.glb')
def read(g):
    art=[]
    for p in g.json['meshes'][0]['primitives']:
        m=g.json['materials'][p['material']]
        art.append([image(g,m['pbrMetallicRoughness']['baseColorTexture']),image(g,m['extras']['openyamm_region_mask'])])
    return art+[[stick]]

old=read(before)
ramps=list(zip(*[m['ramps'].values() for m in json.loads((tex/'ramps.json').read_text())['materials']]))
new=read(final)

def compare():
    raw=maps('raw')
    for key,angles,at,scale,w,h,d in [
            ('face',[0,-28],[0,-25,1594],1.52,448,528,1000),
            ('profile',[-83,57],[0,-6,1580],1.48,454,532,1000),
            ('upper_body',[0,-36],[0,-28,1409],.98,501,726,1600),
            ('hair',[180,146],[0,70,1484],1.19,400,699,1250),
            ('seams',[-35,28],[0,-42,1488],1.71,456,386,1000),
            ('hands',[-58,65],None,1.56,369,390,1100)]:
        views=[]
        for a in angles:
            center=at if at else ([-242,30,836] if a<0 else [278,-210,1043])
            cam=posed(a,center,scale,w,h,d)
            for label,art,r in [('Raw',raw,None),('Installed',old,ramps[0]),('Revised',new,ramps[0])]:
                views.append((f'{label}    /    {a}°    /    {d/1000:g} m',cam(art,r)))
        sheet('s5/'+key,3,views)
        print(key,flush=True)

def brightness():
    cam=proof()
    stats={}
    baseline=json.loads((out/'s4/brightness.json').read_text())
    for name,r in zip(names,ramps):
        def regions(a):
            frame=cam(a,r)
            rgb=np.stack([np.asarray(frame.crop(box)).mean((0,1)) for box in boxes])
            return rgb@tt.LUMA,1-rgb.min(1)/rgb.max(1)
        ref,sat0=regions(old)
        lum,sat=regions(new)
        assert np.max(abs(ref-baseline[name]['luma']))<.01
        err=100*(lum/ref-1)
        print(name,lum.round(1),err.round(2),sat[2:].round(3),flush=True)
        stats[name]=dict(installed=ref.round(2).tolist(),revised=lum.round(2).tolist(),
                         change_pct=err.round(2).tolist(),skin_saturation=[s[2:].round(4).tolist() for s in (sat0,sat)])
    (dest/'brightness.json').write_text(json.dumps(stats,indent=2))
    for row in stats.values():
        assert max(map(abs,row['change_pct']))<10
        a,b=row['skin_saturation']
        assert min(np.subtract(b,a))>=-.005

def variants():
    for k in range(3):
        views=[]
        cam=posed(-13,[0,-32,1458],.85,327,552,1590)
        full=posed(0,[0,0,875],.265,231,552,4000)
        for i in range(3*k,3*k+3):
            for label,a in [('Installed',old),('Revised',new)]:
                card=Image.new('RGB',(558,552))
                card.paste(full(a,ramps[i]))
                card.paste(cam(a,ramps[i]),(231,0))
                views.append((f'{names[i]}    /    {323+i}    /    {label}',card))
        sheet('s5/'+'abc'[k],2,views)
    print('Nine looks',flush=True)
    views=[]
    for i in [1,4,8]:
        for level in (0,2):
            for label,g in [('Installed',before),('Revised',final)]:
                im=shot(0,-39,[0,-29,1638],1.66,330,344,i,g=g,mips=level)
                views.append((f'{names[i][-2:].upper()}   /   {label}   /   mip {level}',im))
    sheet('s5/roots',4,views)

def lods():
    views=[]
    for a in [-29,155]:
        for label,g in [('Installed',before),('Revised',final)]:
            for i in range(4):
                im=shot(i,a,[0,5,1482],.96,334,544,g=g)
                views.append((f'{label}   /   L{i}   /   {a}°',im))
    sheet('s5/lods',4,views)
    views=[]
    for level,size in enumerate((450,180,72),1):
        for label,g in [('Installed',before),('Revised',final)]:
            for i in [level-1,level]:
                im=shot(i,-20,[0,0,875],size/1750,round(.67*size),round(1.09*size),g=g,ss=3)
                card=Image.new('RGB',(312,498),'#2b333d')
                card.paste(im,((312-im.width)//2,(498-im.height)//2))
                views.append((f'{label}   /   L{i}   /   {size} px',card))
    sheet('s5/switches',4,views)
    print('LOD pairs',flush=True)

def studio():
    views=[]
    previous=Image.open(W/'original_s4/review/s4/studio.png')
    for i,key in enumerate(('front','side','vest','back')):
        x,y=560*(i%2),597*(i//2)
        views.extend([(f'Installed    /    {key}',previous.crop((x,y,x+560,y+560))),
                      (f'Revised    /    {key}',Image.open(W/f'lit_{key}.png'))])
    sheet('s5/studio',2,views)

if __name__=='__main__':
    brightness()
    compare()
    lineup(new,ramps[0],old)
    variants()
    lods()
    studio()
