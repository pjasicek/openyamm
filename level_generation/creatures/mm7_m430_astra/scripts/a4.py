from contacts import *
from boards import cap
import sys
rows=[]
for az,el in [(90,0),(130,21),(180,6),(0,52),(100,-31)]:
    row=[]
    for c,i in [('Standing',57),('Sprint',7),('Running',10),('Attack',21),('Fidget',56)]:
        t,skin,q,w=motion(c)
        x=skin(i)
        at=(x[sel('Hair')].mean(0)+q['B_Head'][i])*.5
        row.append(cap(pic(x,az,el,at,.56,480),f'{c} {i}     {az}° / {el}°'))
    rows.append(row)
sheet=Image.new('RGB',(sum(i.width for i in rows[0]),sum(r[0].height for r in rows)))
for j,row in enumerate(rows):
    for i,im in enumerate(row):sheet.paste(im,(i*im.width,j*im.height))
sheet.save(B/'a4_hair.png')
for c in clips:
    t,skin,q,w=motion(c);angles=[]
    for i in range(len(t)):
        h=skin(i)[sel('Hair')].reshape(9,14,5,3).mean(2)
        d=np.diff(h,axis=1)
        d/=np.linalg.norm(d,axis=2,keepdims=True)
        a=np.degrees(np.arccos(np.clip((d[:,1:]*d[:,:-1]).sum(2),-1,1)))
        angles.append(a)
    k=np.unravel_index(np.argmax(angles),np.shape(angles))
    print(c,len(t),'keys, max bend %.2f deg'%np.max(angles),'at',*k,flush=True)
