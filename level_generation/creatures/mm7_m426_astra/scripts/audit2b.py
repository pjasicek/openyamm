"""Additional measurements on the 60 Hz reread of the preview."""
from audit2 import *
from relax import a,b,restlen
from review import clay
import csv

def coverage():
    # ID render from party eye height. Flag visible upper leg or high lining samples.
    high=(np.isin(tags,['Leg','Lining'])&(V[T,2].max(1)>510)).astype(float)
    frames=read('Death')['v']
    results=[]
    for angle in [0,40,-40]:
        for d in (3000,4000,5000):
            axes=camera(angle)
            count=[]
            for frame in frames:
                v=(frame-[0,540,1500])@axes.T
                v[:,:2]=v[:,:2]*[1,-1]*.27*d/(d-v[:,2,None])+[440,46]
                v[:,2]=5-v[:,2]/1000
                pts=np.ascontiguousarray(np.dstack((v[T],np.broadcast_to(high[:,None],T.shape))),np.float32)
                depth=np.full((640,880),20,np.float32)
                mask=np.zeros_like(depth)
                clay(880,640,mask.ctypes.data,depth.ctypes.data,len(T),pts.ctypes.data)
                count.append(int(np.count_nonzero(mask>.5)))
            last=max((i/60 for i,n in enumerate(count) if n),default=None)
            results.append((angle,d,len(count),max(count),max(count[54:]),count[-1],last))
    return results

def support_gaps():
    v=read('Dead')['v'][-1]
    result=[]
    def heights(x,y,t):
        u,w,h=v[t].transpose(1,0,2)
        d=w-u
        e=h-u
        c=np.array([x,y])-u[:,:2]
        def cross(p,q):return p[:,0]*q[:,1]-p[:,1]*q[:,0]
        det=cross(d,e)
        with np.errstate(divide='ignore',invalid='ignore'):
            m=cross(c,e)/det
            n=cross(d,c)/det
        i=(m>=0)&(n>=0)&(m+n<=1)
        return np.sort(u[i,2]+m[i]*d[i,2]+n[i]*e[i,2])
    leg=T[tags=='Leg']
    outer=T[np.isin(tags,['Skirt','Gold','Lining'])]
    train=T[np.isin(tags,['Cloak','Border','Binding'])]
    for j in (0,1):
        calf=sec['legs'][j][48:72]
        x,y,z=v[calf][v[calf,2].argmin()]
        floor=heights(x,y,train)[-1]
        lining=heights(x,y,outer)
        rings=v[sec['legs'][j][:84]].reshape(-1,12,3).mean(1)
        samples=[]
        for y in range(-40,481,40):
            x=np.interp(y,rings[::-1,1],rings[::-1,0])
            skin=heights(x,y,leg)
            cloth=heights(x,y,outer)
            if len(skin) and len(cloth) and cloth[-1]>skin[-1]:
                samples.append([y,round(float(cloth[-1]-skin[-1]),2)])
        result.append(dict(calf_to_cloak=float(z-floor),calf_to_fold=float(z-lining[lining<z][-1]),
                           axis_y_and_drape_gap=samples))
    return result

def measure(n):
    q=read(n)
    v,p,r=(q[k] for k in ('v','p','r'))
    h=p[:,index('L_Hand')]
    sh=p[:,index('L_UpperArm')]
    e=p[:,index('L_Forearm')]
    cr=p[:,len(bones)+2]
    shaft=r[:,len(bones)+1]@Z
    rod=p[:,len(bones)+1]
    fingers=np.unique(np.concatenate([np.ravel(path[2:]) for path in sec['paths'][:5]]))
    rel=v[:,fingers]-rod[:,None]
    radial=norm(rel-shaft[:,None]*np.sum(rel*shaft[:,None],-1,keepdims=True))
    delta=np.diff(v[:,np.array(sec['gown'])[:9,0],1:],axis=1)
    bend=angle(delta[:,:-1],delta[:,1:])
    stretch=norm(v[:,a]-v[:,b])/restlen
    j,k=np.unravel_index(stretch.argmax(),stretch.shape)
    data=dict(whole_skirt_max=float(stretch[j,k]),edge=[int(a[k]),int(b[k])],half_key=int(j),
              front_thread_turn=float(bend.max()),grip_gap=float(radial.min()-12),
              socket_error=float(norm(rod+382*shaft-cr).max()))
    for kind,chains in [('C',[0,1,2,4]),('G',range(8))]:
        coords=p[:,[[index(panel(kind,j,h)) for h in range(4)] for j in chains]]
        sides=np.diff(coords,axis=2)
        data[kind+'_max_bend']=float(angle(sides[:,:,:-1],sides[:,:,1:]).max())
    if n=='Attack':
        speed=np.column_stack([norm(np.diff(x,axis=0))*.06 for x in [sh,e,h,cr]])
        data.update(peak_mps=speed.max(0).tolist(),time_of_peak=(speed.argmax(0)/60).tolist(),
                    apex=float(cr[:,2].argmax()/60),alignment=float(angle(shaft[40],h[40]-e[40])),
                    wrist_drop=float((sh[40]-h[40])[2]),reach=float((sh[40]-cr[40])[1]))
    if n=='Dead':
        data['support']=support_gaps()
        data['hem_max']=float(v[0,sec['gown'][9],2].max())
        data['calf_clearance']=[float(v[0,sec['legs'][j][48:72],2].min()) for j in (0,1)]
        data['heel_clearance']=[float(v[0,sec['legs'][j],2].min()) for j in (0,1)]
        data['head_turn']=float(angle(r[0,index('Head')]@-Y,r[0,index('Spine3')]@-Y))
    if n=='Fidget':
        data['head_tilt']=float(np.degrees(np.arcsin(abs(r[:,index('Head'),0,2]))).max())
    return data

if __name__=='__main__':
    data={n:measure(n) for n in main}
    print(json.dumps(data,indent=2))
    (out/'cloth_grip.json').write_text(json.dumps(data,indent=2))
    with (out/'coverage.csv').open('w') as f:
        writer=csv.writer(f)
        writer.writerow(['yaw','distance_mm','samples','peak_whole_clip','peak_from_0.90','final_pose','last_visible_s'])
        writer.writerows(coverage())
    assert len(bones)<=116 and len(T)<=12000 and len(wand['tri'])<=700
    assert all(x['socket_error']<.01 and x['grip_gap']>=-2 for x in data.values())

    assert all(v['whole_skirt_max']<=(1.15 if n in ('Fidget','Standing') else 1.25) for n,v in data.items())
    assert all(v['C_max_bend']<=18 and v['front_thread_turn']<=25 for v in data.values())
    assert all(data[n]['G_max_bend']<=(30 if n in gaits else 40) for n in main)
    assert all(not c['contact_frames'] for c in json.loads((out/'contacts.json').read_text()).values())
