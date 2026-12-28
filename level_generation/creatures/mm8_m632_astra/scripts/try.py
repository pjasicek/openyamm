from pose import *
from rast import view,sheet
def preview(m,az,n=270):
    x=skin_pose(m);v=np.vstack([x,bow@m["Crossbow"][:3,:3].T+m['Crossbow'][:3,3]])
    f=np.vstack([F,bf+len(x)])
    col=a([list(bytes.fromhex(c)) for c in np.r_[colors,bc]])/255
    return view(v*[1,-1,1],f[:,::-1],col,az,6,[0,370 if m[B][2,3]<390 else -64,641],1790,n,bg=(.48,.5,.53),ss=1)
if __name__=='__main__':
    import sys
    for clip in sys.argv[1:]:
        cells=[]
        frames=[0,.17,.26,.4,.51,.63,.74,.85,.96,1]
        if clip=='Attack':frames=[0,.23,.33,.41,.5,.6774,.75,.80,.87,.94]
        for code in ('DK' if clip!='Attack' else 'D'):
            for az in (0,-90):
                for u in frames:
                    m=pose(clip,lengths[clip]*u,code)
                    cells.append(preview(m,az,152))
        sheet(cells,len(frames),P/'review/a'/('try'+clip+'.jpg'))
