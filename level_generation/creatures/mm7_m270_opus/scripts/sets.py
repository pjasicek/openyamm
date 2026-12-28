"""The sets that are painted: name -> parts (prefixes), atlas, views {name: (azimuth, elevation)}, optional box z0..z1 of the picture. A set ending in l is painted on his left side and mirrored
to the right by project.py. No part hides another inside a set. Families name the material of a part."""
A4 = dict(front=(0, 0), left=(90, 0), back=(180, 0), right=(-90, 0))
S = dict(
    skull=dict(keep=('Skull', 'Cheek', 'Jaw', 'Teeth'), which='Head', views=dict(front=(0, 0), left=(90, 0), right=(-90, 0), low=(0, -35))),
    crown=dict(keep=('Crown.band', 'Crown.prong', 'Pearl'), which='Head', views=A4),
    coif=dict(keep=('Coif', 'CoifEdge', 'Dome'), no=('CoifIn',), which='Body', views=dict(front=(0, 35), left=(90, 0), back=(180, 0), right=(-90, 0))),
    armour=dict(keep=('Plate', 'Tier'), which='Body', views=A4),
    gold=dict(keep=('Trim.neck', 'Trim.arch', 'Trim.armf', 'Trim.armb', 'Belt', 'Knot'), no=('BeltIn',), which='Body', views=A4),
    wings=dict(keep=('Wing', 'Trim.wing'), no=('WingIn',), which='Body', views=A4),
    skirt=dict(keep=('Skirt', 'SkirtEdge'), no=('SkirtIn',), which='Body', views=A4),
    sleevel=dict(keep=('Sleeve.L', 'SleeveEdge.L'), which='Body', views=A4),
    cuffl=dict(keep=('Cuff.L', 'Trim.elbow.L', 'Trim.wrist.L'), which='Body', views=A4),
    bonel=dict(keep=('Bone.humerus.L', 'Bone.ulna.L', 'Bone.radius.L', 'Sinew.upperarm.L', 'Sinew.forearm.L', 'Blade.L'), which='Body', views=A4),
    handl=dict(keep=('Hand',), only='.L', which='Body', views=A4),
    neck=dict(keep=('Neck.v',), which='Body', views=dict(front=(0, 0), left=(90, 0))),
    shoel=dict(keep=('Shoe.L',), which='Body', views=dict(front=(0, 20), left=(90, 10), right=(-90, 10), top=(0, 75))),
    head=dict(keep=('Staff.horn', 'Staff.bead', 'Staff.crystal'), which='Staff', views=A4),
    shafta=dict(keep=('Staff.wood',), which='Staff', views=dict(v0=(0, 0), v120=(120, 0), v240=(-120, 0)), z=(.50, 1.0)),
    shaftb=dict(keep=('Staff.wood', 'Staff.foot'), which='Staff', views=dict(v0=(0, 0), v120=(120, 0), v240=(-120, 0)), z=(0., .52)))
def FAM(n):
    b = n.split('.')[0]
    if n.startswith('Staff.'): return dict(wood='Wood', crystal='Crystal').get(n.split('.')[1], 'Gold')
    if n.startswith(('Crown.in', 'Tier.shelf')): return 'Dark'
    return dict(Plate='Steel', Tier='Steel', Wing='Steel', Cuff='Steel', Trim='Gold', Belt='Gold', Knot='Gold', Crown='Gold', Skirt='Mail', SkirtEdge='Mail', Coif='Mail', CoifEdge='Mail', Dome='Mail', Sleeve='Mail', SleeveEdge='Mail', Skull='Skull', Jaw='Skull', Cheek='Skin', Teeth='Teeth', Bone='Bone', Blade='Bone', Hand='Bone', Neck='Bone', Sinew='Sinew', Shoe='Shoe', Pearl='Pearl').get(b, 'Dark')
def picks(s, n):
    d = S[s]; return n.startswith(d['keep']) and not n.startswith(d.get('no', ('#',))) and n.endswith(d.get('only', ''))
