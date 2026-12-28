"""Show both cuffs at every stored key, in addition to the installed comparison strips."""
from boards import *
for clip in ('Attack','Hit','Death'):
    t,W,_=m.world(clip)
    w=352
    h=325
    im=board(8*w,((len(t)+7)//8)*(2*h+25),'440    /    '+clip+'    ·    Wrist attachments, every key',
             'Astra    /    right then left    ·    times in seconds    ·    handle hidden to show the inside of the hand')
    for k,sec in enumerate(t):
        x,y=k%8*w,72+k//8*(2*h+25)
        text(im,x+7,y,f'{k}      {sec:.4f}',16,sand)
        for i,side in enumerate('RL'):
            v=W['B_'+side+'_Hand'][k,:3,3]-W['B_'+side+'_Forearm'][k,:3,3]
            az=np.degrees(np.arctan2(v[2],v[0]))
            if (az>90 or az<-90) != bool(i):az+=180
            tile(im,hand(m,clip,k,side,az,w-2,True),x,y+25+i*h)
    save(im,'cuffs_'+clip)
