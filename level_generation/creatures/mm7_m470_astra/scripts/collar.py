from check import *
pics=[]
body=F[(select('Chest','Suit','RArm','LArm')&(V[:,1]>1.24))[F].all(1)]
bib=F[(select('Bib')&(V[:,1]>1.29))[F].all(1)]
outer=bib[np.isin((order[bib]-np.flatnonzero(A(shape.labels)=='Bib')[0])%4,[2,3]).all(1)]
assert len(outer)
with (OUT/'strap.tsv').open('w') as log:
    print('clip frame min_mm center_mm max_mm crossings',file=log)
    for role in roles:
        t,w=g.world(role)
        for i in range(len(t)):
            x=skin(w,i)
            pts=np.concatenate([x[np.unique(outer)],x[outer].mean(1),x[fast.edges(outer)].mean(1)])
            gap=abs(fast.nearest(pts,x,body,.1)[0])*1000
            c=fast.pierce(x,fast.edges(outer),x,body).sum()+fast.pierce(x,fast.edges(body),x,outer).sum()
            print(role,i,*(round(a,2) for a in np.percentile(gap,[0,50,100])),c,file=log)
            if role=='Attack' and i in (8,13,16,20,22):
                for a in (0,54):
                    pics.append((draw(x,a,5,w['B_L_UpperArm'][i,:3,3],.53,370),f'Left shoulder  {a}°   f{i}'))
board('a3_shoulders',pics,2)
