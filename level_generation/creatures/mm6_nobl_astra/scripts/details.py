from photos import *
s=json.loads((W/'sections.json').read_text())
def posed(name):
    return dict(np.load(W/f'{name}.npz'))
def hand(side,closed):
    m=posed('fist') if closed else surface
    B=np.array(s['basis']).T*np.array([side,1,1])[:,None]
    o=surface['v'][s['sleeve'][-1]].mean(0)*[side,1,1]
    v=(m['v']-o)@B
    n=m['n']@B
    tri=m['tri'][:,::side]
    n=n[:,::side]
    obj=dict(v=v,n=n,tri=tri,tone=m['tone'])
    center=[-3,-26 if closed else -8,65 if closed else 88]
    use=(np.isin(m['tags'],['Cuff','Hand','Return','Sword']))&(np.linalg.norm(v[tri].mean(1),axis=1)<275)
    use&=(tri[:,0]>=s['arms'])
    images=[background(photo(obj,a,350,400,center,204 if closed else 231,mask=use,elevation=e,up=(0,0,-1))[0])
            for a,e in [(180,6),(0,10),(-78,12) if not closed else (-52,20)]]
    return images if side>0 else [im.transpose(Image.Transpose.FLIP_LEFT_RIGHT) for im in images]
if __name__=='__main__':
    sheet(hand(1,False)+hand(-1,False)+hand(-1,True),3).save(W/'hands.png')
