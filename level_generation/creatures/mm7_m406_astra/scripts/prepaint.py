"""Compare the approved bind and the revised facial volumes at the same camera."""
from boards import *
a=W/'s2'
out=R/'s2b'
old=dict(np.load(a/'surface.npz'))
def close(d,yaw,color=False):
    return background(photo(d,yaw,416,420,(0,-15,1490),266,1000,color=color)[0])
for color,label in [(False,'clay'),(True,'beard')]:
    rows=[caption(close(m,angle,color),name) for name,m in [('Before',old),('After',surface)] for angle in [0,-38,-87]]
    sheet(rows,3).save(out/(label+'.png'))
    if not color:sheet(rows[3:],3).save(R/'s3/head_clay.png')
thumbs=[background(reference(6)[0]).crop((160,177,1094,1064)).resize((80,76))]
for m in [old,surface]:
    for c in [False,True]:
        thumbs.append(background(photo(m,0,80,76,(0,-15,1507),261,4000,color=c)[0]))
row=sheet(thumbs,5)
pic=Image.new('RGB',(1200,332),(47,53,62))
pic.paste(row,(400,15))
pic.paste(row.resize((1200,228),Image.Resampling.NEAREST),(0,104))
caption(pic,'06      /     Before clay and flat      /      After clay and flat       •       70 px, 3× below').save(out/'small.png')
imgs=[]
for j,angle in [(0,48),(1,-48)]:
    v=dict(surface)
    v['v']=np.load(W/'motion.npz')['bind']*1000
    xyz=v['v'][s['hands'][j]]
    imgs.append(caption(background(photo(v,angle,480,460,xyz.mean(0),282,1000,elevation=28)[0]),'Left' if not j else 'Right'))
sheet(imgs,2).save(R/'s3/gauntlets.png')
m=stats['landmarks_mm']
line=set(np.unique(surface['tri'][surface['tags']=='Face'])) & set(np.unique(surface['tri'][surface['tags']=='Beard']))
p=surface['v'][sorted(line)]
p=p[p[:,0]>19]
drop=float(p[:,2].max()-p[:,2].min())
overlap=m['lip_top'][2]-m['upper'][2]
print('cheek drop',drop,'moustache',overlap)
assert 18<=drop<=28 and 1<=overlap<=3
