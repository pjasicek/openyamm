from play import *
import csv
with open(A/'components.tsv','w') as stream:
    writer=csv.writer(stream,delimiter='\t')
    writer.writerow(['Surface','Vertices','Triangles'])
    for k in dict.fromkeys(lab):
        writer.writerow([k,(lab==k).sum(),(lab[F[:,0]]==k).sum()])
    writer.writerow(['Body',len(v),len(F)])
    writer.writerow(['Club',len(B),len(D)])
with open(A/'clearance.md','w') as stream:
    stream.write('Signed distances in mm, measured on the export. Each cell gives the minimum and its frame.\n\n')
    stream.write('| Clip | L arm | R arm | L forearm | R forearm | R hand | L hand | Club to tunic | Club to skirt | Club to boots | Cuff to club R | Head to R forearm | Floor |\n')
    stream.write('|---'*13+'|\n')
    for role in roles:
        data=np.genfromtxt(A/f'{role}.tsv',names=True,delimiter='\t')
        cells=[role]
        for k in ['L_arm','R_arm','L_fore','R_fore','R_palm','L_palm','trunk','skirt','legs','R_cuff','R_head','floor']:
            col=data[k]
            cells.append(f'{col.min():.2f} @ {col.argmin()}')
        stream.write('| '+' | '.join(cells)+' |\n')
    stream.write('\nArm starts with the first full sleeve ring below the stitched shoulder. Forearm includes the hand. Floor excludes boots and club, separately measured in the clip TSVs.\n')
with open(A/'power.tsv','w') as stream:
    writer=csv.writer(stream,delimiter='\t')
    M=matrices('Attack')
    R=M[:,ids.index('Club'),:3,:3]
    direction=R[:,:,2]
    point=joint(M,'Club')+direction*443
    speed=np.diff(point,axis=0,prepend=point[:1])*.03
    angles=np.degrees(np.arccos((-direction[:,1]).clip(-1,1)))
    forward=-point[:,1]+joint(M,'Pelvis')[:,1]
    bones=['Pelvis','Spine2','R_UpperArm','R_Forearm','R_Hand','Club']
    rows=[]
    for k in bones:
        mr=M[:,ids.index(name(k)),:3,:3]
        rows.append(np.r_[0,np.rad2deg(Rot.from_matrix(mr[1:]@mr[:-1].transpose(0,2,1)).magnitude())*30])
    writer.writerow(['key','sec','off_axis_deg','x_mm','toward_mm','height_mm','ahead_of_hips_mm','speed_mps','forward_mps']+bones)
    for i,r in enumerate(np.array(rows).T):
        writer.writerow([i]+np.r_[i/30,angles[i],point[i]*[1,-1,1],forward[i],np.linalg.norm(speed[i]),-speed[i,1],r].round(4).tolist())
t=Glb(g.path if hasattr(g,'path') else P/('ready' if final else 'export')/'mm6_mer1.glb')
root=g.j['skins'][0]['skeleton']
assert g.n[root]['name']=='B_Pelvis' and root in g.j['scenes'][g.j['scene']]['nodes']
def children(idx):
    return {idx}.union(*(children(k) for k in g.n[idx].get('children',[])))
assert children(root)==set(g.j['skins'][0]['joints'])
with open(A/'bounds.txt','w') as stream:
    print('Pelvis scene root',root,'reaches all',len(children(root)),'joints',file=stream)
    for role in ['Standing','Walk2','Jog','Dead']:
        fr=t.frame(role,0)
        lo,hi=t.bounds(fr)
        mat=matrices(role)[0]
        print(role,'frame 0 body span',round(np.ptp(scene(mat)[:len(v),2])*.10155,3),
            'posed joint box',round((hi[1]-lo[1])*101.55,3),file=stream)
    for key in ['Attack','Fidget','Hit','Death']:
        assert np.allclose(matrices(key)[0],matrices('Standing')[0])
    assert np.allclose(matrices('Death')[-1],matrices('Dead')[0])
    assert np.allclose(matrices('Walking'),matrices('Walk2'))
    assert np.allclose(matrices('Running'),matrices('Jog'))
    print('Entry, corpse and duplicate gait checks OK',file=stream)
