"""Material family of a mesh part."""
def FAM(n):
    b = n[:-2] if n[-2:] in ('.L', '.R') else n; h = b.split('.')[0]
    if b in ('Cloth.front2', 'Cloth.back2'): return 'ClothIn'
    if b == 'Sleeve.inner': return 'SleeveIn'
    if h == 'Plug': return 'Plug' + b.split('.')[1].capitalize()
    return dict(Rim='Rim', Jaw='Skull', Arch='Skull').get(h, h)
TIER = ('Bracer', 'Rim', 'Gem', 'Buckle')                  # steel in tier A, green in B, red in C
