"""Body corrections on the frozen atlas. Use the actual rim loops for stitched leather."""
from grade import *

def seam(paths,xyz,pitch=6.4):
    # Measure distance and arc length on the curved seam, in millimetres.
    points=[]
    phase=[]
    for path in paths:
        v=data['v'][path]*1000
        length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(v,axis=0),axis=1))]
        samples=np.linspace(0,length[-1],int(length[-1]*3)+1)
        points.append(np.array([np.interp(samples,length,c) for c in v.T]).T)
        phase.append(samples/length[-1]*round(length[-1]/pitch))
    dist,j=cKDTree(np.concatenate(points)).query(xyz,distance_upper_bound=12)
    phase=np.r_[np.concatenate(phase),0][j]
    holes=(.5-.5*np.cos(phase*2*np.pi))**4
    thread=band(dist,5,1.14)*(1-2*holes)
    return 32*thread-16*band(dist,2.7,.75)+18*band(dist,1,1.1)

def patch(a,k,i,j):
    # Mirror clean texture from the same raw atlas across projected hardware.
    tile=a.y[i-52:i+52,j-52:j+52]
    assert a.valid[i-52:i+52,j-52:j+52].all()
    u,v=np.where(k)
    return tile[abs(u%206-103),abs(v%206-103)]-tile.mean()

def body(a):
    spec=json.loads((work/'sections.json').read_text())
    a.seams=np.zeros_like(a.y)
    for name in ['Arm Hand Nail Chest','Trousers','Vest Trim','Band Wrap','Brass','Shoe Sole',
                 'Grip Sheath','Lace','Belt']:
        k=a.select(name)
        xyz=a.xyz[k]
        x,y,z=xyz.T
        u=abs(x)
        l=a.y[k]
        ao=a.ao[k]
        micro=a.high[k]
        p=a.paint[k].astype('f')
        if name=='Arm Hand Nail Chest':
            # Strip the projected second band, hair and brass, retaining pores on clean skin.
            clean=ramp01(p[:,0],165,190)*ramp01(p[:,2],93,125)
            hand=a.select('Hand Nail')[k]
            detail=(l-np.where(hand,159,162)).clip(-14,12)*.76+micro.clip(-7,7)*.32
            detail-=3*band(z,1403,58)
            arm=a.select('Arm')[k]
            clean*=1-arm*ramp01(z,1120,1192)
            clean*=1-a.select('Chest')[k]*ramp01(z,1370,1420)
            pores=.87*patch(a,k,514,1564)
            clean*=1-.65*hand
            tone=skin+((detail*clean+pores*(1-clean)-21*(1-ao))[:,None])
            tone+=hand[:,None]*[1,-2,-1]
            tone+=a.select('Nail')[k,None]*[7,-1,0]
            chest=a.select('Chest')[k]
            fade=ramp01(z[chest],1381,1427)
            tone[chest]=mix(tone[chest],throat(x[chest],y[chest],z[chest]),fade)
            a.add(k,tone,195,clean*.46)
        elif name=='Trousers':
            # Sample only the quiet fibre variation. Suppress the source fly, pockets and piping.
            grain=(micro.clip(-3,3)*.95+(l-36).clip(-4,4)*.52)*ramp01(l,43,38)
            grain*=1-ramp01(z,803,850)
            i,j=np.where(k)
            grain+=3.8*np.sin(i*1.12+.05*np.cos(j*.3))*np.sin(j*1.03+.16*np.sin(i*.17))
            crease=band(z,548,85)*np.sin(.159*z+.051*u+.039*y)*3.3
            crease+=band(z,182,43)*np.sin(.188*z-.086*u+.03*y)*3.7
            crease+=band(z,844,58)*np.sin(.091*z+.052*u)*2.1
            cloth=130+grain+crease-26*(1-ao)+2*np.sin(.018*z+.032*y)
            a.mask[k,0]=255
            a.add(k,cloth[:,None]*[1,1,1],221,.13*ramp01(l,42,37)*ramp01(z,850,803))
        elif name=='Brass':
            # Keep the irregular brushed surface. Let the actual stud domes catch light.
            metal=micro.clip(-15,15)*.59+(l-183).clip(-29,27)*.42
            metal+=6*np.sin(.34*z+.15*x)+3*np.sin(.19*x-.37*y)-62*(1-ao)
            studs=(u<105)&(z>1080)
            rim=edge('Brass','Vest Band Wrap Belt').query(xyz)[0]
            metal+=studs*8+18*band(rim,2.1,1.3)-18*band(rim,0,1.1)
            base=[171,124,63]+metal[:,None]*[1,1,.85]
            a.add(k,base,155,.31)
        elif name=='Lace':
            a.add(k,[69,37,21]+(micro.clip(-12,10)-21*(1-ao))[:,None],188,.4)
        elif name=='Grip Sheath':
            value=.73*patch(a,k,414,3302)+2*np.sin(.8*z+.2*x)-19*(1-ao)
            value+=a.select('Grip')[k]*5
            a.add(k,[46,33,26]+value[:,None],185,.03)
        else:
            clean=ramp01(l,96,60)*ramp01(l,15,30)
            grain=clean*(.9*micro.clip(-16,17)+.54*(l-40).clip(-18,20))
            repair=np.zeros_like(l)
            if name=='Vest Trim':
                repair=ramp01(u,103,84)*ramp01(z,1045,1110)*np.maximum(ramp01(y,75,92),ramp01(z,1410,1375))
                repair*=ramp01(u,38,53)+(1-ramp01(u,38,53))*ramp01(y,-62,0)
                repair=np.maximum(repair,ramp01(y,28,58)*ramp01(z,1420,1470)*ramp01(u,109,66))
            if name in ('Band Wrap','Belt'):
                repair=np.maximum(a.select('Band Belt')[k].astype('f'),ramp01(l,61,90))
            grain+=repair*(patch(a,k,414,3302)-grain)
            clean*=1-repair
            # Carry worn hide across the raw gold belt and the projected studs.
            wear=1.5*np.sin(.49*x-.35*y+.21*z)+1.2*np.sin(.17*z-.21*x)+1.4*np.sin(.57*z+.62*y)
            value=grain+wear-32*(1-ao)
            accent=np.zeros_like(l)
            if name=='Vest Trim':
                value+=np.where(a.select('Trim')[k],-7,1)
                # Keep the front lacing channels and the back seam distinct.
                paths=[r+[r[0]] for r in spec['armholes']]
                paths+=[[2552,2615,2654,2693,2732,2771,2810],
                        [2840,2897,2934,2971,3008,3045,3082]]
                paths+=[spec['neck'][-1]+[spec['neck'][-1][0]]]
                accent=seam(paths,xyz)
                rear=ramp01(y,59,105)*ramp01(z,1060,1078)
                accent+=rear*(band(u,6,1.1)*(17+13*np.cos(z))-band(u,1.4,1.2)*23)
            if name=='Band Wrap':
                paths=[]
                for n,(_,_,rows) in enumerate(spec['arms']):
                    for j in ([-8,-7,-4,-3] if n==0 else [6,7,-8,-7,-4,-3]):
                        paths.append(rows[j]+[rows[j][0]])
                accent=seam(paths,xyz,5.6)
                value+=np.where(a.select('Band')[k],-5,3)
            if name=='Belt':
                accent+=band(abs(z-1036.5),16,1.1)*(18+20*np.cos((x-y)*1.05))
                value-=11
            if name=='Shoe Sole':
                value-=a.select('Sole')[k]*23
                accent+=band(z,30,1.6)*(16+22*np.sin(.96*(y+x)))
            if name in ('Vest Trim','Band Wrap','Belt'):
                rim=edge('Brass','Vest Band Wrap Belt').query(xyz,distance_upper_bound=12)[0]
                accent+=12*band(rim,3,1.1)-23*band(rim,0,2.1)
            a.seams[k]=accent*.24
            base=[80,45,26]+(value+accent)[:,None]*[1,.86,.67]
            a.add(k,base,177,.49*clean)
        print(name,flush=True)
if __name__=='__main__':
    a=Paint('body')
    body(a)
    a.finish()
