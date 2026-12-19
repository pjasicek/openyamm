"""Plot half-frame speeds and compare the shared grading presets at equal scale."""
from review3 import *
import subprocess
from paint3 import read as raw_read
def curves():
    plot=Image.new('RGB',(1400,850),bg)
    pen=ImageDraw.Draw(plot)
    pen.text((30,18),'SPEED    /    World displacement per 1/60 s interval    ·    m/s',font=font(23,True),fill=cream)
    cols=['#f3c45f','#73cbe0','#df8299']
    for i,name in enumerate(['Chest','Left hand','Right hand']):
        pen.text((835+170*i,20),name,font=font(20,True),fill=cols[i])
    for n,(role,stop,marks) in enumerate([('Strike',36,[(20,'Load'),(36,'Impact')]),('Death',76,[(36,'Knees'),(50,'Fall'),(76,'Floor')])]):
        data=np.loadtxt(review/f'{role}_speed.csv',skiprows=1,delimiter=',')[:,1:]
        y=402+n*397
        x=lambda k:96+1230*k/len(data)
        h=lambda v:y-72*np.log1p(v*2)
        assert np.isfinite(data).all() and stop==marks[-1][0]
        pen.text((25,y-321),role,font=font(22,True),fill=cream)
        pen.rectangle((x(stop),y-262,x(len(data)),y),fill='#212936')
        for v in [0,.15,.5,1,2,4,8,16]:
            pen.text((82,h(v)),str(v),anchor='rm',font=font(15),fill=cream)
            pen.line((x(0),h(v),x(len(data)),h(v)),fill='#ad845e' if v==.15 else '#414a57')
        for k,mark in marks:
            pen.line((x(k),y-270,x(k),y),fill='#8c939a')
            pen.text((x(k),y-278),f'{mark}  {k/60:.3f} s',anchor='mb',fill=cream,font=font(16,True))
        for k in range(0,len(data)+1,6):
            pen.text((x(k),y+9),f'{k/60:.1f}',anchor='mt',font=font(15),fill='#bac7d0')
        for arr,color in zip(data.T,cols):
            pen.line([(x(k+.5),h(v)) for k,v in enumerate(arr)],fill=color,width=3)
    plot.save(review/'speed.png')
def grades():
    cells=[]
    script=P.parent/'claude_shared/grade_basecolor.py'
    for name,n,xy in [('body',2048,(1040,940)),('head',1024,(640,560))]:
        f=work/f'{name}_grade.png'
        Image.fromarray(raw_read(name,'base_color',n).astype('uint8')).save(f)
        def crop(label,path):
            x,y=xy
            im=Image.open(path).convert('RGB').crop((x,y,x+330,y+330))
            cells.append((label,im))
        crop('Raw    /    '+name,f)
        for label,flags in [('Default',[]),('Gentle',['--ao-strength','.5','--local','.3','--fine','1','--contrast','1.06','--saturation','1.15'])]:
            subprocess.run([sys.executable,'-B',script,'--ao',work/(name+'_ao.png'),*flags,f],check=True)
            crop(label,work/f'{name}_grade_graded.png')
        crop('Final    /    region corrections',tex/f'sor1_{name}_basecolor.png')
    board('grades','PAINT     /     One texel per pixel     ·     shared presets and local grade',cells,4)
curves()
grades()
