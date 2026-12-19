"""Resection the Astra portrait loops for the short-haired sorcerer. Work down from the crown."""
from mesh import *

def shape(neck,rows,ids,front,back,low):
    hair={i for f,t in zip(F,parts) if t=='Hair' for i in f}
    for i,v in enumerate(V):
        x,y,z=v
        a=abs(x)
        d=1800-z
        # The back view ends well above the jaw. Tuck the return inside the high collar.
        occ=np.clip((y+27)/58,0,1)
        rear=occ*occ*(3-2*occ)
        half=np.interp(d,[0,50,100,150,168,190,215,240,270],[.96,.97,.94,.88,.84,.83,.76,.72,.72])
        scale=np.interp(d,[0,60,115,145,185,211,240,273],[.92,.93,.905,.94,.896,.83,.74,.66])
        side=np.clip((a-48)/28,0,1)
        width=scale+(half-scale)*side*np.clip((y+45)/40,0,1)
        depth=np.interp(d,[0,28,58,65,101,120,155,183,208,235,255,273],
                            [0,20,43,59,93,110,146,174,191,207,219,237])
        # Blend the widow's peak into the receding temples.
        depth-=np.clip(1-abs(d-64)/34,0,1)*min(1,a/36)*10
        depth-=rear*np.interp(d,[0,114,160,197,245,273],[0,0,9,24,43,54])
        depth-=side*np.clip((d-182)/62,0,1)*np.clip((y+93)/64,0,1)*14
        depth-=np.clip((d-210)/62,0,1)*np.clip((-y-70)/36,0,1)*min(1,a/48)*14
        b=np.interp(y,[-155,-146,-137,-123,-111,-90,-50,-15,15,50,95],[-129,-114,-108,-97,-86,-67,-36,12,34,65,101])
        b-=6*exp(-((d-233)/30)**2-((y+141)/24)**2)
        b+=7*exp(-((d-235)/40)**2-((y+89)/30)**2)
        b-=7*exp(-((d-49)/26)**2-((y+122)/30)**2)
        b-=5*exp(-((d-175)/29)**2-((y+112)/23)**2-((a-52)/22)**2)
        width*=1-.12*exp(-((d-180)/66)**2)*np.clip((y+8)/42,0,1)
        b-=max(0,d-153)*rear*.24
        # The ear is level with the eye, framed by a close temple.
        ear=exp(-((y+12)/35)**4-((d-153)/43)**4)
        width+=.112*ear
        depth-=8*ear
        b+=6.5*ear
        b+=9*exp(-((d-232)/33)**2-((y+148)/25)**2)
        b-=5*exp(-((d-153)/10)**2-((abs(x)-12)/6)**2)
        depth-=4.2*exp(-((d-110)/6)**2-((abs(x)-41)/16)**2)
        v.xyz=(x*width,b-12,1695-depth)
    for k in [marks['corner'],marks['corner_R']]:
        V[k].z+=1.55
    # Carry the cheekbones forward and hold a broad plane down into the jaw.
    for v in V:
        x,y,z=v
        v.x+=np.sign(x)*5.5*exp(-((abs(x)-45)/18)**2-((y+84)/33)**2-((z-1530)/42)**2)
    def both(k,x,y,d):
        V[k]=Vector((x,y,1695-d))
        V[ids[k]]=Vector((-x,y,1695-d))
    for j,k in enumerate(back[-8:]):
        a=j*pi/14
        both(k,62*cos(a),23+40*sin(a),167+20*sin(a))
    for j,start in enumerate(low):
        for i in range(8):
            a=i*pi/14
            both(start+i,(60-2.8*j)*cos(a),15-j*3+(44+j)*sin(a),174+j*8+(13-1.6*j)*sin(a))
    for k in neck[:15]:
        x,y,z=V[k]
        both(k,x*.91,y-.05*(y+60),1695-z+4)
    for j in range(19,26):
        k=rows[j][-1]
        both(k,62-(j-19)*1.6,-14+(j-19)*1.4,177+(j-19)*5)
    for j in range(18,26):
        for k in rows[j][-5:-1]:
            x,y,z=V[k]
            both(k,x,y,z*-1+1695)
    # Round off the cheek boundary and narrow the lower beard towards its point.
    fair([i for i,v in enumerate(V) if abs(v.x)>42 and v.z<1529 and v.y<22],.42,3)
    fair([i for i,v in enumerate(V) if v.y>16 and v.z<1565],.42,4)
    fair([i for i in hair if V[i].z>1560],.37,3)
    for k in hair:
        v=V[k]
        x,y,z=v
        v.x*=1-.08*exp(-((z-1514)/52)**2)*np.clip((y-10)/40,0,1)
        if z>1610:
            v.z+=3.8*exp(-((y+62)/40)**2-((z-1670)/40)**2)
    for k in range(688,699):
        x,y,z=V[k]
        both(k,x,y,39+21*exp(-(x/22)**2)+4*(x/46)**4)
    fair([i for i,v in enumerate(V) if abs(v.x)>20 and v.z<1498 and v.y<-52],.44,4)
    for i,v in enumerate(V):
        x,y,z=v
        v.z+=min(1,abs(x)/42)*7*exp(-((z-1474)/24)**2)
        v.x*=1-.108*exp(-((z-1494)/32)**2)
        if y<-75 and z<1512:
            v.y-=6*exp(-((z-1475)/23)**2-((y+110)/22)**2)
    for k in (marks['corner'],marks['corner_R']):V[k].z+=.4

    for i,v in enumerate(V):
        x,y,z=v
        a=abs(x)
        d=1695-z
        # Round the nose, raise the alae, expose a little less of the upper eyelids.
        v.y+=1.3*exp(-((d-142)/11)**2-((a-14)/9)**2-((y+118)/28)**2)
        v.z-=3.9*exp(-((d-146)/13)**2-((y+138)/12)**2)
        v.y-=3*exp(-((d-103)/19)**2-((y+116)/17)**2)
        v.y-=3*exp(-((d-112)/9)**2-((a-30)/18)**2-((y+95)/17)**2)
        v.z+=(-3.3+6*min(1,a/43))*exp(-((d-96)/7)**2)*np.clip((-y-60)/28,0,1)
        if d<99:
            v.y-=4*exp(-((d-43)/14)**2-((y+105)/20)**2)
        # Crown height, full occiput and a receding temple.
        v.y+=10*exp(-((d-92)/53)**2-((y-77)/47)**2)
        if i in hair and d<130:
            v.x*=1+.04*exp(-((d-45)/26)**2)
        v.x*=1-.09*exp(-((d-132)/46)**2-((y-51)/35)**2)
        v.x+=np.sign(x)*5*exp(-((y-6)/28)**2-((d-142)/32)**2-((a-73)/15)**2)
        # Corners of the beard return upwards behind the angle of the jaw.
        if d>145:
            t=np.clip((d-149)/46,0,1)
            v.z+=t*(14*exp(-((y+4)/44)**2)-5*exp(-((y+110)/23)**2))
            v.x*=1-.08*t*np.clip((y+84)/45,0,1)
            v.y+=7*t*exp(-((y+128)/19)**2)
            v.y-=13*t*exp(-((d-229)/14)**2-((y+103)/25)**2)
    for k in (marks['jaw_neck'],):
        V[k].z+=11
    fair([i for i,v in enumerate(V) if v.z<1510 and v.y>-92],.38,4)
    for j,(f,t) in enumerate(zip(F,parts)):
        x,y,z=sum((V[k] for k in f),Vector())/len(f)
        d=1695-z
        if t in ('Beard','Hair','Face','Neck') and d>113:
            if y>-9 and d>168: parts[j]='Neck'
            elif y<-12 and d>115:
                edge=np.interp(abs(x),[0,12,23,30,39,48,57,62,69],[157,159,165,171,187,172,147,122,110])
                parts[j]='Beard' if d>edge else 'Face'
                if abs(x)<21 and 175<d<188:parts[j]='Face'
    # Soften the angular border of the beard.
    for _ in range(3):
        edges={}
        for f,t in zip(F,parts):
            for i,j in zip(f,f[1:]+f[:1]):
                edges.setdefault(tuple(sorted((i,j))),set()).add(t)
        line={}
        for (i,j),tags in edges.items():
            if tags=={'Face','Beard'}:
                line.setdefault(i,[]).append(j)
                line.setdefault(j,[]).append(i)
        for k,r in line.items():
            if len(r)==2 and 23<abs(V[k].x)<66:
                V[k]=V[k].lerp((V[r[0]]+V[r[1]])*.5,.37)

    # A high hairline rising out of the brow, deliberately short behind both ears.
    for i,v in enumerate(V):
        x,y,z=v
        a=abs(x)
        d=1695-z
        v.y+=18*exp(-((d-40)/40)**4)*np.clip((-y-12)/80,0,1)
        v.y+=9*exp(-((d-78)/90)**2)*np.clip((y-28)/57,0,1)
        if i in hair:v.x*=1+.04*exp(-((d-118)/47)**2)
        v.x*=1-.045*exp(-((d-43)/34)**2)
        v.z+=5*exp(-((d-107)/33)**2-((y-8)/42)**2)*np.clip((a-45)/25,0,1)
        v.y-=5*exp(-((d-118)/32)**2-((y-7)/40)**2)*np.clip((a-38)/29,0,1)
        v.z-=4.6*exp(-((d-233)/19)**2-((y+94)/28)**2)
        v.y-=2.2*exp(-((d-150)/13)**2-((y+117)/15)**2)
        v.y-=3*exp(-((d-170)/8)**2-((y+128)/12)**2)
        v.y-=4.3*exp(-((d-150)/14)**2-((y+135)/8)**2)
        v.x*=1+.065*exp(-((d-170)/29)**2-((y+69)/64)**2)
        v.x+=np.sign(x)*2.2*exp(-((d-117)/29)**2-((y-9)/27)**2)*np.clip((a-64)/12,0,1)
        # Fill the ridge beneath the brow without a glabellar furrow.
        v.y-=3.5*exp(-((d-96)/7)**2)*np.clip((-y-65)/27,0,1)
    for k in (marks['corner'],marks['corner_R']):V[k].z+=.4

    for i,v in enumerate(V):
        x,y,z=v
        a=abs(x)
        d=1695-z
        v.y-=6.5*exp(-((d-79)/24)**2-((y+99)/24)**2)
        v.y-=5.9*exp(-((d-120)/18)**2-((y+120)/21)**2)
        v.y+=2.6*exp(-((d-142)/22)**2-((y+116)/15)**2)
        v.y-=6*exp(-((d-164)/10)**2-((y+129)/16)**2)
        v.y+=6*exp(-((d-115)/46)**2-((y-95)/32)**2)*(-1)
        v.y+=7*exp(-((d-108)/18)**2-((y+99)/24)**2)*min(1,a/18)
        v.y-=8*exp(-((d-147)/30)**2-((y-1)/23)**2)*np.clip((a-47)/14,0,1)
        v.x*=1-.056*exp(-((d-177)/16)**2-((y+111)/35)**2)
        v.z+=1.3*exp(-((d-177)/21)**2-((y+111)/35)**2)
        v.x+=np.sign(x)*2.8*exp(-((d-153)/25)**2-((y-6)/28)**2)*np.clip((a-47)/14,0,1)
    fair([i for i,v in enumerate(V) if 49<abs(v.x)<85 and -14<v.y<32 and 1531<v.z<1597],.23,1)

    for i,v in enumerate(V):
        x,y,z=v
        a=abs(x)
        d=1695-z
        v.y+=3.8*exp(-((d-96)/16)**2-((y+83)/31)**2)*min(1,a/35)
        v.z-=2.3*exp(-((d-96)/13)**2-((a-54)/15)**2-((y+78)/21)**2)
        v.y+=4*exp(-((d-148)/9)**2-((y+130)/16)**2)*min(1,a/9)
        v.z+=2.6*exp(-((d-148)/10)**2-((y+142)/12)**2)
        v.y+=6.2*exp(-((d-171)/4)**2-((y+132)/9)**2)
        v.y-=4.5*exp(-((d-181)/11)**2-((y+118)/9)**2)
        v.y-=3*exp(-((d-210)/12)**2-((y+128)/18)**2)
        v.z-=3*exp(-((d-210)/12)**2-((y+128)/18)**2)
        v.z+=1.6*exp(-((d-188)/8)**2-((y+117)/17)**2)

    # A forward-facing helix should show on either side of the cheeks in the frontal portrait.
    for i,v in enumerate(V):
        x,y,z=v
        a=abs(x)
        d=1695-z
        f=np.clip((a-58)/20,0,1)*exp(-((y-1)/31)**4-((d-133)/32)**4)
        v.x+=np.sign(x)*(3.1+.19*y)*f
        v.y-=2.2*f*np.clip((a-66)/15,0,1)
        if i in hair:v.x*=1-.031*exp(-((d-53)/32)**2)
        v.z+=3.8*exp(-(x/5.6)**2-((d-172)/4.2)**2-((y+129)/5.7)**2)
    for j,(f,t) in enumerate(zip(F,parts)):
        x,y,z=sum((V[k] for k in f),Vector())/len(f)
        if t=='Face' and y<-90 and 8<abs(x)<33 and abs((1695-z)-161-.58*abs(x))<6:
            parts[j]='Beard'

    # A shallow cupid's bow under the moustache. Keep the centre clear of the seam.
    for j,k in enumerate(range(marks['lip_top'],marks['lip_top']+6)):
        both(k,[0,3.3,6.4,9.1,11.8,15.0][j],[-125,-125.3,-125,-124,-123.7,-122.7][j],
             1695-[1526.3,1526.8,1527,1526.1,1524.9,1524.1][j])
    for j,k in enumerate(range(marks['moustache'],marks['moustache']+6)):
        both(k,[0,3.6,6.4,9.1,11.8,15.1][j],[-127.6,-127.6,-127,-126.1,-124.9,-123.7][j],
             1695-[1530,1530.2,1530.8,1530.2,1529.4,1527.7][j])
    for v in V:
        if v.z>1531 and v.y<-125:
            v.y+=3.8*exp(-((v.z-1534)/3.6)**2-(v.x/10)**2)

    # Separate the returning upper helix from its root.
    for i,dx in enumerate([-.48,-.62,-.82,-.71,-.4,-.14]):
        k=marks['concha']-80+10+i
        x,y,z=V[k]
        both(k,x+dx,y+(.42*dx if i<=2 else 0),1695-z-.7*dx)
