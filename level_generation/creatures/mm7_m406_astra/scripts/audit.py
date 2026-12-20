from study import *
def audit(role,actual):
    v=obj(role)
    if actual:
        v[:,:len(V)]=np.load(W/f'{role}_actual.npy')
    report={}
    for i,coords in enumerate(v):
        for a,b in hits(coords,tri):
            A,B=tri[a],tri[b]
            g,h=sorted([str(groups[A[0]]),str(groups[B[0]])])
            kind='joint'
            if 'Sword' in (g,h):kind='sword'
            elif 'Skirt' in (g,h) or ('Binding' in (labels[a],labels[b]) and (2699<=A.min()<3180 or 2699<=B.min()<3180)):kind='cloth'
            elif any(z in ['Hand','Ring1','Middle1','Pinky1','Thumb1','Index1','Forearm'] for z in [g,h]) and (g in ['Spine','Spine1','Spine2','Spine3','Head','Calf','Pelvis','Thigh'] or h in ['Spine','Spine1','Spine2','Spine3','Head','Calf','Pelvis','Thigh']):kind='arm'
            if kind=='joint':continue
            key=f'{kind} {g}/{h}'
            r=report.setdefault(key,dict(frames=[],triangles=[int(a),int(b)],labels=[str(labels[a]),str(labels[b])]))
            if i not in r['frames']:r['frames'].append(i)
    print(role,' '.join(f'{k}={min(r["frames"])}-{max(r["frames"])}' for k,r in report.items()),flush=True)
    return report
if __name__=='__main__':
    report={k:audit(k,'actual' in sys.argv) for k in roles}
    (out/'contacts.json').write_text(json.dumps(report,indent=2))
