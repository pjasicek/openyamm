"""list.py <glb> <knife> <prefix> <list.json> [clay|flat|''] <name:clip,frame,az,el,x,y,z,size,w,h[,persp]>...: shot list for shots.py"""
import sys,json
g,k,pre,out,clay=sys.argv[1:6];S=[]
for a in sys.argv[6:]:
    n,r=a.split(':');r=r.split(',');q=dict(glb=g,knife=k or None,clip=r[0],frame=float(r[1]),az=float(r[2]),el=float(r[3]),at=[float(x) for x in r[4:7]],size=float(r[7]),res=[int(r[8]),int(r[9])],out=f'{pre}{n}.png',clay=clay)
    if len(r)>10:q['persp']=float(r[10])
    S.append(q)
json.dump(S,open(out,'w'))
