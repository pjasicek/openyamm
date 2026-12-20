"""Independent measurements from the surface actually used for the plates. Millimetres."""
from clay import *
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

def widths(z):
    p=V[T[np.isin(tags,['Face','Lip'])]].astype(float)
    q=np.roll(p,1,1)
    cuts=(p[:,:,2]>z)!=(q[:,:,2]>z)
    a,b=p[cuts],q[cuts]
    lines=(a+(z-a[:,2:])/(b[:,2:]-a[:,2:])*(b-a)).reshape(-1,2,3)
    front=lines[:,:,1].min()
    values={}
    for offset in range(40,71,10):
        y=front+offset
        p,q=lines.transpose(1,0,2)
        crossed=(p[:,1]>y)!=(q[:,1]>y)
        a,b=p[crossed],q[crossed]
        x=a[:,0]+(y-a[:,1])*(b[:,0]-a[:,0])/(b[:,1]-a[:,1])
        values[offset]=round(float(np.ptp(x)),3) if len(x)>1 else None
    return dict(z=z,front_y=round(float(front),3),width_mm=values)

def measurements():
    q=V.astype(float)
    t=T.astype(int)
    a,b,c=q[t].transpose(1,0,2)
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
    lines=q[t]-q[t[:,[1,2,0]]]
    L=np.linalg.norm(lines,axis=2)
    aspect=L.max(1)**2/(2*area)
    corners=np.arccos(np.clip((-unit(lines)*unit(np.roll(lines,1,1))).sum(2),-1,1))
    v=t.ravel()
    e=t[:,[1,2,0]].ravel()
    shells=connected_components(coo_matrix((np.ones(len(v)),(v,e)),shape=(len(q),len(q))),directed=False)[0]
    symmetry=np.linalg.norm(q-q[surface['mirror']]*[-1,1,1],axis=1)
    mid=(q[t,0]==0)&(q[t,2]>1350)&(q[t,1]<65)
    top=q[:,2].max()
    chin=q[marks['chin'],2]
    collar=q[T[tags=='Vest'],2].max()
    data={k:v for k,v in info.items() if k not in ('paths','marks','wrist','hand_axes')}
    data.update(components=int(shells),min_area_mm2=area.min(),max_edge_over_height=aspect.max(),
         min_angle_deg=np.degrees(corners.min()),zero_area=int((area<1e-8).sum()),unused=int(len(q)-len(np.unique(t))),
         mirror_mm=dict(median=np.median(symmetry),p99=np.percentile(symmetry,99),worst=symmetry.max(),
                        above_1m=symmetry[q[:,2]>1000].max()),
         midline_max_normal_x=float(abs(N[mid,0]).max()),floor_mm=q[:,2].min(),crown=top,chin=chin,collar=collar,
         crown_chin_pct=100*(top-chin)/top,chin_collar_pct=100*(chin-collar)/top,
         skin_width={name:widths(z) for name,z in [('cheek',1608.),('mouth',1569.),('jaw',1550.)]})
    return data

if __name__=='__main__':
    data=measurements()
    v,t=staff()
    rings=[]
    for z in np.unique(v[:,2].round(4)):
        if abs(z)<.08:
            xy=v[v[:,2].round(4)==z,:2]*1000
            rings.append(dict(z_mm=round(float(z*1000),2),span_xy_mm=np.ptp(xy,axis=0).round(3).tolist(),
                              centre_xy_mm=xy.mean(0).round(3).tolist()))
    data['staff']=dict(bounds_m=[v[:,2].min(),v[:,2].max()],rings=rings)
    data['views']=json.loads((W/'views.json').read_text())
    landmarks=json.loads((out/'landmarks.json').read_text())
    data['grip_mm']=json.loads((out/'grip.json').read_text())
    trial=np.load(W/'trial.npz')['q']
    paths=info['paths']
    def lengths(p):
        return np.array([np.linalg.norm(np.diff([p[r].mean(0) for r in path],axis=0),axis=1).sum() for path in paths])
    rest,closed=lengths(V.astype(float)),lengths(trial)
    data['digit_arcs_mm']=dict(open=rest.round(4).tolist(),trial=closed.round(4).tolist())
    assert max(abs(rest-closed))<.2
    for i,points in landmarks.items():
        errors={k:v['error_pct'] for k,v in points.items() if v['visible']}
        data['views'][i].update(visible=len(errors),worst=max(errors,key=errors.get),error_pct=max(errors.values()))
        assert len(errors)>=30 and max(errors.values())<=2.5
    data['reopen']=json.loads((W/'verify.json').read_text())
    (out/'gate.json').write_text(json.dumps(data,indent=2))
    assert all(all(v>0 for v in m['width_mm'].values()) for m in data['skin_width'].values())
    assert data['triangles']<=12000 and data['components']==1 and data['volume']>0
    assert len(data['tips'])==10 and min(data['tips'])>0
    assert not any(data[k] for k in ('zero_area','nonmanifold','bad_vertices','inconsistent','flipped','crossings','unused'))
    assert data['max_edge_over_height']<12 and data['midline_max_normal_x']<.001 and abs(data['floor_mm'])<1.e-5
    assert all(v['maximum_deg']<=35 for k,v in data['hair'].items() if k!='end')
    assert all(v['iou']>=(.90 if int(k)<5 else .93) for k,v in data['views'].items())
    assert all(.05<d<1 for k,d in data['grip_mm'].items() if k!='self_hits') and not data['grip_mm']['self_hits']
    print('Stage 1 checks passed.')
