"""Read the final bake. Surface widths include intersections of edges with height planes."""
from plates import *
def edges(t):
    f=tri[t]
    return np.unique(np.sort(np.concatenate([f[:,[0,1]],f[:,[1,2]],f[:,[2,0]]]),axis=1),axis=0).T
arms=edges(np.isin(tags,['Sleeve','Cuff','Gather','Wrist']))
hands=edges(np.isin(tags,['Hand','Nail']))
robe=edges((tri.min(1)>=s['legEnd'])&(tri.max(1)<s['arms']))
def length(v,e):return np.linalg.norm(v[e[0]]-v[e[1]],axis=1)
def width(v,x,edges=robe):
    res=[]
    for lo,hi in [(750,850),(850,950),(950,1050)]:
        a,b=v[edges]
        xx=v[edges[0],0][(a[:,2]>=lo)&(a[:,2]<=hi)]
        for z in [lo,hi]:
            t=(z-a[:,2])/np.where(abs(b[:,2]-a[:,2])>1e-8,b[:,2]-a[:,2],1e-8)
            xx=np.r_[xx,(a[:,0]+t*(b[:,0]-a[:,0]))[(t>=0)&(t<=1)]]
        res.extend([xx.max()-x,x-xx.min()])
    return np.array(res)
def visibility(g,v,prop):
    c=anchor(g,'Head')
    d=np.array([0,-4500,1500])
    look=unit(c-d)
    right=unit(np.cross(look,Z))
    p=(np.vstack([v,prop])-d)@np.array([right,np.cross(right,look),look]).T
    p[:,:2]=192+4200*p[:,:2]*[1,-1]/p[:,2:]
    def raster(f):
        img=np.zeros((384,384),np.float32)
        depth=np.full_like(img,1e6)
        u=np.ascontiguousarray(np.dstack((p[f],np.ones_like(f))),np.float32)
        draw(384,384,img.ctypes.data,depth.ctypes.data,len(u),u.ctypes.data)
        return depth
    face=raster(tri[np.isin(tags,['Face','Brow','Beard','Eye','Lip','Iris'])])
    hl=raster(np.r_[tri[np.isin(tags,['Sleeve','Cuff','Gather','Wrist','Hand','Nail','Wing'])],pfaces+len(V)])
    mask=face<1e6
    return (hl[mask]<face[mask]).mean()
def safe_angle(a,b):return float(np.rad2deg(np.arccos(np.clip(unit(a)@unit(b),-1,1))))
def test(role):
    G=load_clip(role)
    widths=[];vals=[];occl=[];gap=[]
    if role in loops:assert np.allclose(G[0],G[-1])
    if role=='Dead':assert np.allclose(G,load_clip('Death')[-1])
    for k,g in enumerate(G):
        v=skinning(g)
        staff=apply(g[index['B_Staff']]@bind[index['B_Staff']],wood)
        if role in ('Walking','Jog','Standing'):widths.append(width(v,anchor(g,'Pelvis')[0]))
        if role in ('Attack','Cast'):occl.append(visibility(g,v,staff))
        hem=v[s['outer'][-1],1].max()
        angles=[]
        for i,side in enumerate(sides):
            a,e,w,h,m,f=[anchor(g,side+' '+n) for n in ('UpperArm','Forearm','Hand','Thigh','XhalfCalf','Foot')]
            angles.append(safe_angle(m-h,f-m))
        slit=np.array([v[row[-1]]-v[row[0]] for row in s['outer'][2:]])
        pole=g[index['B_Staff']]@bind[index['B_Staff']]
        assert np.allclose(pole[:3,3]+pole[:3,2]*675,anchor(g,'Socket_Staff_Head'))
        # Normal distance of the grip centre from the staff axis.
        for i,side in enumerate(sides):
            hand=g[index[side+' Hand']]
            cr=apply(hand,signs[i]*(B+basis@grip))
            if i or (role=='Strike' and .146<=k/(len(G)-1)<=.724):
                gap.append(np.linalg.norm(np.cross(cr-pole[:3,3],pole[:3,2])))
        vals.append([v[:,2].min(),staff[:,2].min(),v[np.r_[*legs],2].min(),hem,
                    np.percentile(length(v,arms)/length(V,arms),99),np.max(length(v,hands)/length(V,hands)),
                    max(angles),np.min(np.linalg.norm(slit,axis=1))])
    data=np.array(vals)
    indices=[index[side+' '+n] for n in ('UpperArm','Forearm','Hand','Twist','Wing','Foot') for side in sides]+[index['Head']]
    nr=G[:,indices,:3,:3]
    steps=np.degrees(Rot.from_matrix((nr[1:]@nr[:-1].transpose(0,1,3,2)).reshape(-1,3,3)).magnitude()).reshape(len(G)-1,-1)
    gidx=steps.max(0).argmax()
    result=dict(min_z=data[:,:3].min(0).round(3).tolist(),support=round(data[:,2].max(),2),
                back=round(data[:,3].max(),1),arm_p99=round(data[:,4].max(),3),hand_max=round(data[:,5].max(),3),
                max_knee=round(data[:,6].max(),1),min_slit=round(data[:,7].min(),2),grip_error=round(max(gap),5),
                step_deg=round(steps.max(),1),step_bone=names[indices[gidx]],step_index=int(steps[:,gidx].argmax()))
    if widths:result['hip_mm']=np.max(widths,axis=0).round(1).tolist()
    if occl:result.update(worst_occlusion=round(max(occl),4),clear=int((np.array(occl)<.01).sum()))
    result['wing_max']=round(max(json.loads((W/(role+'.seats.json')).read_text())),2)
    result['contacts']=json.loads((W/(role+'.contacts.json')).read_text())['groups']
    print(role,{k:v for k,v in result.items() if k!='contacts'},flush=True)
    return result
if __name__=='__main__':
    assert np.all(weights[:s['head'],index['Head']]==1)
    result={r:test(r) for r in clips}
    (out/'measurements.json').write_text(json.dumps(result,indent=2))
