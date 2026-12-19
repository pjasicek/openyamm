from paint import *
from regions import belt_height,armhole

def body(a):
    x,y,z=a.p.transpose(2,0,1)
    n=a.noise
    fibre=a.cloth_noise(1.03)
    cloud=nd.gaussian_filter(n,11)
    cloud/=cloud.std()
    # Centre by garment, including the lining and the folded return. Prevent a second
    # painted buckle, rope or necklace crossing the actual fittings.
    for zone,tint in [(1,[97,97,55]),(2,[144,58,77])]:
        for name in ('Cape','Mantle','Panel','Tunic','Return','Lining'):
            m=(a.zone==zone)&a.mask(name)
            if not m.any():continue
            a.grade(m,tint,1.08 if zone==1 else .68,.86,.995 if name=='Lining' else 1.12,.10)
            if name=='Lining':a.rgb[m]*=.93
    m=a.zone==1
    a.rgb[m]*=(1+.092*fibre[m]+.023*n[m]+.021*cloud[m])[:,None]
    a.relief[m]=.165*fibre[m]+.029*n[m]
    m=a.zone==2
    a.rgb[m]*=(1+.060*fibre[m]+.021*n[m]+.016*cloud[m])[:,None]
    a.relief[m]=.106*fibre[m]+.025*n[m]
    m=a.mask('Cape')
    grid=np.zeros((len(a.v),2),'f')
    grid[s['cape']]=np.stack(np.meshgrid(np.linspace(-1,1,27),np.arange(7)),axis=2)
    t,j=a.interpolate(m,grid)
    phase=pi*(5.6*t+.46*t*t+.48*t**3)+.49*sin(8*t+.24*j)+.44
    # Let neighbouring flutes merge and narrow at different heights.
    phase+=.33*sin(8*t-j*.61)+.22*cos(14*t+j*.77)
    wave=sin(phase)*(1+.25*sin(11*t+.8))+.09*sin(2*phase)
    fold=(wave-.16*cos(phase*2+.24*j)+.15*sin(phase*1.41))*(.096+.007*j)
    shade=(fold+.045*sin(3*phase+.3*j)+.025*sin(phase*2.3+j)).clip(-.233,.15)
    # Limit the broad value only, keeping the local wool and the return distinct.
    source=(a.lum[m]/np.median(a.lum[m])-1).clip(-.14,.12)
    total=(1+source)*(1+shade*(.97+.39*cos(10*t+.43*j)))-1
    total=np.where(total>0,.123*np.tanh(total/.16),.242*np.tanh(total/.226))
    a.rgb[m]*=((1+total)/(1+source))[:,None]
    a.relief[m]+=6.4*total+1.32*sin(phase+.3*sin(7*t))
    for name,colour in [('Sleeve',[54,56,60]),('Trousers',[54,55,59]),('Stock',[51,48,47]),
            ('Hand',[70,54,41]),('Cuff',[71,54,41]),('Scabbard',[72,46,30]),('Belt',[84,58,35]),
            ('Boot',[62,46,32]),('Shoe',[63,47,33]),('Sole',[45,34,25]),('Inlay',[132,63,46]),
            ('Neck',[202,144,111]),('Sash',[70,69,75]),('Steel',[141,145,145]),('Gold',[204,173,71]),
            ('Gem',[80,72,80])]:
        m=a.mask(name)
        a.grade(m,colour,.79,.78,1.18,.24)
        a.rgb[m]*=1+.031*n[m,None]+.031*fibre[m,None]
        a.relief[m]=.056*n[m]+.063*fibre[m]
    # Remove the ghost belt projected on the exposed upper sleeve.
    m=a.mask('Sleeve')&(z>1180)
    a.rgb[m]=blend(a.rgb[m],(1+.045*fibre[m]+.031*n[m])[:,None]*[54,56,60],.87*sat((z[m]-1180)/42))
    chest,d=armhole(a.tags,a.f,a.p)
    m=chest&(d>=0)&a.mask('Sleeve')
    a.rgb[m]=[144,58,77]*(1+.060*fibre[m]+.021*n[m]+.016*cloud[m])[:,None]
    m=chest&(d<0)&a.mask('Tunic')
    a.rgb[m]=[54,56,60]*(1+.052*fibre[m])[:,None]
    line=d[chest]
    hem=.15*exp(-((line-5)/1.52)**2)-.13*exp(-((line-7.4)/1.18)**2)-.32*exp(-((line+.8)/2.9)**2)
    a.rgb[chest]*=1+hem[:,None]
    a.relief[chest]+=hem
    m=a.mask('Neck')
    a.rgb[m]=[202,144,111]*(1+.018*n[m,None])
    # Pick out the rolled edges, wrist seam and waxed thread on each cuff.
    cuff=a.mask('Gold')&(abs(x)>220)&(z>965)
    a.rgb[cuff]=[80,61,46]*(1+.037*fibre[cuff,None]+.03*n[cuff,None])
    m=a.mask('Cuff Hand')|cuff
    p=a.p[m].copy()
    p[:,0]=abs(p[:,0])
    axis=np.array([.398,-.174,-.902])
    axial=(p-s['base'])@axis
    stitch=np.minimum(abs(axial+116),abs(axial+25))
    theta=np.arctan2(p[:,1]-s['base'][1]+.174*axial,p[:,0]-s['base'][0]-.398*axial)
    rim=exp(-((stitch-3.1)/1.57)**2)
    thread=exp(-(stitch/1.26)**2)*sat(.58+1.05*cos(theta*40))
    welt=exp(-((axial-6)/2.8)**2)
    a.rgb[m]*=(1-.23*rim+.71*thread-.18*welt+.10*exp(-((axial-62)/17)**2))[:,None]
    a.relief[m]+=.23*thread-.24*rim-.16*welt
    a.rgb[a.mask('Return')&(a.zone==0)]=[52,37,25]
    # Longer highlights on formed steel. Preserve the inlay's individual edge.
    m=a.mask('Steel')
    q=abs(x[m])-np.interp(z[m],[0,150,500],[179,177,148])
    q-=.17*sat((144-z[m])/55)*(-y[m]+20)
    ridge=exp(-(q/6.4)**2)
    light=1+.22*ridge-.21*np.tanh(q/34)-.18*sat((abs(q)-39)/24)
    scratches=np.zeros_like(q)
    for h,u in [(243,-27),(248,-21),(375,18),(409,-17),(157,22),(322,34)]:
        scratches+=exp(-((q-u)/9)**2-((z[m]-h-.38*(q-u))/.94)**2)
    a.rgb[m]=blend(a.rgb[m],(light+.15*scratches+.012*n[m])[:,None]*[143,147,147],np.full(len(q),.91))
    a.relief[m]=.21*ridge-.067*scratches
    m=a.mask('Stock')
    seam=exp(-(x[m]/1.8)**2)
    a.rgb[m]=[55,51,50]*(1-.29*seam+.04*fibre[m]+.039*n[m]+.044*cos(x[m]*.13))[:,None]
    a.relief[m]-=.41*seam
    m=a.mask('Sash')
    u=belt_height(a.p)[m]
    rim=sat((abs(u)-16.75)*1.6)
    a.rgb[m]=blend(a.rgb[m],(1+.12*cos(1.47*u)+.038*n[m])[:,None]*[209,178,73],rim)
    a.relief[m]+=.38*rim
    m=a.mask('Gold')&~cuff
    a.rgb[m]*=(1+.089*cos(z[m]*.36+x[m]*.18)+.069*sin(x[m]*.42-y[m]*.26))[:,None]
    # The central relief of the plaque, registered to the rising top and curved lower edge.
    lo=s['clasp'][0]
    m=((a.t.min(1)>=lo)&(a.t.max(1)<lo+53))[a.f]&(y<-76)
    u=abs(x[m])
    top=np.interp(u,[0,75,88,93],[1395,1399,1397,1390])
    bot=np.interp(u,[0,38,52,70,86,93],[1349,1349,1359,1368,1372,1389])
    f=sat((top-z[m])/np.maximum(top-bot,2))
    source=np.asarray(reference(6)[0].convert('RGB'),'f')
    px=627+2.99*u
    v0=np.interp(u,[0,76,93],[958,940,961])
    v1=np.interp(u,[0,38,56,78,93],[1087,1083,1055,1029,1018])
    emboss=at(source,px,v0+(v1-v0)*f)@Y
    a.rgb[m]*=(.98+(emboss-171).clip(-96,70)*.0046)[:,None]
    a.relief[m]+=(emboss-145)*.009
    m=a.mask('Gem')
    glint=.5+.4*cos(x[m]*.26-.6)*sin(z[m]*.39)
    a.rgb[m]*=.5+glint[:,None]
    # Alternating polished links and recessed centres on the two chain rails.
    m=a.mask('Gold')&(z<1350)&(z>1276)&(y<-80)&(abs(x)<54)
    distance=(1346-z[m])*1.15
    trace=abs(x[m])-np.interp(z[m],[1279,1298,1325,1346],[5,17,32,45])
    link=cos(2*pi*distance/10)
    recess=exp(-(trace/2.5)**2)*sat(1.6*link)
    a.rgb[m]*=(.90+.19*cos(2*pi*distance/5)-.62*recess)[:,None]
    a.relief[m]+=.49*link-.52*recess
    # Project along the curved cord, including its end caps, rather than across the mantle.
    m=a.mask('Cord')
    rope=np.asarray(s['rope'])
    centre=a.v[rope].mean(1)
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(centre,axis=0),axis=1))]
    field=np.zeros((len(a.v),3),'f')
    for i,ids in enumerate(rope):
        angle=np.deg2rad(np.linspace(-30,210,len(ids)))
        field[ids]=np.column_stack([arc[i]+angle*0,cos(angle),sin(angle)])
        for k,r in zip([1,-1],['mantle','mantle_in']):field[s[r][-1][i]]=[arc[i],k*.43,-1]
    d,h,v=a.interpolate(m,field)
    theta=2*pi*d/19+np.arctan2(v,h)+.14*sin(.091*d)+.09*sin(.21*d)
    twist=cos(theta)+.31
    white=sat(.5+2.55*twist)
    light=.84+.19*np.sqrt(abs(twist))+.024*sin(9*theta)+.021*n[m]
    a.rgb[m]=blend(np.array([49,47,46]),np.array([211,208,198]),white)*light[:,None]
    a.relief[m]=.38*abs(twist)+.036*sin(9*theta)
