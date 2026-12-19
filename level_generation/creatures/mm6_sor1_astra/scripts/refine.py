"""Sorcerer portrait. Measurements in millimetres, front towards negative Y."""
from mesh import *

def finish_head(rows,ids):
    hair={i for f,t in zip(F,parts) if t=='Hair' for i in f}
    for i,v in enumerate(V):
        x,y,z=v
        a=abs(x)
        s=np.sign(x)
        # Keep the zygoma, hollow below. Carry the mandible forward of the ear.
        if y<0 and a>12:
            side=exp(-((a-48)/25)**4)
            v.y-=side*4*exp(-((z-1565)/16)**2)*exp(-((y+73)/34)**2)
            v.x+=s*side*(2.5*exp(-((z-1564)/17)**2)-2.4*exp(-((z-1535)/18)**2))
            jaw=exp(-((z-1494)/17)**2-((y+49)/25)**2)
            v.x+=s*min(1,(a-12)/23)*(16*jaw+1.5*exp(-((z-1502)/26)**2-((y+80)/20)**2))
            v.z-=4.2*exp(-((z-1496)/18)**2-((a-51)/17)**2-((y+46)/28)**2)
        if z<1495 and y<-65:
            v.x*=1+.34*exp(-((z-1459)/13)**2)
            v.z+=5*exp(-((z-1455)/10)**2)
        # Shorter tip, bridge and wings of the nose.
        if y<-93:
            v.y+=6.3*exp(-((y+143)/15)**2-((z-1549)/13)**2)
            v.z+=2.5*exp(-((y+143)/16)**2-((z-1546)/12)**2)
            v.y-=2.7*exp(-((z-1570)/10)**2-((y+125)/22)**2-(x/9)**2)
            v.x+=s*1.6*exp(-((z-1549)/9)**2-((a-14)/6)**2)
            v.y-=2.7*exp(-((z-1549)/7)**2-((a-16)/7)**2)
            v.x*=1-.052*exp(-((z-1520)/12)**2-(a/25)**4)
            v.y-=4*exp(-((z-1534+.63*a)/6)**2-((a-21)/12)**2)
        if i in hair:
            v.x*=1-.057*exp(-((z-1594)/24)**2)+.015*exp(-((z-1620)/20)**2)
            v.y-=9*exp(-((z-1657)/18)**2-((y+89)/21)**2)
            v.z+=4*exp(-((z-1674)/20)**2-((y+66)/33)**2)
        # An upswept continuous orbit. Move the entire lid margin with the cornea.
        if y<-68 and 12<a<52:
            f=exp(-((a-31)/16)**4-((z-1584)/7)**4)
            v.z+=f*((1584-z)*.16-1.15)
            v.y+=f*2.25
    for j,k in enumerate(rows[2][3:11]):
        z=[1592,1591.8,1592.6,1594,1596,1598,1599,1596][j]
        for l in [k,ids[k]]:
            V[l].z=z
            V[l].y-=1.8
        if 0<j<7:
            b=marks['brow_start']+j-1
            for l in [b,ids[b]]:
                V[l].z=z+[0,6.6,7.6,7.5,6.9,5.9,3.8,0][j]
                V[l].y-=1.8
    for i,(f,tag) in enumerate(zip(F,parts)):
        if tag not in ('Face','Beard','Hair','Neck'):continue
        x,y,z=sum((V[k] for k in f),Vector())/len(f)
        a=abs(x)
        if y<-20 and z<1580 and y<-32+max(0,a-42)*1.8:
            edge=np.interp(a,[0,9,16,24,30,39,50,59,65],[1539,1537,1535,1532,1526,1507,1516,1544,1576])
            if a<16 and 1509<z<1516 and a>11:edge=1517
            parts[i]='Beard' if z<edge else 'Face'
        if tag=='Neck' and y<-29 and 1472<z<1508 and a>28:parts[i]='Beard'
    # Fit the junction from the moustache to the sideburn.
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
            if len(r)==2 and 20<abs(V[k].x)<66:
                V[k]=V[k].lerp((V[r[0]]+V[r[1]])*.5,.35)
    # Smooth the sides and let the front hairline rise sharply from a central peak.
    fair([i for i in hair if 1595<V[i].z<1660 and abs(V[i].x)>65],.32,3)
    for k in range(688,699):
        for i in {k,ids[k]}:
            a=abs(V[i].x)
            V[i].z=1633+min(1,a/31)*19+3*sin(a/13)

    # Round the turn where the upswept forelock flows back into the crown.
    for i in hair:
        x,y,z=V[i]
        V[i].y-=3.9*exp(-((y+97)/16)**2-((z-1657)/12)**2)
    fair([i for i in hair if 1664<V[i].z<1676 and V[i].y<-76],.36,2)

    for i in hair:
        x,y,z=V[i]
        t=exp(-((abs(x)-33)/19)**2-((y+93)/21)**2)
        V[i].y+=t*(1.9*exp(-((z-1651)/6)**2)+1.4*exp(-((z-1666)/3.2)**2))
        V[i].z+=t*3.1*exp(-((z-1674)/4.3)**2)

    # Round the crown and taper the locks at the nape, staying inside the height envelope.
    for i in hair:
        x,y,z=V[i]
        f=np.clip((z-1594)/50,0,1)
        phi=np.arctan2(x,max(1,z-1580))
        wave=cos(17.6*phi+.018*y+.54*sin(.04*y+phi))
        back=np.clip((y-39)/34,0,1)
        nape=cos(.225*x+.76*sin(.073*x+.04*z))
        relief=1.94*((1-back)*wave+back*nape)
        v=V[i]
        v.x+=f*(-.031*x+relief*sin(phi))
        v.x+=x*(.065+.032*exp(-((z-1636)/24)**2))*np.clip((y+23)/52,0,1)*np.clip((z-1510)/42,0,1)
        v.x+=np.sign(x)*4.3*exp(-((z-1660)/19)**2)*np.clip((abs(x)-36)/16,0,1)
        v.z+=back*6.3*exp(-((z-1665)/35)**2)
        v.z+=f*(-9*(x/80)**2+relief*cos(phi)+5*exp(-((y+64)/26)**2-((z-1674)/20)**2))
        v.y+=back*relief
        v.z-=back*exp(-((z-1512)/29)**2)*(2.4+3.1*nape)
    for i,face in enumerate(F):
        if parts[i]!='Beard':continue
        x,y,z=sum((V[k] for k in face),Vector())/len(face)
        if z<1490 and y>-56-abs(x)*.25+(z-1474)*.68:parts[i]='Neck'
