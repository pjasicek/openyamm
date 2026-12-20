"""Hand-traced visible skin on the portrait masters, through the root of the neck."""
from measure import *
# The outlines continue behind the hoop. Use the same rule on the clay.
boundaries={
6:[(647,295),(608,281),(578,286),(562,352),(538,380),(503,402),(492,472),(431,521),(445,549),(467,569),(484,567),(495,617),(508,644),(514,725),(505,775),(480,820),(795,820),(772,788),(760,736),(762,649),(781,619),(796,567),(816,565),(838,509),(811,477),(784,389),(745,308),(721,284),(684,279)],
7:[(851,284),(815,272),(767,357),(703,401),(672,457),(623,491),(527,524),(517,543),(545,565),(583,564),(601,607),(598,669),(568,716),(545,782),(520,820),(800,820),(792,783),(793,706),(846,706),(872,689),(881,649),(903,582),(924,499),(915,462),(916,427),(928,401),(900,301),(880,273)],
8:[(361,247),(340,262),(330,281),(311,358),(325,395),(317,415),(276,473),(281,492),(308,508),(308,525),(301,538),(311,559),(305,581),(321,603),(318,639),(326,654),(351,669),(434,669),(451,680),(476,747),(483,800),(479,820),(719,820),(658,753),(628,681),(621,610),(631,529),(649,500),(595,469),(534,444),(451,385),(392,343),(370,303)]}
boundaries[10]=[(1253-x,y) for x,y in boundaries[8]]

def raster(xyz,w,h,labels,keep):
    face=tri[keep]
    p=np.ascontiguousarray(np.dstack((xyz[face]*[2,2,1],np.repeat(labels[keep,None],3,1))),np.float32)
    img=np.zeros((h*2,w*2),np.float32)
    z=np.full_like(img,20000)
    clay(w*2,h*2,img.ctypes.data,z.ctypes.data,len(p),p.ctypes.data)
    return img.astype(int)[::2,::2]

def check():
    results={}
    tiles=[]
    for i,b in boundaries.items():
        ref,_,_,params,r,end=view(i)
        img,project,_=photo(v,*params,roll=r)
        part=~np.isin(tags,['Hair','Hoop','Bodice','Frill','Sleeve','Band'])
        layers=raster(project(v),1254,820,part*1+(tags=='Hair')*2,tags!='Hoop')
        mask=layers==1
        trace=Image.new('1',(1254,820))
        ImageDraw.Draw(trace).polygon(b,1)
        target=np.array(trace)
        overlap=mask&target
        value=overlap.sum()/(mask|target).sum()
        # Ignore pixels hidden by hair in either image. The master has a transparent background.
        keep=(layers!=2)&(target|(np.array(ref.getchannel('A'))[:820]<128))
        results[i]=dict(visible=round(float(value),5),common=round(float(overlap.sum()/((mask|target)&keep).sum()),5))
        overlay=np.asarray(img)[:820].copy()
        overlay[mask&~target]=(253,144,82)
        overlay[target&~mask]=(70,204,238)
        tiles.append(Image.fromarray(overlay).crop((230,190,1010,820)).resize((390,315)))
    panel=Image.new('RGB',(780,630))
    for j,tile in enumerate(tiles):panel.paste(tile,(390*(j%2),315*(j//2)))
    panel.save(folder/'face_masks.png')
    widths={}
    for yaw in [0,35]:
        _,project,_=photo(v,yaw,700,400,(0,0,1310),400)
        m=raster(project(v),700,400,(tags=='Skin')*1+(tags=='Bodice')*2+(tags=='Frill')*3,np.ones(len(tags),bool))
        # Near shoulder, longest continuous bare span abutting the outer strap.
        lengths=[]
        for row in m[90:180,350:]:
            starts=np.flatnonzero((row[:-1]==2)&(row[1:]==1))+1
            if len(starts): lengths.append(int(np.argmax(row[starts[-1]:]!=1)))
        widths[yaw]=max(lengths)
    print(results,widths)
    return dict(face_neck=results,bare_shoulder_mm=widths)
if __name__=='__main__':check()
