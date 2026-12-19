"""Lead note checks and matched before/after panels."""
from gate import background,Image,ImageDraw,work,out,stats,np,json
from PIL import ImageFont
def angle(x,y):
    return np.degrees(np.arccos(x@y/np.linalg.norm(x)/np.linalg.norm(y)))
d=np.load(work/'surface.npz')
V=d['v'].astype(float)
steps=[]
angles=[]
for start in range(5223,5607,96):
    a=V[start:start+96].reshape(8,6,2,3)
    for k in (0,1):
        for j in (0,-1):
            p=a[-1,j,k]
            angles.append(angle(a[-2,j,k]-p,a[-1,1 if j==0 else -2,k]-p))
        steps.extend(abs(np.diff(a[-1,:,k,2])))
result=dict(min_corner_deg=min(angles),max_step_mm=max(steps),face=stats['face_fairing'],
            tris=stats['triangles'],hits=stats['self_intersections'])
print(result)
assert min(angles)>60 and max(steps)<=8 and stats['face_fairing']['maximum_deg']<=35
assert not any(stats[x] for x in ('self_intersections','zero_area','nonmanifold_edges','inside_faces'))
assert stats['triangles']<=12000
for n in ('01_front','02_back','06_head_front','07_head_three_quarter','shoulder','knee','sabaton',
          'fist_knuckles_left','fist_knuckles_right'):
    path=work/'revised'/(n+'.png')
    old=Image.open(out/(('clay_' if n[0]=='0' else '')+n+'.png'))
    im=Image.open(path)
    if n.startswith('fist'):
        from scipy.ndimage import binary_fill_holes
        solid=np.asarray(im.getchannel('A'))>127
        if n.endswith('right'):solid=solid[:,::-1]
        assert not (binary_fill_holes(solid)&~solid)[295:433,215:332].any()
    if n[0]=='0':
        ref=Image.open(work.parent/'references_hd'/path.name)
        a,b=[np.asarray(frame.getchannel('A'))>127 for frame in (im,ref)]
        if n.startswith('02'):
            for q in a,b:q[690:910,:200]=q[690:910,820:]=0
        if n[1] in '67':
            cut=696 if n[1]=='6' else 684
            a,b=a[:cut],b[:cut]
        result[n]=(a&b).sum()/(a|b).sum()
    new=background(im)
    w,h=new.size
    canvas=Image.new('RGB',(2*w,h+44),(32,35,41))
    pen=ImageDraw.Draw(canvas)
    for x,pic,name in [(0,old,'1b'),(w,new,'2b' if n[0]=='0' else '2')]:
        canvas.paste(pic,(x,44))
        pen.text((x+22,8),n.replace('_',' ')+'   /   Stage '+name,font=ImageFont.truetype('DejaVuSans.ttf',22))
    canvas.save(out/'s2'/('compare_'+n+'.png'))
print(result)
(out/'s2/revised.json').write_text(json.dumps(result,indent=2))
