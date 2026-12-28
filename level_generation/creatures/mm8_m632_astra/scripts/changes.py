from film import *
from pathlib import Path
out=P/'review/b'
def sample_plate():
    cells=[]
    def take(c,t,az,center,size,mask=None,turn=(0,0),el=4):
        v,w=frame(c,t,turn)
        if isinstance(center,str):center=w['B_'+center+'_Hand']
        cells.append(draw(v,az,el,center,size,364,2,mask=mask))
    keep=np.isin(names,'Apron Scales Mantle Belt BeltStud Ring Pin Buckle LegL LegR MailCuff Hauberk ShaftR ShaftL BootL BootR SoleL SoleR'.split())
    for az,t in [(0,0),(-90,0),(-90,.18),(-90,.36)]:
        take('Standing' if not az else 'Running',t,az,[0,460,0],790,keep)
    for az in (45,-55):take('Standing',0,az,'R',400,handmask('R','Standing'),el=15)
    for az in (-26,-88):take('Standing',0,az,[-264,921,45],544)
    take('Standing',0,98,[256,164,45],467,keep)
    take('Walking',0,41,'L',269,handmask('L','Walking'))
    take('Fidget',1.31,-36,[30,873,233],427)
    take('Standing',0,-24,[0,1032,208],430,turn=(-25,15))
    take('Standing',0,38,[0,1032,208],430,turn=(25,15))
    for az in (0,-83,46):take('Dead',0,az,[0,208,-445],765,keep,el=29)
    return np.array(cells)
if __name__=='__main__':
    file=P/'work/tmp/before.npy'
    if 'before' in sys.argv:np.save(file,sample_plate())
    else:
        prev=np.load(file);new=sample_plate()
        for i in [0,8]:
            rows=[v[j:j+4] for j in [i,i+4] for v in (prev,new)]
            save(rows,out/('fix%d.jpg'%(1+i//8)),['A2 above   /   revised below']*4)
