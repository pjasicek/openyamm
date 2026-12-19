from motion import *
from regions import rgb
from review import view,Image,ImageDraw,ImageFont,bg,mosaic
colors=np.array([rgb[k] for k in G],np.float32)
def pose(v,angle=0,c=(0,0,.89),span=2.04,size=(220,280),dist=None,aa=1):
    return view(angle,c,span,size,v=v,n=None,colors=colors,grey=np.full(len(G),.42),dist=dist,aa=aa)
def readclip(k):return np.load(w/(k+'_skin.npy'),mmap_mode='r')
folder=out/'s2b'
folder.mkdir(exist_ok=True)
if __name__=='__main__':
    rows=[]
    for k,f in [('Standing',0),('Walking',0),('Jog',10),('Attack',25),('Attack',42),('Cast',25),('Cast',50),('Fidget',58),('Death',38),('Dead',0)]:
        v=readclip(k)[f]
        for a in [0,90,180]:
            rows.append(pose(v,a))
    mosaic(rows,6,'../work/first')
