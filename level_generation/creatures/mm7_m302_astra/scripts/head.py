"""Portrait and hanging cloth, evaluated by shape.py."""
# Profile from chin to brow. Set the sockets back under the brow shelf.
def face(i,t,x,y,z):
    if cos(t)>0:
        u=abs(x)
        z+=11*sin(t*2)**2-19*exp(-((y-1145)/15)**2-((u-42)/26)**2)
        z+=6*exp(-((y-1122)/14)**2-((u-64)/19)**2)
    return x,y,z
upright('face','skin',[(y,0,z,a,r) for y,z,a,r in [(1026,81,39,55),(1040,80,74,89),(1070,74,90,103),
       (1090,67,94,108),(1112,59,99,96),(1128,57,104,97),(1145,55,104,96),(1156,55,104,101),
       (1168,55,104,107),(1182,52,102,105),(1204,48,100,94),(1241,53,79,80)]],24,h,face)
upright('nose','skin',[(y,0,z,a,r) for y,z,a,r in [(1092,0+198,8,11),(1097,192,17,26),(1105,185,23,37),(1116,179,22,40),(1131,167,18,33),(1147,158,15,24),(1163,151,14,19),(1179,146,11,11)]],14,h)
for s in [-1,1]:
    def sweep(tag,mat,pts,n=7,w=h):
        cord(tag,mat,[(x*s,*p) for x,*p in pts],n,w)
    oval('nose','skin',(s*20,1107,170),(13,12,17),h)
    oval('nares','dark',(s*19,1100,183),(8,3,5),h,6)
    # folded pinna with a recessed concha and raised inner ridge
    rows=[]
    for r,d in [(1,-12),(1,0),(.86,9),(.67,8),(.55,-3),(.28,-5)]:
        rows.append([(s*(106+r*(20*sin(t)+6*cos(t))+d*.55),1115+34*r*cos(t),50+r*(-10*sin(t)-7*cos(t))+d) for t in angles(10)])
    loft('ear','skin',rows,h)
    sweep('ear','skin',[(99,1105,52,5),(107,1117,56,4),(113,1131,48,3),(108,1135,49,2)],6)
    # almond cornea, ring of lid skin with a narrower fold above the eye
    rows=[]
    for a,b,d in [(32,18,-15),(26,13,-1),(21,9,6),(18,4.9,7),(16,3.8,3)]:
        rows.append([(s*(42+a*sin(t)),1144+b*cos(t)+2.5*sin(t),142+d-5*sin(t)-4*sin(t)**2) for t in angles(14)])
    # annular so the iris is visible
    loft('lid','skin',rows,h,True)
    oval('eye','white',(s*42,1144,137),(19,7,10),h,12)
    eye='Eye'+('R' if s<0 else 'L')
    bone(eye,h,s*42,1144,137)
    oval('iris','iris',(s*43,1145,146),(7.8,7.7,1.6),eye,10)
    oval('pupil','dark',(s*43,1145,147.6),(4.1,4.7,1),eye,14)
    sweep('brow','hair',[(8,1159,163,3,4),(21,1159,162,7,9),(37,1161,159,7,9),(56,1164,151,7,9),(68,1162,141,6,7),(84,1156,122,2,3)])
    sweep('burn','hair',[(84,1172,84,12,15),(91,1133,86,13,18),(91,1100,104,15,18),(80,1079,135,22,20),(74,1055,155,25,20),(77,1024,176,10,9)],7,
          lambda i,j,x,y,z:mix('LockR0' if x<0 else 'LockL0',h,(y-1012)/57))
upright('nape','hair',[(1045,0,4,78,66),(1065,0,3,94,70),(1113,0,12,100,75),(1153,0,24,101,83),(1190,0,36,81,72)],16,h,
    lambda i,t,x,y,z:(x+3*sin(7*t),y+(8*sin(6*t)+6*sin(3*t) if i==0 else 0),z+5*cos(7*t)))
# Hat band slopes down away from the brow and turns into a centreline crook.
bone('Cap1',h,0,1255,1);bone('Cap2','Cap1',0,1216,-102);bone('Cap3','Cap2',0,1154,-145)
# A single skin. Each section gives the outside and inside of the bend.
cap=[(1189,152,1128,-64,106),(1198,164,1134,-74,116),(1205,165,1142,-75,118),
     (1236,159,1158,-75,115),(1240,156,1163,-73,112),(1244,156,1169,-74,114),
     (1278,133,1186,-76,105),(1304,81,1201,-78,91),(1315,7,1208,-80,80),
     (1301,-78,1203,-89,70),(1259,-143,1186,-102,59),(1204,-170,1165,-101,51),
     (1145,-183,1145,-107,48),(1112,-179,1135,-111,43),(1087,-156,1128,-109,37),
     (1079,-129,1120,-107,26),(1088,-111,1106,-101,12)]
rows=[]
for i,(y,z,u,v,a) in enumerate(cap):
    rows.append([(a*sin(t)+1.55*sin(5*t+i*.3),(y+u+(y-u)*cos(t))/2+2*sin(3*t),(z+v+(z-v)*cos(t))/2) for t in angles(16)])
def cap_weight(i,*_):
    return h if i<8 else ['B_Head',mix(h,'Cap1',.46),'Cap1',mix('Cap1','Cap2',.69),'Cap2',mix('Cap2','Cap3',.78),'Cap3','Cap3','Cap3'][i-8]
loft('hook','knit',rows,cap_weight)
for s in (-1,1):
    seam=[(*r[4*s],3.1) for r in rows[:8]]
    seam.extend([(s*67,1280,22,3),(s*40,1305,20,3),(0,1315,7,3)])
    cord('cap','knit',seam,4,h)
# Thin curved beard shell. Long grooves are swept toward the point.
for s in ('R','L'):
    for i,(y,z) in enumerate([(1047,171),(950,229),(848,252),(758,245)]):
        bone('Lock'+s+str(i),chest if i==0 else 'Lock'+s+str(i-1),0,y,z)
def lock(i,j,x,y,z):
    u=min(1,max(0,(x+36)/72))
    names=[h]+['LockR'+str(k) for k in range(4)]
    v=np.interp(y,[717,821,910,996,1038,1077],[4,3,2,1,.54,0])
    d={}
    for k in [int(v),int(v)+1]:
        if k>=5:continue
        for s,f in [('L',u),('R',1-u)]:
            name=names[k].replace('R',s)
            d[name]=d.get(name,0)+(1-abs(k-v))*f
    return d
# Moustache and locks are the same continuous fluted shell.
prof=[(1101,29,174,13,28),(1092,66,189,28,44),(1071,84,208,37,56),(1041,92,222,39,55),
      (1013,96,235,37,48),(976,102,251,43,43),(925,107,269,51,43),(862,98,274,46,43),
      (810,81,277,35,39),(761,55,272,21,32),(717,29,255,11,22),(692,10,249,2,9)]
rows=[]
for i,(y,a,z,b,d) in enumerate(prof):
    row=[]
    for f in np.linspace(-1,1,35):
        q=f+.043*sin(i*.88+f*3)+.025*cos(i*.53-5*f)
        ridge=cos(19*q+1.5*sin(q*4+i*.44))
        row.append((a*f+2*sin(i*.88+f*3),y-6*f*f,z-b*f*f+(6*ridge-2*ridge**2+1.6*sin(11*f-i*.3))*a/100))
    for f in np.linspace(1,-1,9):
        row.append((a*f*.97,y-6*f*f,z-b*f*f-d*(1-.56*f*f)))
    rows.append(row)
loft('beard','hair',rows,lock)
