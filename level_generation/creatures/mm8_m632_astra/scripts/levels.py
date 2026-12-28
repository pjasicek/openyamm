"""Hand-selected profiles of the bind cage. Keep joint weights on the actual source vertices.
Pairs mean points round a section and sections along it. Each omitted piece is hidden or subpixel.
"""
from pose import *
from collections import Counter
levels=['LOD1','LOD2','LOD3','S0','S1','S2','S3']
def tube(indices,loop=False):
    m,n=indices.shape
    f=[]
    for j in range(m if loop else m-1):
        for i in range(n):
            l=j*n+i;r=j*n+(i+1)%n
            f.extend([[l,r,(r+n)%(n*m)],[l,(r+n)%(n*m),(l+n)%(n*m)]])
    if not loop:
        for i in range(1,n-1):f.extend([[0,i+1,i],[(m-1)*n,(m-1)*n+i,(m-1)*n+i+1]])
    return indices.ravel()[a(f)]
def piece(n,v,f,num,l):
    skin=l<3
    def choose(*specs):
        return specs[l] if len(specs)>l else None
    r=int(max(f[0])-1)
    typ=n[:-1] if n.startswith(('Palm','Biceps','Bracer','Boot','Leg','Shaft','RimL','RimR','Stud')) else n
    def strip(col,rows,width=r,count=None,start=0,loop=False):
        if not count:count=len(v)//width
        if type(rows)==int:rows=np.linspace(0,count-1,rows).round().astype(int)
        if type(col)==int:col=np.rint(np.arange(col)*width/col).astype(int)
        return tube(start+a(rows)[:,None]*width+a(col),loop)
    if n=='Stock':
        return strip(*choose((8,[0,2,3,4,6,7,8,10]),(6,[0,2,4,6,8,10]),(4,[0,4,8,10]),(6,6),(5,5),(4,4),(4,3)))
    if n=='Limb':return strip(*choose((6,13),(4,10),(3,9),(4,10),(4,8),(3,7),(3,5)))
    if n=='Ferrule' and l<2:return strip(5 if not l else 4,[0,1,3] if not l else [0,2])
    if n=='Rail' and not l:return strip(3,[0,1,3])
    if n=='Butt' and not l:return strip(5,2)
    if n=='String' and l<2:return strip(3,2)
    if n=='Quarrel' and l<2:return strip(4,2)
    if n=='Point' and l<2:return strip(3,3)
    if n=='Scales':
        # Sew the lining to the sloping front. Retain the middle row for the thigh openings.
        steps=choose(24,12,8,12,10,6,5)
        along=np.rint(np.arange(steps)*32/steps).astype(int)
        if l==0:
            # Keep the point and the edges of both leg openings at the first switch.
            along=a([0,1,2,3,4,5,6,8,10,11,12,13,14,16,17,18,20,21,22,24,26,28,30,31])
        grid=a([0,2,3,5])[:,None]*32+along
        if l<3:
            assert r==32
            idx=np.where((along<=8)|(along>=24),32*6+(along+9)%32,32*6+19*4+along-8)
            width=np.where((along<=8)|(along>=24),19,17)
            grid=np.vstack([along,along+32,along+64,idx+width,idx+width*2,along+96,along+128,along+160])
        tris=[]
        for j in range(len(grid)):
            for i in range(steps):
                p,q=grid[j,[i,(i+1)%steps]]
                s,t=grid[(j+1)%len(grid),[i,(i+1)%steps]]
                tris.extend([[p,q,s],[q,t,s]] if len(grid)//2<=j<len(grid)-1 else [[p,q,t],[p,t,s]])
        return a(tris)
    if typ=='Palm':
        if not l:
            # Reduce to ten points across the web, leaving four openings for the digits
            # and one at the ball of the thumb. No gap as the hand opens in the fall.
            palm=np.array([0,55,73,109])[:,None]+a([0,2,4,6,8,9,11,13,15,17])
            shells=tube(palm)
            skin=shells[:60].tolist()+shells[60::2].tolist()
            del skin[20:22]
            for i in range(5):
                if i:
                    root=palm[-1,[10-i,i-1,i,9-i]]
                else:
                    root=a([55,57,75,73])
                rows=(127+43*i+a([0,2,4,6])[:,None]*6)+a([0,5,3,2])

                skin.extend(tube(np.vstack((root,rows)))[:-4])
                skin.extend(tube(rows)[-3::2])
            return a(skin)
        cols=[0,8,9,17]
        base=a([0,73,109])[:,None]+a(cols)
        if l==6:return tube(base[[0,2]])
        rows=127+a([43+5,4*43+3,4*43+2,43])+a([1,4,6])[:,None]*6
        pads=[tube(np.vstack((base,rows)))]
        if l==1:pads.append(tube(np.vstack(([55,73,75],127+a([0,3,6])[:,None]*6+a([0,2,4])))))
        return pads
    if n=='Bark' and l>=2:
        if num%3:return
        # The far shell covers the full height of the three overlapping courses.
        width=choose(0,0,6,7,6,4,4)
        return tube(a([12,132])[:,None]+np.rint(np.arange(width)*12/width).astype(int))
    if n=='Ring' and l<2:return strip(4 if not l else 3,np.arange(0,16,2),loop=True)
    if n=='Pin' and not l:return strip(4,2)
    if n=='Boss' and num%2:return
    if n in ('Boss','Iris','Pupil') and not l:return f
    if n=='Spike':
        if l==6 or l==5 and num%4!=0 or l>0 and num%4==3:return
        if l>=2:
            # One corner of the hide spike reaches back inside the middle layer.
            rings=48*3+21*(num%4)
            return tube(a([[0,3,48+[2,1,5][num%4]-rings],[14,17,19]]))
        return strip(4 if not l else 3,[0,2])
    if n=='Plait' and num==0:
        if l==6:return
        # The three strands trade places as they wind. Follow their outer envelope.
        braid=V[N=='Plait']
        cols=4 if l<2 else 3
        t=np.arange(cols)*2*np.pi/cols+np.pi/4
        axes=np.vstack([np.cos(t),np.sin(t)])
        rows=[]
        for j in ([0,3,6,9,12,15] if not l else [0,5,10,15]):
            ids=5*j+np.arange(15)%5+80*(np.arange(15)//5)
            row=ids[np.argmax(braid[ids,:2]@axes,axis=0)]
            assert len(set(row))==cols
            rows.append(row)
        return tube(a(rows))
    if n=='Tie' and l==0:return strip(5,2)
    if n=='Horn' and l in (2,5,6):
        # Extend the inner cap into the skull. The coarse dome recedes from the socket.
        u=[0,2,4,6,8] if l==2 else [0,3,5,8] if l==5 else [0,4,8]
        idx=a(u)[:,None]*10+a([0,3,7])
        idx[0,0]=(157 if not num else 147)-np.flatnonzero(N=='Horn')[num*90]
        return tube(idx)
    if n=='Hauberk' and l>=5:
        # End the trunk on the raised outside edge of the yoke.
        width=5 if l==5 else 4
        body=a([0,6] if l==5 else [0])[:,None]*20+np.rint(np.arange(width)*20/width).astype(int)
        yoke=np.flatnonzero(N=='Yoke')[32]-np.flatnonzero(N=='Hauberk')[0]
        neck=np.flatnonzero(N=='Neck')[20]-np.flatnonzero(N=='Hauberk')[0]
        return tube(np.vstack([body,yoke+np.rint(np.arange(width)*16/width).astype(int),
                               neck+np.rint(np.arange(width)*10/width).astype(int)]))
    if n=='Yoke' and l in (3,4):return strip(8,[0,1,2])
    if n=='Neck' and l<5:
        # Keep a closed neck behind the beard, even at full head turn. The first
        # row sits down in the yoke, where it stays hidden by the shoulder covering.
        width=choose(5,4,4,6,6)
        k=np.arange(width)/width
        lower=np.flatnonzero(N=='Hauberk')[0]-np.flatnonzero(N=='Neck')[0]
        ring=140+np.rint(k*20) if l>=3 else [161,164,168,172,176] if not l else [161,166,171,176]
        return tube(np.array([lower+np.array(ring),20+np.rint(k*10)],int))
    if typ=='Rim' and n!='Rim':typ='Cuff'
    config={
       'Face':[(10,[0,3,4,5,6,8]),(8,[0,4,8]),(6,[0,4,8]),(7,[0,4,8]),(6,[0,4,8]),(5,[0,4,8]),(4,[0,8])],
       'Nose':[(6,[0,2,4,6]),(4,[0,2,6])] if not num else [],
       'Eye':[(5,3),(4,[1,2])],
       'Brow':[(4,4),(3,3)] if len(v)>20 else [],
       'Moustache':[(4,4),(3,3)] if len(v)>25 else [],
       'Temple':[(4,3),(3,2)],
       'Lid':[(3,4)],
       'Hair':[(8,[0,2,3,4]),(6,3),(5,3),(6,3),(5,3)] if len(v)==60 else [],
       'Helm':[(14,[0,2,3,4,6]),(10,[0,3,6]),(8,[0,3,6]),(9,[0,3,6]),(8,[0,3,6]),(7,[0,3,6]),(5,[0,3,6])],
       'Rim':[(14,[1,3]),(8,[1,3])],
       'Guard':[(4,3),(3,2)],
       'Comb':[(4,6),(3,4)],
       'Horn':[(6,7),(4,6),(3,5),(4,5),(4,5),(3,4),(3,3)],
       'Beard':[(10,6),(8,4),(6,4),(7,4),(6,4),(5,3),(4,3)] if not num else ([(4,4)] if len(v)==42 else []),
       'Tail':[(5,3),(3,2)],
       'Hauberk':[(14,[0,2,4,6,8]),(8,[0,3,6,8]),(7,[0,5,8]),(10,[0,4,6,8]),(9,[0,4,6,8])],
       'Yoke':[(10,3),(7,[0,2])],
       'Belt':[(12,[1,2]),(10,[1,2]),(8,[1,2])],
       'Bark':[(9,[0,1,3]),(7,[1,3]),(6,[1,3]),(7,[1,3]),(6,[1,3]),(4,[1,3]),(4,[1,3])] if num%3==2 else ([(9,[1,3]),(7,[1,3])] if num%3==0 else [(8,[1,3])]),
       'Biceps':[(7,[0,2,3,5,6,7,9]),(5,[0,3,6,9]),(5,[0,3,6,9]),(7,[0,2,3,6,9]),(6,[0,3,6,9]),(4,[0,3,6,9]),(4,[0,6,9])],
       'Sleeve':[(8,[0,2,3]),(6,[1,3]),(3,[1,3])],
       'Bracer':[(8,3),(6,2),(5,2),(5,2),(5,2),(4,2)],
       'Cuff':[(7,[1,2])],
       'Leg':[(8,[0,2,3,5,6,8]),(5,[0,3,6,8]),(5,[0,3,6,8]),(6,[0,3,6,8]),(5,[0,3,6,8]),(4,[0,3,6,8]),(4,[0,6,8])],
       'Shaft':[(8,[0,3,5,6]),(6,[0,4,6]),(4,[0,6]),(6,[0,4,6]),(6,[0,4,6]),(5,[0,6]),(4,[0,6])],
       'MailCuff':[(10,[0,1,2]),(6,[1,2]),(5,[1,2]),(5,[1,2]),(5,[1,2])],
       'Boot':[(10,[0,2,4,6,7]),(8,[0,4,7]),(5,[0,4,7]),(7,[0,4,7]),(7,[0,4,7]),(6,[0,4,7]),(5,[0,4,7])]
    }
    spec=choose(*config.get(typ,[]))
    if spec:return strip(*spec)
def make(l,prop):
    x=bow if prop else V
    cur=0;counts=Counter();tris=[];labels=[];tot=Counter()
    for i,(n,_,k,v,f,w) in enumerate(pieces):
        if (k=='Bow')!=prop:continue
        t=piece(n,v,f,counts[n],l);counts[n]+=1
        for g in t if isinstance(t,list) else [t]:
            if g is None:continue
            g=g+cur
            if np.linalg.det(x[g]-x[g].mean((0,1))).sum()<0:g=g[:,::-1]
            tris.append(g[:,::-1])
            if n=='Scales' and l<3:
                # The last two rows take the lining paint on the front and back.
                sides=N[g]
                labels.extend(np.where((sides=='Apron').any(1),i+1,np.where((sides=='Mantle').any(1),i+2,i)))
            else:labels.extend([i]*len(g))
            tot[n]+=len(g)
        cur+=len(v)
    tr=np.vstack(tris)
    e={(int(i),int(j)) for f in tr for i,j in zip(f,np.roll(f,-1))}
    assert len(e)==3*len(tr) and all((j,i) in e for i,j in e)
    return tr,a(labels)
if __name__=='__main__':
    for l,q in enumerate(levels):print(q,*[len(make(l,j)[0]) for j in (0,1)])
