"""sRGB swatches for the untextured animation review."""
swatches={
    'Skin Face Neck Arm Hand Leg':'e9b18b','Nail':'f0b5ac','Eye':'eceada',
    'Iris':'6f7a44','Limbus Lash Pupil':'221716','Brow':'432920','Lip':'ae5850',
    'Cloak Hood Rim Roll':'416a47','Lining Hood_lining':'355b40','Hair':'533426',
    'Bodice Panel Leather_edge Panel_back':'4a332d','Belt Boot Cuff Bracer':'8c422a',
    'Gold Stud Scroll Armlet':'f7bc4f','Sole Heel':'46251d'}
rgb={name.replace('_',' '):list(bytes.fromhex(code)) for tags,code in swatches.items() for name in tags.split()}
def linear(tag):return [(x/255)**2.2 for x in rgb[tag]]+[1.]
