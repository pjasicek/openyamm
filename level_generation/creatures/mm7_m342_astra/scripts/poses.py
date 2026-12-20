from clay import *
poses=np.load(work/'poses.npz')
def grid(rows,cols,path):
    gap=4
    w,h=rows[0][0].size
    page=Image.new("RGB",((w+gap)*cols-gap,(h+gap+25)*((len(rows)+cols-1)//cols)-gap),(24,28,33))
    pen=ImageDraw.Draw(page)
    font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',14)
    for i,(pic,title) in enumerate(rows):
        x,y=i%cols*(w+gap),i//cols*(h+gap+25)
        page.paste(pic,(x,y+25))
        pen.text((x+8,y+3),title,font=font,fill=(229,221,202))
    page.save(path)
def sheet(key,names,angles,w,h,center,span):
    rows=[]
    for name in names:
        for a in angles:
            q=poses[name]
            pic=photo(q,a,w,h,center,span)[0]
            rows.append((pic,f'{name}   /   {a}°'))
    grid(rows,len(angles),folder/(key+'.png'))
if __name__=='__main__':
    sheet('arms',['Standing','Reach','Level','Overhead'],[0,90,180],470,278,(0,0,1330),545)
    sheet('elbows',['Together','Elbow'],[0,55,90],486,395,(0,-80,1180),735)
    full=[]
    for mode in list(poses)[:8]:
        a=90 if mode in ('Reach','Elbow','Step','Fall') else 0
        pic=photo(poses[mode],a,383,428,(0,-58,970),2140)[0]
        full.append((pic,mode))
    grid(full,4,folder/'trials.png')
    legs=np.isin(surface['tags'],['Stocking','Sole','Shoe'])
    rows=[]
    for mode in ['Step','Fall']:
        args=(573,408,(0,-84,612),1350)
        front=photo(poses[mode],0,*args)[0]
        side=photo(poses[mode],90,*args)[0]
        cut=photo(poses[mode],90,*args,mask=legs)[0]
        rows.extend([(front,mode),(side,'Side'),(Image.blend(cut,side,.29),'Stockings and shoes')])
    grid(rows,3,folder/'drape.png')
    sheet('turns',[k for k in poses if 'Look' in k],[0,85,180],374,256,(0,0,1460),602)
