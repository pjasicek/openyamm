"""One source pixel per 6x6 block in the same tier A tour pose in every column."""
from roll4d import *
from show4c import enlarge,board

def compare(level):
    rows=[[],[],[]]
    for name,path in versions.items():
        scene=Scene(path,level)
        scene.pose('Standing',147)
        pic,labels=scene.render('tour',0)
        edges=np.hstack([pic[571:841,1136:1204],pic[571:841,1278:1346]])
        hem=pic[798:850,1166:1302]
        hood=pic[391:500,1199:1335]
        for row,part,caption in zip(rows,[edges,hem,hood],['Left and right rolls','Hem','Hood rim']):
            row.append((name+'    /    '+caption,enlarge(part,6)))
    file='roll.png' if not level else 'roll_lod1.png'
    board(review/file,f'Front rolls    /    LOD{level}    /    Tier A    /    desktop cook    /    6×',rows)

if __name__=='__main__':
    for l in (0,1):compare(l)
