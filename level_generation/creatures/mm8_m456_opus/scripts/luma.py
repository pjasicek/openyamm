"""luma.py game.png [...]: brightness and share of tier colour on the steel, raw sprite (stand, front) against game pictures (01-close.png of ingame.py), by hand-drawn outlines."""
from PIL import Image, ImageDraw
import numpy as np
D='/home/pjasicek/github/OpenYAMM/level_generation/creatures/mm8_m456/native_variants/'
L=np.array([.2126,.7152,.0722])
POLY=dict(chest=[(30,43),(35,43),(39,49),(50,49),(53,43),(54,69),(28,69)],thighs=[(24,92),(36,91),(41,104),(35,124),(22,124)],thighs2=[(50,100),(56,90),(63,92),(72,112),(71,126),(62,127)],shins=[(15,152),(29,152),(23,170),(15,170)],shins2=[(58,153),(72,153),(67,170),(59,170)])
def stats(a,m):
    c=a[m]; l=c@L; mx,mn=c.max(1),c.min(1); gold=(c[:,0]-c[:,2]>25)&(c[:,0]>c[:,1]); c,l=c[~gold],l[~gold]; g=c[:,1]-(c[:,0]+c[:,2])/2; b=c[:,2]-(c[:,0]+c[:,1])/2; r=c[:,0]-(c[:,1]+c[:,2])/2
    return 'n %d p10 %d median %d p75 %d p90 %d mean %d | green %.2f blue %.2f red %.2f'%(len(l),*np.percentile(l,[10,50,75,90]),l.mean(),(g>9).mean(),(b>9).mean(),(r>9).mean())
def mask(sz,polys):
    i=Image.new('L',sz); d=ImageDraw.Draw(i); [d.polygon([tuple(p) for p in q],fill=255) for q in polys]; return np.asarray(i)>0
if __name__=='__main__':
    for t in '789':
        a=Image.open(D+f'm456na0_45{t}.png').convert('RGBA').crop((84,75,240,256)); al=np.asarray(a)[...,3]>0; x=np.asarray(a.convert('RGB')).astype(float)
        for k,q in (('chest',['chest']),('thighs',['thighs','thighs2']),('shins',['shins','shins2']),('all',list(POLY))): print(t,k,stats(x,mask(a.size,[POLY[i] for i in q])&al))
    import sys
    G=dict(b=dict(chest=[[(752,490),(845,490),(850,520),(840,578),(758,578),(752,520)]],thighs=[[(745,640),(793,640),(770,748),(728,748)],[(812,640),(850,640),(872,748),(835,748)]],shins=[[(728,822),(757,822),(755,898),(735,898)],[(835,808),(858,820),(850,868),(835,868)]]),
           a=dict(chest=[[(1235,492),(1325,487),(1335,520),(1320,578),(1228,578)]],thighs=[[(1212,642),(1260,642),(1250,748),(1206,748)],[(1287,642),(1322,642),(1346,738),(1312,750)]],shins=[[(1201,818),(1225,818),(1221,896),(1203,896)],[(1292,797),(1318,805),(1284,858),(1264,848)]]))
    G['c']=dict(chest=[[(285,475),(362,480),(362,546),(290,487)],[(261,494),(275,490),(348,567),(348,581),(280,581),(261,528)]],thighs=[[(266,644),(319,649),(285,745),(244,745)],[(348,644),(391,644),(406,736),(375,755)]],shins=[[(247,818),(292,818),(292,861),(263,861)],[(387,813),(413,813),(413,861),(396,866)]])      # the sword crosses the chest: above and below it
    for f in sys.argv[1:]:                                 # game pictures 01-close.png, 1600 x 900
        a=Image.open(f).convert('RGB'); x=np.asarray(a).astype(float); print(f)
        for t in G: [print(t,k,stats(x,mask(a.size,q))) for k,q in list(G[t].items())+[('all',sum(G[t].values(),[]))]]
