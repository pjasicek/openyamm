from review import *
v=frames('Standing')[0][0]
def crop(a):
    p=v[tags=='Head']
    return pic(v,a,520,532,(p.min(0)+p.max(0))/2,.285,0,m=mask('Head','Neck'),z=2)
sheet([fit(v,a,465,690) for a in [0,-45,-90,-135,180]],5).save(P/'work/tmp/angles.png')
sheet([crop(a) for a in [0,-45,-90,180]],4).save(P/'work/tmp/portrait.png')
