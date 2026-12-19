"""Verify the saved measurements and the delivery after a clean replay."""
import json
from pathlib import Path
from PIL import Image

project=Path(__file__).resolve().parents[1]
out=project/'review'
s=json.loads((out/'gate.json').read_text())
assert s['height_m']==1.686 and s['floor_m']==0 and s['triangles']<=12000
assert s['welded_body'] and min(s['component_volumes_m3'])>0
for k in ('nonmanifold_edges','nonmanifold_vertices','reversed_triangles','zero_area','inside_faces',
          'hair_inside','loose','inconsistent','intersection_pairs','midline_duplicates','open_hair_edges'):
    assert s[k]==0,(k,s[k])
for part,values in s['dihedral'].items():
    assert values['maximum_deg']<=35,(part,values)
assert len(s['digit_branch_sizes'])==10
ref=[.8244,.9071,1.,.9415,.7684]
assert max(abs(u-v) for u,v in zip(s['finger_ratios'],ref,strict=True))<.035
assert all(5<=v<=15 for v in s['panel_center_offset_mm']),s['panel_center_offset_mm']
for i in [1,2,3,4,6,7,8,9,10]:
    score=s['iou'][str(i)]
    assert score>=(.89 if i<6 else .92),(i,score)
    if i<6:assert s['pixel_center_iou'][str(i)]>=.89
    if i>=6:
        f=s['features'][str(i)]
        assert f['count']>=30 and f['max_percent']<=2.5,(i,f['max_percent'])
for z,target in [(10,58),(20,56),(30,51),(40,44),(45,38)]:
    assert abs(s['jaw_halfwidth_mm'][str(z)][-1]-target)<=3
assert all(base>=pip>=dip for base,pip,dip in s['digit_diameters_mm'])
assert len(s['digit_diameters_mm'])==10
assert s['rim_mm']<=4
assert min(s['hood_roll_mm'])>=8 and max(s['hood_roll_mm'])<=10
assert s['cuff_max_mm']<=10
for key,lo,hi in [('bodice',3,4),('hip',3,5)]:
    a,b=s[key+'_rise_mm']
    assert lo<=a<=b<=hi
assert max(max(side) for side in s['hair_seat_mm'])<=5
assert all(4<=d<=12 for side in s['shoulder_contact_mm'] for d in side)
assert all(s['shoulder_px'][str(i)]<=6 for i in [2,3])
assert abs(s['hair_area_ratio']-1)<=.08
assert s['ray_leak_pixels']=={'6':0,'8':0,'10':0}
assert len(s['trials'])==24
for angle,lift in [(0,0),(70,10),(150,28)]:
    assert s['trials'][f'arms{angle}']['clavicle_deg']==lift
for name,t in s['trials'].items():
    assert t['pairs']==0 and t['rigid_error_mm']<.01 and t['belt_motion_mm']<.01,(name,t)
    if name.startswith('arms'):assert abs(t['reach_deg']-int(name[4:]))<.01
    if name.startswith('head'):assert t['tips_motion_mm']<.01
    if name=='kneel':assert t['knee_floor_mm']<5,t
names='head_pairs close lineup hands boots belt cloak under_cloak shoulders hips layers neck_left neck_right look_left look_right busts'.split()
for i in [0,1,2,3,4,6,7,8,9,10]:
    for kind in (['clay','overlay','features'] if i>=6 else ['clay','overlay']):
        names.append(f'{kind}_{i:02}')
for name in names:
    with Image.open(out/(name+'.png')) as im:im.verify()
for part in ['Hand','Face']:
    n=s['all_same_material_dihedrals'][part]['over_35']
    assert n==0,(part,n)
print('Stage 1 mesh, silhouette, landmark and pose checks passed.',len(names),'pictures.')
