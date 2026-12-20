"""Matched cameras and lighting for the lead's first and second clay studies."""
from measure import *
from poses import grid

def plates():
    out=folder/'s1b'
    out.mkdir(exist_ok=True)
    old=np.load(work/'s1/surface.npz')
    stages=[('Stage 1',old,lighting(old,work/'s1')),('Stage 1b',surface,bind)]

    def pair(group,label,args,omit=(),**kwargs):
        for name,data,study in stages:
            keep=~np.isin(data['tags'],omit)
            pic=photo(data['v'],*args,study=study,normals=data['normals'],mask=keep,**kwargs)[0]
            group.append((pic,name+'   /   '+label))

    def reference(i,size,crop=None):
        master=view(i)[0]
        if crop:master=master.crop(crop)
        pic=Image.new('RGB',master.size,(45,50,57))
        pic.paste(master,mask=master.getchannel('A'))
        return pic.resize(size,Image.Resampling.LANCZOS)
    heads=[]
    for i in [6,7,8]:
        _,_,_,(a,w,h,c,span,p),r,_=view(i)
        pair(heads,f'{i:02}',(a,440,440,c,span,p),roll=r)
        heads.append((reference(i,(440,440)),f'Master {i:02}'))
    pair(heads,'35° above',(0,440,440,(0,-15,1537),420,35))
    heads.append((reference(6,(440,440)),'Master 06   /   no elevated master'))
    grid(heads,3,out/'head_compare.png')
    shoulders=[]
    for a,name in [(0,'Front'),(-35,'Three-quarter'),(180,'Back')]:
        pair(shoulders,name,(a,472,292,(0,0,1312),339,3))
        shoulders.append((reference(1,(472,292),(235,127,789,470)),'Master 01   /   front'))
    grid(shoulders,3,out/'shoulders.png')
    h=unit(np.array([.425,-.15,-.893]))
    back=unit(np.cross(h,[.56,.82,.22]))
    hands=[]
    for label,f in [('Back',back),('Palm',-back),('Edge',np.cross(back,h))]:
        for name,data,study in stages:
            v0=data['v']
            keep=np.isin(data['tags'],['Arm','Hand','Nail'])&(v0[data['tri'],0].mean(1)>0)
            x,y,z=f
            pic=photo(v0,np.degrees(np.arctan2(x,-y)),336,410,[357,1,940]+h*83,227,
                      np.degrees(np.arcsin(z)),normals=data['normals'],up=-h,mask=keep,study=study)[0]
            hands.append((pic,name+'   /   '+label))
    grid(hands,2,out/'hands.png')
    shoes=[]
    for a,p,label in [(48,15,'Three-quarter'),(90,0,'Side'),(35,-25,'Sole and heel')]:
        pair(shoes,label,(a,405,305,(143,-52,59 if p<0 else 85),260 if p<0 else 233,p),['Petticoat','Lining','Ruffle','Skirt','Return'])
    grid(shoes,2,out/'shoes.png')
    detail=[]
    for a,p,label,c,span in [(180,4,'Back waves',(0,99,1424),595),
                             (26,1,'Gathered sleeve',(252,0,1186),437),
                             (0,0,'Eyelets',(0,-156,1186),228),
                             (30,3,'Hem',(120,-181,219),360)]:
        pair(detail,label,(a,402,410,c,span,p))
    grid(detail,2,out/'details.png')

if __name__=='__main__':plates()
