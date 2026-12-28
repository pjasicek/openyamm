"""Build the unpainted source for the normal bake on the same piece boundaries as the game mesh.
No image data or UVs. Detail is in mm in bind space. Carry relief over to the posed review by
subdividing the corresponding trial pose and displacing it by the same amount.
"""
from pose import *
from rast import vnorm,portrait
from PIL import Image
from numpy import sin,cos,exp,arctan2
from scipy.sparse import csr_matrix
review=P/'review/a'
def normalized(v):
    return v/np.maximum(np.linalg.norm(v,axis=1)[:,None],1e-10)
def sub(data,faces):
    edges,inv=np.unique(np.sort(faces[:,[0,1,1,2,2,0]].reshape(-1,2)),axis=0,return_inverse=True)
    x,y,z=faces.T
    i,j,k=inv.reshape(-1,3).T+len(data)
    tris=np.vstack([np.c_[x,i,k],np.c_[i,y,j],np.c_[k,j,z],np.c_[i,j,k]])
    return np.vstack([data,data[edges].mean(1)]),tris
def round_edges(data,f,amount):
    # Smooth across the original cage edges, retaining the same connectivity in every pose.
    i=f.ravel();j=f[:,[1,2,0]].ravel()
    weight=amount/np.bincount(i,minlength=len(data))
    adj=csr_matrix((weight[i],(i,j)),shape=(len(data),)*2)
    return (1-amount)*data+adj@data
def depth(name):
    if name in ('Hauberk','Scales','MailCuff'):return 5
    if name in ('Yoke','Bark','Mantle','Apron','MailCuff','Horn','Face','Belt','Helm','ShaftR','ShaftL','BootR','BootL'):return 4
    if name.startswith(('Bracer','Beard','Temple','Plait','Hair','Moustache','Bicep','Leg','Tail','Brow','Rim','Spike','Stock','Sleeve')):return 3
    return 2
def imprint(name,x,y,z,t,h):
    # t follows a lock or cord round its profile, h runs along it. Locations on the face,
    # limbs, garments and layers of scales are local to the individual pieces.
    theta=arctan2(x,y)
    grain=.35*sin(.54*x+.39*y+.61*z)+.27*sin(.32*x-.69*y+.22*z)+.26*sin(.47*z-.37*y+.11*x)
    def line(v,w=1):return exp(-(v/w)**2)
    if name in ('Beard','Temple','Hair','Plait','Brow','Moustache','Tail'):
        q=t+.064*sin(4*h+t*2)+.041*sin(13*h+4*t)
        soft=sin(5*q+3*h)+.58*sin(11*q-1.6*h)+.36*cos(17*t+sin(7*h))
        if name=='Hair':return 1.4*sin(27*q+2*h)+.7*cos(38*t+3*h)
        size=1.79 if name in ('Plait','Beard','Tail') else .73
        return size*soft*(.25+.75*np.maximum(sin(pi*h),0)**.4)
    if name in ('Horn','Spike'):
        if name=='Spike':return .14*cos(t*6+h)
        return (.36*sin(h*46+sin(3*t))*np.maximum(1-4*h,0)+.30*cos(9*t+2*h))*(1-h)
    if name in ('Hauberk','Scales','MailCuff'):
        count=30 if name=='MailCuff' else 64 if name=='Hauberk' else 72
        q=theta*count/(2*pi)
        course=z/(12 if name=='MailCuff' else 14)+.18*sin(theta*4)
        i=np.floor(course);p=course-i
        d=0
        for row in (0,1):
            u=(q+(i+row)*.5)%1-.5
            v=p-row+.42-.32*(u*2)**2
            shape=1.6+1.3*line(v-.09,.09)+.72*line(u,.32)-1.4*line(abs(u)-.5,.07)
            rivet=3.5*line(abs(u)-.5,.17)*line(p-row-.27,.20)
            d=np.where(v>=0,shape+rivet-1.6*v,d)
        return d+.16*grain
    if name in ('Bark','Yoke'):
        from scipy.ndimage import map_coordinates
        noise=np.random.default_rng(632).standard_normal((64,64,64))
        ridge=map_coordinates(noise,[(x+.33*y)/19,(y+.23*x+3*grain)/8,(z+.21*y)/7],mode='grid-wrap',order=1)
        nick=map_coordinates(noise,[x/8,y/6,(z-.36*x)/11],mode='grid-wrap',order=1)
        return 2.6*np.tanh(1.7*ridge)+1.2*nick+.45*grain
    if name=='Mantle':
        drop=(z-383)/173
        d=0
        for start,width,drift,height in [(-209,15,34,4),(-132,31,9,5),(-45,17,29,3),(43,38,-11,6),(154,25,-36,4),(225,11,-22,3)]:
            q=x-start-drop*drift+6*sin(.031*z+.04*start)
            d+=height*(line(q,width)-.58*line(q+width*1.35,width*.66))
        return d*(.85-.26*drop)
    if name=='Apron':
        drop=(585-z)/245
        pleat=x*.095+.55*sin(.036*z+.014*x)-.004*x*drop
        return 3.8*sin(pleat)+1.8*sin(pleat*1.83+.016*z)+1.15*sin(z*.16+.8*pleat)*line(z-530,42)
    if name=='Sleeve':
        return 2.8*sin(.29*z+2.3*sin(theta*3))+1.6*cos(7*theta-.1*z)
    if name.startswith(('Boot','Shaft')):
        # Run tufts down the shaft and forward over the toe. Vary the clefts and
        # the length of the tips independently so the two boots have different fringes.
        side=1 if name.endswith('L') else -1
        toe=name.startswith('Boot')
        angle=arctan2(x,(y-55)*.65) if toe else theta
        length=.7*y-.85*z if toe else -z
        sweep=angle+.082*sin(3*angle+.018*length+side)+.035*sin(.051*length-4*angle)
        u=15*sweep+1.1*cos(5*angle+.21*side)
        v=length+18*sin(7*angle)+12*sin(4*angle+side)+5*cos(11*sweep)
        tip=(v-11*cos(u))*.064
        taper=.6+.4*cos(tip)
        clump=4.8*cos(u)*taper-2.8*line(sin(u*.5-1.57),.22)+2.5*sin(tip)
        wisps=sin(38*sweep+.019*length)+.7*cos(58*sweep-2*cos(5*angle))
        return clump+1.6*wisps+.45*grain
    if name.startswith(('Bracer','Belt','Sole','Grip')):
        a=(z+.11*x+1.7*sin(theta*5))
        return .21*sin(a*.095+1.4*cos(theta*3))
    if name=='Face':
        a=abs(x)
        cheek=line(y-88,41)*line(a-70,28)
        folds=1.25*line(z-4-.024*(a-60)**2,2.1)+.77*line(z+2-.016*(a-57)**2,1.3)
        crow=sum(line(z-z0-.1*(a-70)*i,1.2) for i,z0 in enumerate([8,14,20]))*line(a-79,13)
        snarl=line(a-36+.48*(z+18)-.005*(z+24)**2,2.6)*line(z+32,21)*line(y-91,36)
        return .31*grain-(folds+crow)*cheek-1.8*snarl
    if name.startswith('Palm'):
        u=abs(x)
        palm=-.65*line(y+9+z*.17+.008*z*z,1.9)-.65*line(y+29-.4*z,2.1)-.62*line(z-18+.31*(y+23),1.9)
        tendon=.81*cos((z-10)*.29)*line(y+11,34)
        return .15*grain+palm*line(u-18,11)+tendon*line(u-51,10)
    if name.startswith(('Leg','Biceps')):
        # The crease runs only across the inside of a bent joint.
        leg=name.startswith('Leg')
        outside=x if name.endswith('L') else -x
        front=line(y-74,52)
        back=line(y+58,40)
        upper=line(z+143,72)
        ridge=line(outside+.22*(z+148),33)
        groove=line(outside-38+.27*(z+145),13)
        vessel=y-21+.29*(z+148)+7*sin(.043*z)
        vein=.87*line(vessel,5.6)*line(outside-69,29)*line(z+142,86)
        muscle=(4.6*ridge-3.1*groove)*front*upper+vein
        flank=line(y+10-.21*(z+132),18)*line(outside-69,33)*upper
        if leg:
            knee=line(z+250,29)*front
            inner=line(outside+39,21)*line(z+191,33)*front
            return (.20*grain+muscle-3*flank+5*inner+knee*(5.6*line(x,30)-2.4*line(abs(x)-36,13))
                    -2.4*line(z+248-.08*x,7)*back)
        triceps=back*line(z+156,63)*(4.2*line(x,41)-2.5*line(outside+19-.18*(z+170),14))
        elbow=4*line(x,31)*line(z+256,30)*back-2.9*line(z+238+.16*outside,7)*front
        return .21*grain+muscle+triceps-3.4*flank+elbow+3*line(y-41,25)*line(z+279,32)
    if name=='Stock':return .29*sin(.92*z+.02*y+sin(y*.074)+.8*sin(.27*z+.03*y))+.11*grain
    if name in ('Helm','Comb','Rim','Guard','Limb','Socket'):return .21*sin(x*.28+.64*cos(y*.24))+.24*cos(z*.32+x*.07+sin(y*.35))
    return 0*x
def sculpt(fields_out=None):
    import read
    parts=[]
    factors=np.load(P/'work/groups.npz')
    fac=float(factors['fac'])
    presented=[]
    for clip,t in [('Standing',0),('Attack',1.05)]:
        ts,w=read.g.world(clip)
        presented.append(read.sample(w,abs(ts-t).argmin())[:,[0,2,1]]/(1000*fac))
    opened=pose('Standing',0,opened=True)
    presented.append(np.vstack([skin_pose(opened),bow@opened['Crossbow'][:3,:3].T+opened['Crossbow'][:3,3]]))
    cursors=[0,len(V)]
    for name,col,k,v,f,w in pieces:
        prop=int(k=='Bow')
        i=cursors[prop]
        assert all(read.names[i:i+len(v)]==name)
        cursors[prop]+=len(v)
        nr=max(f[0])-1
        if nr<3 or len(v)%nr:nr=len(v)
        u=np.arange(len(v))%nr*(2*pi/nr)
        h=(np.arange(len(v))//nr)/max(1,len(v)//nr-1)
        fields=[np.c_[cos(u),sin(u),h],v,vnorm(v,f)]
        for arr in presented:
            p=arr[i:i+len(v)]
            fields.extend((p,vnorm(p,f)))
        data=np.hstack(fields)
        soft=name.startswith(('Palm','Leg','Biceps','Beard','Plait','Hair','Moustache','Brow','Face','Nose','Boot','Shaft','Temple','Horn','Cheek','Lid'))
        for _ in range(depth(name)):
            data,f=sub(data,f)
            data=round_edges(data,f,.47 if soft else .16)
        c,s,h=data[:,:3].T
        x,y,z=data[:,3:6].T
        d=imprint(name,x,y,z,arctan2(s,c),h)
        if fields_out is not None:fields_out.append(np.c_[data[:,:9],d].astype('f4'))
        assert np.isfinite(d).all() and len(f)>0,name
        surfaces=[]
        for j in range(3,27,6):
            pos=data[:,j:j+3];n=normalized(data[:,j+3:j+6])
            if j==3 and not prop:pos=pos+offset[k]
            surfaces.append((pos+n*d[:,None])*fac)
        parts.append((name,col,prop,surfaces,f))
    assert cursors==[len(V),len(V)+len(bow)]
    return parts
def flatten(parts,idx):
    base=0;v=[];polys=[];colors=[]
    for name,col,prop,surfaces,f in parts:
        x=surfaces[idx]
        v.append(x);polys.append(f+base);base+=len(x)
        colors.append(np.broadcast_to(a(list(bytes.fromhex(col)))/255.,(len(f),3)))
    v=np.vstack(v);f=np.vstack(polys)
    return v,f,np.vstack(colors)
def review_mesh(parts,idx,views,center,size,res,label,cols):
    v,f,c=flatten(parts,idx)
    v=v*[1,-1,1]
    f=f[:,::-1]
    n=vnorm(v,f)
    out=Image.new('RGB',(res*cols,res*((len(views)+cols-1)//cols)))
    for i,(az,el) in enumerate(views):
        img=portrait(v,f,c,az,el,a(center)*[.001,-.001,.001],size*.001,res,ss=2,n=n,persp=12,
                     light=(.61,.71,.46),bg=(.37,.38,.39))
        out.paste(Image.fromarray((img*255).astype('uint8')),((i%cols)*res,(i//cols)*res))
    out.save(review/(label+'.jpg'),quality=96)
def build_detail():
    parts=sculpt()
    v,f,c=flatten(parts,0)
    print('Detail verts, triangles',len(v),len(f),flush=True)
    print('Body and bow triangles',*[sum(len(p[-1]) for p in parts if p[2]==i) for i in [0,1]],flush=True)
    np.savez(P/'work/tmp/detail.npz',v=v.astype('f4'),f=f.astype('i4'),
        info=a([(name,col,prop,len(surfaces[0]),len(f)) for name,col,prop,surfaces,f in parts]))
    from proof import silhouette
    silhouette(flatten(parts,1))
    for side in 'RL':
        palm=[p for p in parts if p[0]=='Palm'+side]
        grip=palm+[p for p in parts if p[2] or p[0] in ('String','Point','Quarrel','Flight')]
        review_mesh(palm,3,[(az,6) for az in (24,-88,88,155)],palm[0][3][3].mean(0)*1000,293,360,'detailOpen'+side,4)
        review_mesh(grip,2,[(az,-8) for az in (24,-66,72,151)],palm[0][3][2].mean(0)*1000,309,360,'detailGrip'+side,4)
    review_mesh(parts,1,[(az,0) for az in (0,-45,-90,-135,180)]+[(38,9)],[-69,61,701],1570,720,'detail',3)
    review_mesh(parts,1,[(az,0) for az in (0,-38,-90,180)],[0,114,1145],617,530,'detailHead',4)
    review_mesh(parts,1,[(az,8) for az in (0,-54,180)],[-25,60,650],820,640,'detailMail',3)
if __name__=='__main__':build_detail()
