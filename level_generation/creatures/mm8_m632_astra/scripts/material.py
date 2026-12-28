"""Direct 3D strokes on the sculpt, transferred to the locked per-corner atlases."""
import numpy as np
from numpy import sin,cos,pi,exp,arctan2
from scipy.ndimage import distance_transform_edt
from PIL import Image
from pose import P,pieces
assert (P/'work/uv/FROZEN').exists()
T=P/'textures'
def sat(v):return np.clip(v,0,1)
def line(a,width):return exp(-(a/width)**2)
def rgb(code):return np.array(list(bytes.fromhex(code)),float)
def mix(a,b,x):
    return a+(b-a)*sat(x)[:,None]
def mottling(x,y,z):
    # Smooth, aperiodic flecks, all evaluated in millimetres on both sides of any UV seam.
    def band(s):
        return (.36*sin(s*(.55*x-.62*y+z)+sin(.52*s*(x+y)))+.31*cos(s*(-x+.33*y+.62*z))
                +.27*sin(s*(.7*x+1.17*y+.38*z))+.25*sin(s*(.28*x+.37*y-1.6*z)))
    return band(.046),band(.202),band(.91),band(2.31)
def paint(i,field):
    name,col,k,v,f,w=pieces[i]
    _,c,s,h,x,y,z,d,ao,curv,tx,ty,tz=field.T
    t=arctan2(s,c);theta=arctan2(x,y)
    wide,m,fine,tooth=mottling(x,y,z)
    label=9;rough=.60;region=0
    base=rgb(col)
    metal=0*x
    spec=.06+0*x
    value=0*x
    gain=.35
    rim=sat(curv);pit=sat(-curv)
    if name in ('Scales','Hauberk','MailCuff'):
        count=30 if name=='MailCuff' else 64 if name=='Hauberk' else 72
        q=theta*count/(2*pi)
        course=z/(12 if name=='MailCuff' else 14)+.18*sin(theta*4)
        row=np.floor(course)
        u=(q+row*.5)%1-.5
        row+=(course-row+.42-.32*(2*((q+(row+1)*.5)%1-.5))**2>=1)
        u=(q+row*.5)%1-.5
        stamp=np.floor(q+row*.5)%count
        b=course-row+.42-.32*(2*u)**2
        lip=line(b-.1,.092)
        joint=line(b,.09)+line(.5-abs(u),.061)
        stud=line(.5-abs(u),.175)*line(course-row-.27,.18)
        # A scale is one casting. Scatter bronze by row and column, independent of wear.
        seed=stamp.astype(float)*12.987+row.astype(float)*78.233
        chip=(sin(seed)*43567.29)%1
        if name=='Hauberk':
            amount=.07+.39*line(row*14-713,90)
            shade=.44*sat((z-770)/99)+.43*line(x,118)*sat((y-53)/75)+.32*line(z-664,39)
        elif name=='Scales':
            amount=.15+.32*sat((536-row*14)/122)
            shade=.44*sat((z-476)/76)
        else:
            amount=.32+0*row
            shade=.26*line(z+95,16)
        bronze=(chip<amount).astype(float)
        base=mix(rgb('48474a'),rgb('88613b'),bronze)
        wear=sin(7.91*stamp+21.48*row)
        edge=lip*line(u-.13*wear,.28)+.69*stud
        value=18*wear+168*edge-47*joint+18*cos(5.3*u)-25*b+3*d+7*wide
        base=(base+value[:,None])*(1-sat(shade*.86))[:,None]
        value=0*x
        metal=.55+.17*sat(edge+.24*rim)
        spec=.44+.55*sat(edge+.18*rim)-.23*sat(joint)
        rough=.46+.13*sat(joint)-.15*sat(edge)
        gain=.57
    elif name in ('Bark','Yoke'):
        label=1;rough=.82
        # Dry flecks catch on the high side of short, broken ridges in the sculpt.
        raised=sat(.30*d+.24*m)
        flake=sat(3.4*(m+.36*fine+.23*tooth-.60))*raised
        base=mix(rgb('291f1f'),rgb('524236'),.44+.24*wide+.12*m)
        value=5.1*d+6*m+4*fine+77*flake-9*line(h-.1,.1)+7*rim
        spec=.085+raised*.11+.18*flake
        gain=.57
    elif name in ('Horn','Spike'):
        label=4;rough=.55
        if name=='Horn':
            base=mix(rgb('393031'),rgb('96805d'),.11+.52*line(h-.43,.24)+.19*cos(3*t+h))
            base=mix(base,rgb('191414'),sat((h-.58)*3.2))
            value=8*cos(t+.43*h)+3*cos(18*t+sin(5*h))+6*sin(46*h+sin(t*3))*sat(1-3*h)
            spec=.62-.31*h
        else:
            base=mix(rgb('594437'),rgb('c7ae86'),sat(h*3.1))
            value=6*cos(4*t)+9*sin(t+h)
            spec=.21+0*x
        gain=.12
    elif name in ('Beard','Hair','Plait','Moustache','Brow','Temple','Tail'):
        label=2;rough=.86
        # Broad fall of white hair, shadow between locks. Long strands follow the same
        # chest-space field on both sides of adjoining beard sections.
        depth=sat(1-ao)
        if name=='Beard':
            width=np.interp(z,[-266,-200,-107,16,130],[29,72,109,119,108])
            q=x*110/width+4*sin(.017*z+.033*x)+2*sin(z*.029-.057*x)
            lock=cos(q*.158+sin(.055*q))
            strand=sin(.91*q+1.3*sin(q*.2))+.70*cos(1.47*q-.4*sin(.022*z))
            wisp=cos(1.78*q+.48*sin(2*q))
        else:
            q=t+.064*sin(4*h+t*2)+.041*sin(13*h+4*t)
            if name=='Plait':q+=.38*h
            freq=37 if name=='Hair' and len(v)>50 else 9
            lock=sin(freq*.48*q+1.2*sin(3*t-6*h))
            strand=sin(1.69*freq*q+2*sin(3*t+5*h))+.58*cos(2.8*freq*q-2.6*h)
            wisp=cos((freq*3+3)*q+2*sin(6*h))
        trough=sat(.55*depth+.22*(1-lock)+.04*pit)
        base=mix(rgb('e3ded2'),rgb('928ca3'),trough*.76)
        value=10*strand+6*wisp+3*d-9*line(lock+1,.18)
    elif name.startswith(('Boot','Shaft')):
        label=2;rough=.91
        toe=name.startswith('Boot')
        angle=arctan2(x,(y-55)*.65) if toe else theta
        length=.7*y-.85*z if toe else -z
        side=1 if name.endswith('L') else -1
        sweep=angle+.082*sin(3*angle+.018*length+side)+.035*sin(.051*length-4*angle)
        u=15*sweep+1.1*cos(5*angle+.21*side)
        plume=sin(41*sweep+.019*length)+.72*cos(58*sweep-2*cos(5*angle)+.43*m)+.57*sin(75*sweep+.51*fine)
        # Short tufts split at the end of each curl. Darken under the overhanging cuff.
        v=length+18*sin(7*angle)+12*sin(4*angle+side)+5*cos(11*sweep)
        tip=(v-11*cos(u))*.064
        under=sat(.5-.6*cos(tip+.31*m))
        whorl=sweep+.057*cos(tip+.28*wide+side)+.017*m
        fibres=sin(92*whorl)+.72*sin(123*whorl+1.6*wide)+.55*cos(66*whorl-.25*tooth)
        base=mix(rgb('281d1b'),rgb('6c5041'),.40+.16*wide+.09*cos(u)-.18*under)
        short=sin(.097*v+.7*sin(4*sweep)+cos(.071*length))
        value=2*m+2*fine+1.6*d+1.5*plume+5*fibres+5*cos(2*u+tip)+10*short+6*sin(3*tip+.97*sin(u)+.5*fine)
        base*=.59
        if toe:value-=14*sat((-z-46)/22)
    elif name.startswith(('Biceps','Palm','Leg')) or name in ('Face','Nose','Lid','Cheek','Lip'):
        label=1;rough=.81
        face=name in ('Face','Nose','Lid','Cheek','Lip')
        skin=mix(rgb('753728'),rgb('b7633d'),.58+.21*wide+.18*m)
        cool=sat(.28-.12*d-.36*wide-.18*m)
        base=mix(skin,rgb('783734'),cool)
        value=10*wide+9*m+8*fine+5*tooth+6*d
        if face:
            hot=line(z+9,17)*line(abs(x)-53,23)
            eye=line(z-20,14)*line(abs(x)-48,31)
            furrow=line(z-5-.023*(abs(x)-60)**2,2.4)*line(abs(x)-61,23)
            rouge=line(z+13,19)*line(x,25)
            freckles=sat((fine+tooth*.35-.44)*4)
            base=mix(base,rgb('d26742'),hot*.61+rouge*.54)
            base=mix(base,rgb('582b2b'),eye*.64)
            if name=='Lip':base=rgb('973f38')
            value+=13+14*hot+9*rouge-21*furrow-18*freckles+3*d
            # Sunburn at the nose and split lines under the eyes.
            value+=15*line(x,11)*line(z+2,29)-22*line(z+25,6)*line(abs(x)-17,11)
        elif name.startswith('Palm'):
            # Finger pads, worn nails, half moons and fine creases on the pads.
            value+=6*line(y+24,15)+6*d
            tip=0
            for j in range(5):
                ring=v[127+j*43+5*6:127+j*43+6*6]
                center=ring.mean(0)
                xx=(x-center[0])*(1 if name[-1]=='L' else -1)
                yy,zz=y-center[1],z-center[2]
                if j:uu,nn=xx*.87+yy*.49,yy*.87-xx*.49
                else:uu,nn=yy,-xx
                nail=(uu/10)**2+(zz/7)**2
                tip=np.maximum(tip,sat((1.2-nail)*4)*sat((nn-5)/4))
                value-=25*line(nail-1.24,.25)*sat((nn-6)/5)
            base=mix(base,rgb('cd9074'),tip)
            value-=16*line(sin(x*.23+y*.13+z*.09),.17)*sat((y-1)/14)
            label=np.where(tip>.5,4,1)
        else:
            outside=x*(1 if name.endswith('L') else -1)
            base=mix(rgb('592b22'),rgb('8d442e'),.58+.13*wide+.11*m+.22*cos(theta-.24))
            value=2.2*m+1.7*fine+1.5*tooth+2.8*d-11*line(z+236-.18*outside,5)*line(y-59,36)
            gain=.34
            if name.startswith('Biceps'):
                # Purple fabric between the armhole and the undercut of the hide.
                edge=z+141+3*sin(theta*4)+wide*2
                cloth=sat(edge*.32+.5)
                base=mix(base,rgb('796584'),cloth)
                value+=cloth*(7*sin(theta*7+.06*z))-22*line(edge,3)+19*line(edge-5,2)
                region=np.where(cloth>.4,3,0)
                label=np.where(cloth>.4,8,label)
    elif name in ('Eye','Iris','Pupil','Spark'):
        label=6;rough=.18
        value=3*fine
        if name=='Iris':
            angle=arctan2(z-21,abs(x)-45)
            base=rgb('956538')
            value+=23*sin(12*angle)+19*cos(18*angle)
        if name=='Eye':value+=10-56*line(z-30,7)
        if name=='Spark':value+=28
        if name=='Pupil':base=rgb('150e15')
    elif name in ('Mouth','Nostril'):
        label=7;rough=.72;base=rgb('281421');value=2*m
    elif name in ('Apron','Mantle','Sleeve','Flight'):
        label=8;rough=.90
        light=name in ('Apron','Flight')
        base=rgb('d0bf99') if light else rgb('72587c')
        region=1+int(light) if light and name!='Flight' else 0 if light else 3
        value=4.8*d+3*sin(.17*x+.3*sin(.05*z)) if light else 5*d+7*cos(theta*7+.06*z)
        gain=.27
        if name=='Mantle':
            value=3.0*d+4*wide+1.6*m-7*sat((z-441)/67)
            gain=.20
        if name=='Apron':
            value=2.8*d+5*wide+3*m-21*sat((408-z+17*wide)/68)-9*sat(-m-.2)
        if name=='Sleeve':
            value+=13*line(h-.68,.073)-17*line(h-.55,.046)
    elif name.startswith(('Belt','Bracer','Neck','Quarrel')) and name!='BeltStud':
        label=8;rough=.75
        bracer=name.startswith('Bracer')
        if bracer:region=1;base=rgb('4e9f58')
        if bracer:
            edge=np.minimum(-46-z,z+199)
            worn=line(edge-11-1.6*m,3)*sat(.8+.41*wide+.16*fine)
            spots=sat(2.36*(.23*wide-m+.18*fine-.62))
            cuts=0
            for angle,height,slope in [(.5,-135,.38),(.64,-141,.3),(-1.2,-166,-.9),(1.6,-95,-.71),(-.28,-83,.18),(2.6,-132,.66)]:
                u=sin(theta-angle)*56
                cuts+=line(z-height-slope*u+.42*m,1.35)*line(u,18)
            value=17*cos(theta-.4)+10*wide+6*m+3*fine+39*worn+46*cuts-27*spots-15*line(edge-6,3)
            gain=.24
            rough=.64+.05*m-.074*worn-.09*cuts
            spec=.11+.08*worn+.05*cuts
        else:
            edge=abs(abs(z-608)-61)
            base=rgb('3d271e')
            value=9*wide+4*m-17*line(edge,2.4)+14*line(edge-4,2)+6*sin(7*theta+.028*z)
            gain=.29
            if name=='Belt':
                # Double row of small inset rivets around a dark leather strap.
                dist=np.hypot((theta*30/(2*pi)%1-.5)*40,abs(z-608)-38)
                stud=sat((7-dist)*1.3)
                base=mix(base,rgb('876444'),stud)
                value+=stud*(32*line(dist-3,1.9)-16)-23*line(dist-8,2)
                metal=.56*stud;spec+=.42*stud;rough-=.24*stud
    elif name=='Stock':
        label=10;rough=.76
        run=(z+.72*x+2.6*sin(.021*y+z*.17)+.7*cos(.031*y+.66*x)+.13*m)
        knot=np.hypot((y-237)*.38,z+2)
        grainline=sin(.91*run+.85*cos(.6*run)+3*line(knot,14))
        rubbed=line(y,77)+line(y-300,54)
        base=mix(rgb('ba8050'),rgb('ebc589'),.48+.38*rubbed+.15*grainline)
        value=12*wide+5*fine+5*tooth+19*grainline+8*sin(2.53*run)+15*cos(knot*1.3)*line(knot,23)
        value+=8*line(abs(x)-18,1.9)-19*line(z-21,3.6)*line(x,8)
    elif name=='String':
        base=rgb('453443');label=8;rough=.85;value=13*cos(3*t+87*h)
    else:
        bright=name in ('RimR','RimL')
        if bright:region=2
        if name in ('Ring','BeltStud','Boss','Ferrule','Limb','Nock','Tie','Rail','Butt','StudL','StudR','Point'):
            dark=name in ('BeltStud','StudL','StudR','Ring')
            base=mix(rgb('503629'),rgb('ad8756'),.42+.2*wide) if dark else mix(rgb('775331'),rgb('d9b477'),.64+.23*wide)
            value=13*cos(3*t+.57*wide)+6*m+11*cos(t+1.8)
            rough=.47-.055*cos(t)+.028*wide
            spec=.48+rim*.27;metal=.59+.10*rim
        if name in ('Helm','Comb','Rim','Guard','Socket'):
            peen=sin(x*.28+.64*cos(y*.24)+.6*m)+cos(z*.32+x*.07+sin(y*.35))
            across=theta+.003*z+.055*sin(.031*y+.08*z)
            roll=cos(3*across)+.65*cos(5*theta-.009*z)
            wear=line(abs(x)-29,16)*line(z-147,53)+.48*rim
            cuts=0
            for height,slope,start in [(139,.53,56),(146,.57,50),(112,-.89,-38),(77,.25,90),(154,-.6,-71)]:
                cuts+=line(z-height+slope*(x-start),1.1)*line(x-start,24)
            base=mix(rgb('392516'),rgb('302d2e'),.48+.38*wide-.67*pit)
            value=9*roll+2.7*peen+4*m+6*wide+9*wear+83*cuts+12*rim
            if name=='Helm':value+=5*line(z-148,55)-17*line(z-91,9)
            if name=='Rim':value+=25*line(z-59,2)+18*line(z-87,2)-16*line(z-64,1.8)
            if name=='Guard':value+=24*line(x,6)-15*line(abs(x)-14,3)
            gain=.11
            spec=.35+.55*sat(.63*wear+cuts+rim)-.22*pit
            metal=.61+.09*sat(wear+cuts)-.08*pit
            rough=.50+.04*wide-.14*sat(wear+cuts+rim)
        if name=='Pin':base=rgb('4f3625')
        if name=='Ring':
            value+=18+28*cos(2*t+.45)+13*sin(11*h)+12*rim
            spec=.76+.13*rim
        if bright:
            value=6*cos(4*t)+3*d+7*wide+4*m-21*sat(-m+.2*wide)
            gain=.15
    body=base+np.broadcast_to(value,(len(x),))[:,None]
    # Paint the bright lip and deep cut from signed curvature. A stop on the contact shade
    # keeps white hair and eyes legible under the iron rim.
    soft=label if np.isscalar(label) else 0
    accent=.85
    if name.startswith(('Boot','Shaft','Bracer','Biceps','Leg')) or soft==2:accent=.075
    if name in ('Bark','Yoke','Helm','Comb','Rim','Sleeve','Horn','Spike','Belt'):accent=.25
    body+=(26*rim-31*pit)[:,None]*accent
    strength=.24 if name in ('Brow','Face','Nose','Iris','Pupil','Spark','Eye','Lid','Cheek','Beard','Hair','Temple','Plait') else .43
    if name=='Beard':strength=.07
    if name.startswith('Bracer'):strength=.04
    body*=1-strength*(1-ao[:,None])
    rough=np.clip(rough-.058*rim+.055*pit,.13,.98)
    rough=np.where(metal>.45,np.clip(rough,.35,.60),rough)
    if name.startswith('Bracer'):rough=np.clip(rough,141/255,178/255)
    normal=np.stack([tx,ty,tz],1)
    if name.startswith(('Boot','Shaft')):gain=.19
    elif soft==2:gain=.115
    normal[:,:2]*=gain
    normal/=np.maximum(np.linalg.norm(normal,axis=1,keepdims=True),.01)
    return np.column_stack([body.clip(9,251),127.5*(1+normal),sat(spec)*255,rough*255,metal*255,np.broadcast_to(label,x.shape),np.broadcast_to(region,x.shape)])
def compose(q,base):
    b=np.load(P/'work/tmp'/f'{q}Bake.npz')
    field,pix,size=b['field'],b['pixels'],int(b['size'])
    groups=field[:,0].astype(int)
    out=np.zeros((size**2,11),np.uint8)
    times=np.unique(groups)
    assert np.all(groups[:-1]<=groups[1:])
    for i in times:
        a,z=np.searchsorted(groups,[i,i+1])
        values=paint(i,field[a:z])
        assert np.isfinite(values).all()
        out[pix[a:z]]=np.rint(values).astype('u1')
    out=out.reshape(size,size,11)
    label=out[:,:,9]
    assert np.count_nonzero(label)==len(pix)
    nearest=distance_transform_edt(label==0,return_distances=False,return_indices=True)
    full=out[tuple(nearest)]
    for j,key in enumerate(['basecolor','normal','orm']):
        Image.fromarray(full[:,:,j*3:j*3+3]).save(T/f'{base}_{key}.png')
    Image.fromarray(label).save(T/f'{base}_material_classes.png')
    if q=='Body':
        mask=(full[:,:,10:11]==np.arange(1,4)).astype('u1')*255
        Image.fromarray(mask).save(T/'mm8_m632_region_mask.png')
    print(q,len(pix),np.bincount(label.ravel()),'base median',np.median(full[:,:,:3],axis=(0,1)),flush=True)
if __name__=='__main__':
    T.mkdir(exist_ok=True)
    for q,base in [('Head','mm8_m632_head'),('Body','mm8_m632'),('Bow','mm8_m632_crossbow_astra')]:compose(q,base)
