"""Pieces of the far LODs: lods.py writes their number into the UVs, far_maps.py reads each piece from the parts in ALSO"""
CODE = ['Vest', 'Lapel', 'Collar', 'Midriff', 'Trousers', 'Arm', 'Glove', 'GloveCuff', 'Cuff', 'Shoe', 'Sole', 'Sash', 'Tail', 'Belt', 'Head', 'Hair', 'Strand', 'Bandanna', 'Scarf', 'Buckle']
FROM = {'Heel': 'Sole', 'Mitt.R': 'Arm', 'Thumb.R': 'Arm', 'Mitt.L': 'Glove', 'Thumb.L': 'Glove', 'ScarfKnot': 'Scarf', 'ScarfTail': 'Scarf', 'Knot': 'Tail', 'Button': 'Vest', 'Placket': 'Vest', 'Strap': 'Shoe', 'ShoeBuckle': 'Shoe', 'Eye': 'Head', 'Temple': 'Head', 'GloveStrap': 'GloveCuff'}
def code(n): k = n.split('.')[0]; k = FROM.get(n, FROM.get(k, k)); return 'Vest' if k.startswith('Button') else k
