"""Hand picks on the native 1254 square portraits. Profile 10 mirrors 08 by the lead's ruling."""
from review import *
from scipy.ndimage import sobel

front=dict(brow_inner_R=(596,380),brow_R=(519,362),brow_end_R=(476,377),brow_inner=(684,380),
    brow=(757,361),brow_end=(796,377),inner_R=(592,426),inner=(686,426),eye_R=(545,414),eye=(727,414),
    upper=(640,595),outer_R=(498,416),outer=(772,415),lid_top_R=(544,398),lid_top=(727,398),
    lid_low_R=(545,432),lid_low=(726,432),crease_R=(543,388),crease=(728,388),
    nose=(640,518),columella=(640,546),alar_R=(589,528),alar=(686,528),nostril_R=(614,534),nostril=(663,534),
    philtrum=(641,568),corner_R=(565,605),corner=(706,604),seam=(640,606),cupid_R=(623,583),
    cupid=(656,583),lip_top=(640,588),lip_bottom=(640,635),chin=(636,722),fringe=(642,299),circlet=(645,322))
turn=dict(brow_inner_R=(736,352),brow_R=(653,336),brow_end_R=(598,356),brow_inner=(804,352),
    brow=(852,337),brow_end=(869,347),inner_R=(708,396),inner=(787,397),eye_R=(675,386),eye=(825,386),
    outer_R=(628,388),outer=(851,389),lid_top_R=(675,369),lid_top=(825,370),lid_low_R=(673,400),lid_low=(825,401),
    crease_R=(677,359),crease=(826,361),nose=(799,483),columella=(776,511),alar_R=(718,493),
    nostril_R=(752,498),philtrum=(770,528),corner_R=(680,567),corner=(800,566),seam=(762,565),cupid_R=(752,545),
    cupid=(782,546),lip_top=(767,549),lip_bottom=(757,595),chin=(745,676),fringe=(781,283),circlet=(782,298))
profile=dict(brow_inner=(322,345),brow=(366,327),brow_end=(437,352),eye=(372,384),lid_top=(376,370),
    lid_low=(376,398),crease=(377,360),outer=(408,386),root=(308,389),dorsum=(279,434),nose=(253,480),
    supratip=(257,466),alar=(343,496),nostril=(300,494),columella=(290,506),philtrum=(295,526),
    corner=(371,573),lip_top=(295,547),cupid=(306,544),seam=(310,568),lower=(304,587),lip_bottom=(312,598),
    sulcus=(325,617),chin_tip=(323,655),chin=(365,685),fringe=(294,283),circlet=(295,293),
    bead0=(576,57),bead2=(603,121),bead4=(608,185),bead5=(605,271),bead6=(591,367),bead7=(575,462),
    bead8=(558,541),bead9=(530,611),bead10=(504,668),bead11=(473,716),bead12=(438,749))
opening={
6:[(626,66),(572,72),(521,88),(475,114),(437,154),(408,221),(390,303),(394,410),(412,506),(432,587),
   (458,665),(494,727),(529,767),(576,792),(635,810),(689,798),(734,775),(772,732),(803,666),(826,593),
   (849,505),(865,406),(870,301),(852,222),(821,158),(767,112),(705,73),(671,70)],
7:[(659,53),(614,57),(573,71),(529,107),(507,147),(487,203),(474,288),(481,383),(495,468),(510,545),
   (533,614),(562,673),(601,712),(641,745),(685,762),(732,761),(768,742),(796,711),(820,668),(837,612),
   (853,548),(863,492),(871,435),(876,375),(881,310),(805,117),(771,93),(734,69),(702,59)],
8:[(576,57),(592,81),(603,121),(608,185),(605,271),(591,367),(575,462),(558,541),(530,611),
   (504,668),(473,716),(438,749),(408,743)]}

def radial(mask):
    # Crown envelope across the troughs between the beads.
    from scipy.spatial import ConvexHull
    y,x=np.nonzero(mask[:361])
    pts=np.column_stack([x,y])
    hull=ConvexHull(pts)
    canvas=Image.new('1',(1254,1254))
    ImageDraw.Draw(canvas).polygon(pts[hull.vertices].ravel().tolist(),fill=1)
    mask=np.array(canvas)
    a=np.radians(np.linspace(-100,100,31))
    x,y=np.rint(np.array([np.sin(a),-np.cos(a)])[:,:,None]*np.arange(424)+np.array([628,265])[:,None,None]).astype(int)
    i=np.arange(len(a))
    j=np.argmax(~mask[y,x],axis=1)
    return np.stack((x[i,j],y[i,j]),axis=1)

def aperture(i,path,mask):
    canvas=Image.new('1',(1254,1254))
    points=list(map(tuple,path))
    if i==8:
        points.extend((int(mask[y].argmax()),y) for y in range(int(points[-1][1]),int(points[0][1]),-1))
    ImageDraw.Draw(canvas).polygon(points,fill=1)
    area=np.array(canvas)&mask
    if i==7:
        for y in range(90,546):
            if area[y].any():area[y,np.argmax(area[y]):]=mask[y,np.argmax(area[y]):]
    return area

def overlay(i):
    ref,m,ok,axes,center,b,off=setup(i)
    _,r,q=draw(V,T,N,tone,axes,center,*ref.size,b,offset=off)
    def project(p):
        return ((np.array(p)-center)@axes.T)[...,:2]*[b,-b]+np.array(ref.size)/2+off
    gems=json.loads((work/'mesh.json').read_text())['beads']
    projected={k:q[j] for k,j in marks.items()}
    projected.update({k:project(p) for k,p in gems.items()})
    projected['circlet']=project(V[sections['jewels'][0]].mean(0))
    beads=np.array([projected['bead'+str(j)] for j in range(26)])
    if i==9:
        records=list(zip(['dome'+str(j) for j in range(31)],radial(m),radial(r)))
        a1=a2=None
    else:
        j=min(i,8)
        picks={6:front,7:turn,8:profile}[j]
        if i==10:
            def opposite(k):
                if k.startswith('bead'):return 'bead'+str((-int(k[4:]))%26)
                return k+'_R' if k+'_R' in marks else k
            picks={opposite(k):(1254-x,y) for k,(x,y) in picks.items()}
        records=[(k,np.array(xy),projected[k]) for k,xy in picks.items()]
        path=beads[:14] if j==8 else beads
        truth=np.array(opening[j])
        if i==10:
            a1=aperture(j,truth,m[:,::-1])[:,::-1]
            a2=aperture(j,[1254,0]+path*[-1,1],r[:,::-1])[:,::-1]
        else:
            a1=aperture(j,truth,m)
            a2=aperture(j,path,r)
    scores={k:dict(master=x.tolist(),mesh=y.round(2).tolist(),error_px=round(float(np.linalg.norm(x-y)),2))
            for k,x,y in records}
    worst=max(v['error_px'] for v in scores.values())
    result=dict(max_px=worst,max_pct=round(100*worst/(b*215),3),count=len(scores),picks=scores)
    if a1 is not None:result['opening_iou']=float((a1&a2).sum()/(a1|a2).sum())
    print(i,len(scores),result.get('opening_iou'),result['max_pct'],
          {k:v['error_px'] for k,v in scores.items() if v['error_px']>b*215*.025})
    clay=out/f'clay_{i:02}.png'
    if not clay.exists():return result
    img=np.array(ImageOps.grayscale(Image.open(clay))).astype(float)
    board=np.repeat(img[:,:,None],3,axis=2)*.82
    for im,area,color in [(ref,a1,[255,180,52]),(Image.open(clay),a2,[35,226,250])]:
        z=np.array(im.convert('L'),float)
        w=np.clip((np.hypot(sobel(z,0),sobel(z,1))-48)/140,0,.92)
        if area is not None:
            from scipy.ndimage import binary_dilation,binary_erosion
            w[binary_dilation(area,iterations=2)^binary_erosion(area,iterations=2)]=1
        board+=w[:,:,None]*(color-board)
    im=Image.fromarray(board.astype('uint8'))
    pen=ImageDraw.Draw(im)
    for k,x,y in records:
        pen.line([tuple(x),tuple(y)],'white',1)
        for a,c in [(x,'#ffb434'),(y,'#23e2fa')]:
            pen.ellipse((*tuple(a-5),*tuple(a+5)),outline=c,width=2)
    for x,label,col in [(20,'MASTER','#ffb434'),(155,'M372','#23e2fa')]:
        pen.text((x,15),label,font=ImageFont.truetype('DejaVuSans-Bold.ttf',22),fill=col,stroke_width=2,stroke_fill='#1a2028')
    im.save(out/f'features_{i:02}.png')
    return result

if __name__=='__main__':
    data={i:overlay(i) for i in cameras}
    (work/'landmarks.json').write_text(json.dumps(data,indent=2))
